# Contributing

Keep skills small, portable, and auditable.

## Skill Requirements

- Place every skill under `skills/<skill-name>/`.
- Use lowercase hyphenated names.
- Include exactly one required entry point: `SKILL.md`.
- Keep `SKILL.md` concise and procedural.
- Put detailed tables, path catalogs, or domain notes in `references/`.
- Put deterministic repeated operations in `scripts/`.
- Put templates such as config files or batch scripts in `assets/`.
- Avoid hard-coding model names, vendor tools, agent harnesses, or UI metadata in
  core skills.

## Frontmatter

```yaml
---
name: desi-example-skill
description: Use when an agent needs to ...
license: MIT
---
```

`name` and `description` are required; `license` is set on every skill here;
`compatibility` and `metadata` are allowed when they carry real information.
See `docs/skill-format.md` for the full schema and the checks the validator runs.

The `description` field is the primary trigger. Include concrete use cases and
terms a user is likely to say. It must begin with `Use when` and be at most
1024 characters.

## Quality Bar

- Prefer official DESI documentation, data model pages, papers, and package docs.
- State defaults such as `DR1`, `iron`, or `v1` explicitly.
- Warn before bulk downloads or multi-GB operations.
- Preserve provenance: release, path/URL, file version, cuts, and citation needs.
- Add or update a `Last verified against ...` footer when changing any
  release-specific reference file.
- Validate with `python3 scripts/validate_skills.py` before committing. Install
  `skills-ref` (see the script's docstring) so the spec check runs too.
