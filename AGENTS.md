# Agent Guidance

This file is for agents working in this repository. Keep it concise and use it
as a routing guide; the canonical contribution and format rules live in the docs
listed below.

## Commands

List all skills with their trigger descriptions:

```bash
python3 scripts/list_skills.py
```

Validate repository structure before finishing work:

```bash
python3 scripts/validate_skills.py
```

## Repository Purpose

This repository contains model-agnostic, harness-agnostic skills for working
with DESI (Dark Energy Spectroscopic Instrument) data. Each skill is a directory
that any AI agent, notebook assistant, terminal assistant, or human can read
directly without framework lock-in.

## Where To Look

- Use `CONTRIBUTING.md` for contribution rules and quality expectations.
- Use `docs/skill-format.md` for the portable skill schema.
- Use `docs/sources.md` for official DESI source links.
- Use `requirements-scripts.txt` only for optional helper-script dependencies.

## Skill Contract Summary

Every skill lives under `skills/<skill-name>/` and has:

```text
skills/<skill-name>/
  SKILL.md           # required
  references/        # optional: detailed domain notes too long for SKILL.md
  scripts/           # optional: deterministic repeated operations
  assets/            # optional: templates and static files (e.g. batch scripts)
```

The validator enforces key structure rules, including:

- `SKILL.md` frontmatter has `name` and `description`, and optionally `license`,
  `compatibility`, `metadata` (see `docs/skill-format.md`).
- `name` is lowercase hyphenated and matches the directory name.
- `description` starts with `Use when` and is 80–1024 characters.
- `SKILL.md` is at most 500 lines; paths in it are relative to the skill
  directory (`scripts/x.py`, not `skills/<name>/scripts/x.py`); files it names exist.
- Skill directories contain only `SKILL.md`, `references/`, `scripts/`,
  `assets/`, and dotfiles as direct children.
- Python helper scripts have `#!/usr/bin/env python3` on line 1.
- No `[TODO` or `TODO:` placeholders remain.

## Working Defaults

Releases: follow the single release-choice rule in
`skills/desi-data-access/SKILL.md` (if no release is named, ask; offer the
newest public and newest internal release; fall back to DR1/`iron` for a quick
look and say so). Do not restate a different default in other skills; link to
that rule. `iron` is the DR1 production and `fuji` the EDR production. DESI public data are CC BY 4.0 and require
citation; include acknowledgment requirements whenever derived work is involved.

Preserve provenance in outputs and examples: release, path or URL,
spectroscopic production, catalog version, access date, cuts applied, and
citation requirements.

## Design Principles

- Keep skills independent of any specific model, vendor, or agent harness.
- Reference official DESI docs and sources rather than copying large reference
  text.
- Make defaults explicit, such as `DR1`, `iron`, `fuji`, and catalog versions.
- Warn before bulk downloads; many small-looking DESI subsets are tens of GB.
- Put detailed domain notes in `references/` and deterministic repeated
  operations in `scripts/`.

## Contributing
Also reference `CONTRIBUTING.md` before contributing.

## Before Finishing

Run:

```bash
python3 scripts/validate_skills.py
```

For Python changes, also run `python3 -m py_compile` on the changed scripts.
At NERSC, also run `bash tests/check_paths.sh` after changing paths and
`bash tests/smoke.sh` after changing helper scripts. If you change a skill's
`description:`, recheck the relevant prompts in `tests/prompts.md`. Plugin
manifests (`.claude-plugin/`, `plugin.json`, `.agents/plugins/`,
`.antigravity-plugin/`, `gemini-extension.json`) must keep equal versions.
