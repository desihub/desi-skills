# Skill Format

This repository treats a skill as a small, portable package of procedural
knowledge. It should work whether the consumer is a human, a notebook assistant,
a terminal coding agent, or a future agent harness.

## Required Files

```text
skills/<skill-name>/
  SKILL.md
```

`SKILL.md` must start with YAML frontmatter:

```yaml
---
name: desi-example-skill
description: Use when ...
license: MIT
compatibility: Requires a NERSC (Perlmutter) shell.   # only if it carries real information
---
```

The format is the open [Agent Skills specification](https://agentskills.io/specification),
which Claude Code, OpenAI Codex, Gemini CLI and Google Antigravity all read.

| Field | Required | Notes |
|---|---|---|
| `name` | yes | Lowercase, hyphenated, matches the directory name. |
| `description` | yes | The trigger. This repo requires it to begin with `Use when`, be 80–1024 characters, and name the concrete terms a user would type. |
| `license` | no | Every skill in this repo sets `license: MIT`, so the license travels with a skill copied on its own. |
| `compatibility` | no | Environment requirements, e.g. NERSC access or `desi` group membership. Omit it when there is nothing real to say. |
| `metadata` | no | Arbitrary key/value map. |
| `allowed-tools` | no | Experimental in the spec; not used here. |

## Optional Files

```text
references/
  detailed-domain-note.md
scripts/
  helper.py
assets/
  example-file.blat
```

Use `references/` for information that is too detailed for the main skill.
Use `scripts/` only for repeated deterministic operations.
Use `assets/` for templates and example files (batch scripts, config files) that can be copied and updated by the agent.

## Checks

`python3 scripts/validate_skills.py` runs the spec's reference validator
(`skills-ref validate`, if installed) and then these house rules:

- Only the frontmatter fields above.
- `description` starts with `Use when` and is 80–1024 characters.
- A skill directory contains only `SKILL.md`, `references/`, `scripts/`,
  `assets/` and dotfiles.
- `SKILL.md` is at most 500 lines.
- Paths in `SKILL.md` are relative to the skill directory (`scripts/x.py`),
  never to the repository (`skills/<name>/scripts/x.py`), because skills are
  installed one directory at a time.
- Every `references/`, `scripts/` or `assets/` file that `SKILL.md` names exists.
- Python scripts start with `#!/usr/bin/env python3`.
- No `[TODO` or `TODO:` placeholders.

## Design Rules

- Keep the core skill independent of model, vendor, and agent harness.
- Make defaults explicit and easy to audit.
- Link to official DESI sources for release-specific claims.
- Avoid large copied reference text. Point to upstream docs and summarize the
  operational facts an agent needs.
- Validate paths and file sizes before downloading.
- Prefer standard file readers such as FITS/HDF5/CSV tooling when DESI-specific
  packages are not required.
