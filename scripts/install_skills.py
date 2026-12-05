#!/usr/bin/env python3
"""Install (or uninstall) this repository's DESI skills into agent skill folders.

Targets (user-global paths; --scope local uses the project equivalents):

  agents       ~/.agents/skills          OpenAI Codex; also read by Gemini CLI
  claude       ~/.claude/skills          Claude Code
  antigravity  ~/.gemini/config/skills   Google Antigravity (App, IDE and CLI)

If you can, prefer each tool's plugin/extension installer (see the README).
This script is the fallback, and it is handy for development, because the
default symlinks pick up edits to this checkout immediately.
"""

import argparse
import os
import shutil
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SKILLS_DIR = ROOT / "skills"
TARGETS = ("agents", "claude", "antigravity")

# Where the previous version of this installer, or older tool versions, put skills.
# --uninstall also cleans these, and install warns about leftovers here.
LEGACY_GLOBAL_ROOTS = (
    Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex"))).expanduser() / "skills",
    Path.home() / ".gemini" / "skills",
    Path.home() / ".gemini" / "antigravity" / "skills",
)
# Project-local equivalents the previous installer used with --scope local.
LEGACY_LOCAL_SUBDIRS = (Path(".codex") / "skills", Path(".gemini") / "skills")


def legacy_roots(scope, project_dir):
    """Return the legacy skill folders for this scope."""
    if scope == "global":
        return list(LEGACY_GLOBAL_ROOTS)
    return [project_dir / sub for sub in LEGACY_LOCAL_SUBDIRS]


class InstallError(Exception):
    """Raised when an install request cannot be completed."""


def default_targets():
    """Return the default targets: agents and claude, plus antigravity if ~/.gemini exists."""
    targets = ["agents", "claude"]
    if (Path.home() / ".gemini").is_dir():
        targets.append("antigravity")
    return targets


def parse_targets(raw_values):
    """Return selected targets from repeated or comma-separated values."""
    if not raw_values:
        return default_targets()

    selected = []
    for raw in raw_values:
        for value in raw.split(","):
            name = value.strip().lower()
            if not name:
                continue
            if name == "all":
                selected.extend(TARGETS)
                continue
            if name not in TARGETS:
                valid = ", ".join(("all", *TARGETS))
                raise InstallError(f"unknown target {name!r}; choose from {valid}")
            selected.append(name)
    return list(dict.fromkeys(selected))


def parse_target_root_overrides(raw_values):
    """Parse --target-root target=path overrides."""
    overrides = {}
    for raw in raw_values or []:
        if "=" not in raw:
            raise InstallError("--target-root values must look like target=/path")
        target, path = raw.split("=", 1)
        target = target.strip().lower()
        if target not in TARGETS:
            raise InstallError(
                f"unknown target-root target {target!r}; choose from {', '.join(TARGETS)}"
            )
        path = path.strip()
        if not path:
            raise InstallError(f"empty target path for {target}")
        overrides[target] = Path(path).expanduser()
    return overrides


def default_target_root(target, scope, project_dir):
    """Return the default skills root for one target and scope."""
    home = Path.home()
    if target == "agents":
        return home / ".agents" / "skills" if scope == "global" else project_dir / ".agents" / "skills"
    if target == "claude":
        return home / ".claude" / "skills" if scope == "global" else project_dir / ".claude" / "skills"
    if target == "antigravity":
        # Antigravity reads <workspace>/.agents/skills for project scope.
        return (
            home / ".gemini" / "config" / "skills"
            if scope == "global"
            else project_dir / ".agents" / "skills"
        )
    raise InstallError(f"unsupported target {target!r}")


def skill_dirs(skills_dir):
    """Return installable skill directories."""
    if not skills_dir.is_dir():
        raise InstallError(f"skills directory does not exist: {skills_dir}")
    skills = [c for c in sorted(skills_dir.iterdir()) if c.is_dir() and (c / "SKILL.md").is_file()]
    if not skills:
        raise InstallError(f"no skill directories with SKILL.md found in {skills_dir}")
    return skills


def remove_existing(path):
    """Remove a file, symlink, or directory before replacement."""
    if path.is_symlink() or path.is_file():
        path.unlink()
    elif path.is_dir():
        shutil.rmtree(path)


def points_into(link, directory):
    """Return True if link is a symlink whose target lies inside directory.

    Works for dangling links too, e.g. to skills that were renamed or removed.
    """
    if not link.is_symlink():
        return False
    target = link_target(link)
    try:
        target.relative_to(directory.resolve())
        return True
    except ValueError:
        return False


def link_target(link):
    """Return the normalized absolute target of a symlink (it may not exist)."""
    target = Path(os.readlink(link))
    if not target.is_absolute():
        target = link.parent / target
    return Path(os.path.normpath(target))


def is_desi_skills_link(link, skills_dir):
    """Return True if link is a symlink this installer (any checkout) would have made.

    That is: it points into skills_dir, or it is named desi-* and points to
    <checkout>/skills/<name> where <checkout> is a desi-skills clone (has
    scripts/install_skills.py) or whose checkout directory no longer exists.
    Dangling links into other, still-existing repositories are kept. Real
    directories and copies never match.
    """
    if not link.is_symlink():
        return False
    if points_into(link, skills_dir):
        return True
    if not link.name.startswith("desi-"):
        return False
    target = link_target(link)
    if target.parent.name != "skills":
        return False
    checkout = target.parent.parent
    return (checkout / "scripts" / "install_skills.py").is_file() or not checkout.exists()


def is_same_symlink(path, source):
    """Return True if path is already a symlink to source."""
    if not path.is_symlink():
        return False
    try:
        return path.resolve(strict=True) == source.resolve(strict=True)
    except FileNotFoundError:
        return False


def install_skill(source, target_root, method, force, dry_run):
    """Install one skill directory and return (action, destination)."""
    destination = target_root / source.name
    if destination.exists() or destination.is_symlink():
        if method == "symlink" and is_same_symlink(destination, source):
            return "unchanged", destination
        if not force:
            hint = ""
            if destination.is_symlink():
                hint = f" (a symlink to {os.readlink(destination)})"
            raise InstallError(
                f"{destination} already exists{hint}. Run with --uninstall first to remove "
                f"links from earlier installs, or use --force to replace it"
            )
        if dry_run:
            return "would replace", destination
        remove_existing(destination)

    if dry_run:
        return "would install", destination

    target_root.mkdir(parents=True, exist_ok=True)
    if method == "symlink":
        os.symlink(source, destination, target_is_directory=True)
    else:
        shutil.copytree(source, destination)
    return "installed", destination


def uninstall_from(root, skills_dir, dry_run):
    """Remove desi-skills symlinks in root (see is_desi_skills_link). Return removed paths."""
    removed = []
    if not root.is_dir():
        return removed
    for child in sorted(root.iterdir()):
        if is_desi_skills_link(child, skills_dir):
            if not dry_run:
                child.unlink()
            removed.append(child)
    return removed


def warn_about_leftovers(skill_names, skills_dir, roots):
    """Warn about copies of these skills in legacy locations (would show up twice)."""
    for root in roots:
        if not root.is_dir():
            continue
        stale = [
            p for p in sorted(root.iterdir())
            if p.name in skill_names or is_desi_skills_link(p, skills_dir)
        ]
        if stale:
            names = ", ".join(p.name for p in stale)
            print(
                f"warning: {root} also contains {names}. Tools that read both locations "
                f"may show duplicates. Remove them (python3 scripts/install_skills.py "
                f"--uninstall removes symlinks from earlier installs).",
                file=sys.stderr,
            )


def build_parser():
    """Create the command-line parser."""
    parser = argparse.ArgumentParser(
        description=__doc__.split("\n", 1)[0],
        epilog=__doc__.split("\n", 1)[1],
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--targets", "--ecosystems", dest="targets", action="append", metavar="LIST",
        help=(
            "Comma-separated targets: agents, claude, antigravity, or all. May be repeated. "
            "Default: agents,claude (+antigravity if ~/.gemini exists)."
        ),
    )
    parser.add_argument(
        "--scope", choices=("global", "local"), default="global",
        help="Install to user-global or project-local skill folders. Default: global.",
    )
    parser.add_argument(
        "--project-dir", type=Path, default=Path.cwd(),
        help="Project directory for --scope local. Default: current working directory.",
    )
    parser.add_argument(
        "--method", choices=("symlink", "copy"), default="symlink",
        help="Symlink (default; follows edits to this checkout) or copy skill directories.",
    )
    parser.add_argument(
        "--skills-dir", type=Path, default=DEFAULT_SKILLS_DIR,
        help=f"Source skills directory. Default: {DEFAULT_SKILLS_DIR}",
    )
    parser.add_argument(
        "--target-root", action="append", metavar="TARGET=PATH",
        help="Override the destination root for one target, e.g. --target-root agents=/tmp/x.",
    )
    parser.add_argument(
        "--uninstall", action="store_true",
        help=(
            "Remove desi-* symlinks into this or any other desi-skills checkout (and "
            "dangling ones) from the selected targets "
            "and from legacy locations (~/.codex/skills, ~/.gemini/skills, "
            "~/.gemini/antigravity/skills; with --scope local, <project>/.codex/skills and "
            "<project>/.gemini/skills). Copies are never deleted."
        ),
    )
    parser.add_argument("--force", action="store_true", help="Replace existing destination paths.")
    parser.add_argument("--dry-run", action="store_true", help="Print planned actions only.")
    return parser


def main(argv=None):
    """Install or uninstall selected skills and print a compact summary."""
    args = build_parser().parse_args(argv)

    try:
        targets = parse_targets(args.targets)
        overrides = parse_target_root_overrides(args.target_root)
        skills_dir = args.skills_dir.expanduser().resolve()
        project_dir = args.project_dir.expanduser().resolve()
        roots = {
            t: overrides.get(t, default_target_root(t, args.scope, project_dir)).expanduser()
            for t in targets
        }

        if args.uninstall:
            todo = list(roots.items())
            todo += [("legacy", r) for r in legacy_roots(args.scope, project_dir)]
            seen = set()
            for label, root in todo:
                if root in seen:
                    continue
                seen.add(root)
                for path in uninstall_from(root, skills_dir, args.dry_run):
                    verb = "would remove" if args.dry_run else "removed"
                    print(f"{label}: {verb} {path}")
            return 0

        source_skills = skill_dirs(skills_dir)
        unique_roots = list(dict.fromkeys(roots.values()))
        if not args.force:
            # Check every destination first, so a conflict never leaves a partial install.
            conflicts = [
                root / s.name for root in unique_roots for s in source_skills
                if ((root / s.name).exists() or (root / s.name).is_symlink())
                and not (args.method == "symlink" and is_same_symlink(root / s.name, s))
            ]
            if conflicts:
                listing = "\n  ".join(str(p) for p in conflicts)
                raise InstallError(
                    f"{len(conflicts)} destination(s) already exist:\n  {listing}\n"
                    f"Run with --uninstall first to remove links from earlier installs, "
                    f"or use --force to replace them. Nothing was installed."
                )
        seen = set()
        for target, root in roots.items():
            if root in seen:  # e.g. agents and antigravity share .agents/skills locally
                continue
            seen.add(root)
            for source in source_skills:
                action, destination = install_skill(
                    source, root, args.method, args.force, args.dry_run
                )
                print(f"{target}: {action} {source.name} -> {destination}")
        warn_about_leftovers(
            {s.name for s in source_skills}, skills_dir, legacy_roots(args.scope, project_dir)
        )
    except InstallError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
