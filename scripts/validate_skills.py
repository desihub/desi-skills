#!/usr/bin/env python3
"""Validate the DESI skills repository.

1. Runs the reference validator from the Agent Skills project (`skills-ref
   validate`) on every skill, if it is installed. That is the check for the
   spec itself. Install it with:
       pip install "git+https://github.com/agentskills/agentskills.git#subdirectory=skills-ref"
2. Applies this repository's house rules, which go beyond the spec (see
   CONTRIBUTING.md and docs/skill-format.md).

Exit status is non-zero if any check fails. Pass --require-skills-ref to make
a missing `skills-ref` an error instead of a notice (useful in CI).
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
# Plugin/extension manifests for each agent tool (see README "As a plugin or extension").
MANIFESTS = (
    ".claude-plugin/plugin.json",
    ".claude-plugin/marketplace.json",
    "plugin.json",                       # portable manifest, read by Codex
    ".agents/plugins/marketplace.json",  # Codex marketplace
    ".antigravity-plugin/plugin.json",
    "gemini-extension.json",
)
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)
OPTIONAL_SCRIPT_REQUIREMENTS = ROOT / "requirements-scripts.txt"
OPTIONAL_IMPORTS = {"astropy", "fitsio", "matplotlib", "numpy"}

# Spec fields (agentskills.io/specification). allowed-tools is experimental and
# not used in this repo, but is legal.
ALLOWED_FRONTMATTER = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
ALLOWED_CHILDREN = {"SKILL.md", "references", "scripts", "assets"}
MAX_DESCRIPTION = 1024
MIN_DESCRIPTION = 80
MAX_SKILL_LINES = 500

# A repo-root-relative path such as `skills/desi-foo/scripts/x.py` breaks once a
# skill is installed on its own; paths must be relative to the skill root.
REPO_RELATIVE_RE = re.compile(r"(?<![\w./~-])skills/[a-z0-9-]+/")
# Local files a SKILL.md points at: markdown links and backticked paths.
LINK_RE = re.compile(r"\]\(((?:references|scripts|assets)/[^)\s#]+)")
TICK_RE = re.compile(r"`((?:references|scripts|assets)/[A-Za-z0-9_./-]+)")


def parse_frontmatter(text):
    """Return (metadata dict, errors). Uses PyYAML if available."""
    match = FRONTMATTER_RE.match(text)
    if not match:
        return {}, ["missing YAML frontmatter"]
    block = match.group(1)
    try:
        import yaml  # optional

        meta = yaml.safe_load(block) or {}
        if not isinstance(meta, dict):
            return {}, ["frontmatter is not a mapping"]
        return meta, []
    except ImportError:
        pass
    except Exception as error:  # yaml.YAMLError
        return {}, [f"invalid YAML frontmatter: {error}"]

    # Minimal fallback: top-level `key: value` lines; nested lines are skipped.
    meta = {}
    for line in block.splitlines():
        if not line.strip() or line[0] in " \t#":
            continue
        if ":" not in line:
            return meta, [f"invalid frontmatter line: {line!r}"]
        key, value = line.split(":", 1)
        meta[key.strip()] = value.strip().strip('"').strip("'")
    return meta, []


def code_blocks(text):
    """Return the contents of fenced code blocks."""
    return re.findall(r"^```[^\n]*\n(.*?)^```", text, re.DOTALL | re.MULTILINE)


def validate_skill(skill_dir):
    """Validate one skill directory against the house rules. Return a list of errors."""
    errors = []
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        return ["missing SKILL.md"]

    text = skill_md.read_text(encoding="utf-8")
    meta, frontmatter_errors = parse_frontmatter(text)
    errors.extend(frontmatter_errors)

    extra = sorted(set(meta) - ALLOWED_FRONTMATTER)
    if extra:
        errors.append(f"unsupported frontmatter keys: {', '.join(extra)}")
    for key in ("name", "description"):
        if not meta.get(key):
            errors.append(f"missing frontmatter key: {key}")

    name = str(meta.get("name", ""))
    description = str(meta.get("description", ""))
    if name and name != skill_dir.name:
        errors.append(f"name {name!r} does not match directory {skill_dir.name!r}")
    if name and not NAME_RE.match(name):
        errors.append(f"name {name!r} is not lowercase hyphen-case")
    if description:
        if not description.startswith("Use when"):
            errors.append("description should start with 'Use when'")
        if len(description) < MIN_DESCRIPTION:
            errors.append("description is too short to be a useful trigger")
        if len(description) > MAX_DESCRIPTION:
            errors.append(f"description is {len(description)} chars (max {MAX_DESCRIPTION})")

    n_lines = len(text.splitlines())
    if n_lines > MAX_SKILL_LINES:
        errors.append(f"SKILL.md has {n_lines} lines (max {MAX_SKILL_LINES}); move detail to references/")

    for path in skill_dir.rglob("*.md"):
        body = path.read_text(encoding="utf-8")
        if "[TODO" in body or "TODO:" in body:
            errors.append(f"{path.relative_to(skill_dir)} contains TODO placeholder text")

    for block in code_blocks(text):
        for hit in sorted(set(REPO_RELATIVE_RE.findall(block))):
            errors.append(
                f"repo-root-relative path {hit!r} in a SKILL.md code block; "
                "use paths relative to the skill directory (e.g. scripts/x.py)"
            )

    for ref in sorted(set(LINK_RE.findall(text)) | set(TICK_RE.findall(text))):
        ref = ref.rstrip(".,:;")
        if any(c in ref for c in "<>{}*"):
            continue  # placeholder or glob, not a concrete file
        if not (skill_dir / ref).exists():
            errors.append(f"SKILL.md references missing file: {ref}")

    for child in skill_dir.iterdir():
        if child.name in ALLOWED_CHILDREN or child.name.startswith("."):
            continue
        errors.append(f"non-portable or unexpected child: {child.name}")

    scripts_dir = skill_dir / "scripts"
    if scripts_dir.exists():
        for script in scripts_dir.iterdir():
            if script.is_file() and script.suffix == ".py":
                first = script.read_text(encoding="utf-8").splitlines()[:1]
                if not first or first[0] != "#!/usr/bin/env python3":
                    errors.append(f"{script.relative_to(ROOT)} missing '#!/usr/bin/env python3' shebang")

    return errors


def run_skills_ref(skill_dir):
    """Run `skills-ref validate` on one skill. Return a list of errors."""
    result = subprocess.run(
        ["skills-ref", "validate", str(skill_dir)],
        capture_output=True, text=True,
    )
    if result.returncode == 0:
        return []
    output = (result.stdout + result.stderr).strip() or "failed"
    return [f"skills-ref: {line}" for line in output.splitlines()]


def dependency_notices(skill_dir):
    """Return dependency notices for a skill without failing validation."""
    notices = []
    scripts_dir = skill_dir / "scripts"
    if OPTIONAL_SCRIPT_REQUIREMENTS.exists() or not scripts_dir.exists():
        return notices
    for script in scripts_dir.glob("*.py"):
        text = script.read_text(encoding="utf-8")
        if any(f"import {p}" in text or f"from {p}" in text for p in OPTIONAL_IMPORTS):
            notices.append(
                f"{script.relative_to(ROOT)} imports optional packages but "
                "requirements-scripts.txt is absent"
            )
    return notices


def validate_manifests():
    """Check that the plugin manifests parse and agree on name and version."""
    errors, names, versions = [], {}, {}
    for rel in MANIFESTS:
        path = ROOT / rel
        if not path.exists():
            errors.append(f"{rel}: missing")
            continue
        try:
            data = json.loads(path.read_text())
        except json.JSONDecodeError as exc:
            errors.append(f"{rel}: invalid JSON ({exc})")
            continue
        if rel.endswith("marketplace.json"):
            plugins = data.get("plugins") or []
            if not plugins:
                errors.append(f"{rel}: no plugins listed")
            for entry in plugins:
                names[f"{rel} plugins[]"] = entry.get("name")
                source = entry.get("source")
                source = source.get("path") if isinstance(source, dict) else source
                if source not in ("./", "."):
                    errors.append(f"{rel}: plugin source should be the repo root, got {source!r}")
        else:
            names[rel] = data.get("name")
            versions[rel] = data.get("version")
    if len(set(names.values())) > 1:
        errors.append(f"plugin names differ: {names}")
    if len(set(versions.values())) > 1:
        errors.append(f"plugin versions differ (bump them together): {versions}")
    return errors


def main(argv=None):
    """Validate every skill directory and print any problems."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument(
        "--require-skills-ref", action="store_true",
        help="Fail if the skills-ref reference validator is not installed.",
    )
    args = parser.parse_args(argv)

    if not SKILLS.exists():
        print("missing skills/ directory", file=sys.stderr)
        return 1

    have_skills_ref = shutil.which("skills-ref") is not None
    if not have_skills_ref:
        message = "skills-ref not found; only house rules were checked (see this script's docstring)"
        if args.require_skills_ref:
            print(f"error: {message}", file=sys.stderr)
            return 1
        print(f"notice: {message}")

    all_errors = {}
    for skill_dir in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
        errors = []
        if have_skills_ref:
            errors.extend(run_skills_ref(skill_dir))
        errors.extend(validate_skill(skill_dir))
        if errors:
            all_errors[skill_dir.name] = errors
        for notice in dependency_notices(skill_dir):
            print(f"{skill_dir.name} notice: {notice}")

    manifest_errors = validate_manifests()
    if manifest_errors:
        all_errors["plugin manifests"] = manifest_errors

    if all_errors:
        for name, errors in all_errors.items():
            print(f"{name}:")
            for error in errors:
                print(f"  - {error}")
        return 1

    checked = "skills-ref + house rules" if have_skills_ref else "house rules"
    print(f"Validated skill repository ({checked}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
