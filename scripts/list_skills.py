#!/usr/bin/env python3
"""List skills and their trigger descriptions."""

import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"


def read_frontmatter(path):
    """Read simple key-value YAML frontmatter from a Markdown file."""
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if not match:
        return {}
    data = {}
    for line in match.group(1).splitlines():
        if ":" not in line or line[:1].isspace():  # top-level keys only
            continue
        key, value = line.split(":", 1)
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        data[key.strip()] = value
    return data


def main():
    """Print the skill name and description for each skill directory."""
    rows = []
    for skill_dir in sorted(SKILLS.iterdir()):
        if not (skill_dir / "SKILL.md").is_file():
            continue
        meta = read_frontmatter(skill_dir / "SKILL.md")
        rows.append((meta.get("name", skill_dir.name), meta.get("description", "")))

    width = max([len("skill"), *(len(name) for name, _ in rows)])
    print(f"{'skill'.ljust(width)}  description")
    print(f"{'-' * width}  {'-' * 60}")
    for name, description in rows:
        print(f"{name.ljust(width)}  {description}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
