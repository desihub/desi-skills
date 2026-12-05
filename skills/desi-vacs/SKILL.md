---
name: desi-vacs
description: Use when an agent needs to locate, version-match, join, inspect, or cite DESI value-added catalogs, including FastSpecFit, visual inspection catalogs, QSO VACs, cosmology products, derived physical quantities, TARGETID joins, or VAC coverage checks.
license: MIT
---

# Desi VACs

## Core Workflow

1. Identify the DESI release (rule in the `desi-data-access` skill) and the
   spectroscopic production before selecting a VAC.
   VACs are release-specific and do not automatically update with later releases.
2. Locate VACs under `vac/RELEASE/` in the public data tree, then inspect the VAC
   documentation or README before assuming coverage or schema.
3. Match VAC rows to the parent catalog on `TARGETID` plus `SURVEY` and
   `PROGRAM` when both sides have them: a target observed in several
   surveys/programs has one row per (survey, program) in `zpix`/`zall-pix` and
   in per-coadd VACs such as FastSpecFit, so a `TARGETID`-only join duplicates
   rows. Otherwise first reduce both sides to one row per target (e.g.
   `ZCAT_PRIMARY`). Check the join is one-to-one. Use sky-coordinate matching
   only as a documented fallback with an explicit radius and duplicate-handling
   rule.
4. Treat VAC coverage as a subset of the parent catalog unless documentation says
   otherwise. Report matched and unmatched row counts after every join.
5. Version-match the VAC to the spectroscopic production. A VAC built against
   `iron` products should not be mixed with `fuji` or later reductions without
   re-checking compatibility.
6. For published work, cite both the DESI data release and the VAC-specific paper
   or documentation.

## Reference

Read `references/vac-catalog.md` before making claims about a VAC path, coverage,
columns, or citation.

## Guardrails

- Do not assume every VAC covers every DESI target class.
- Do not silently inner-join away parent targets without reporting unmatched rows.
- Do not use VAC-derived quantities as if they were direct pipeline outputs.
- Do not mix VAC and parent catalog versions without recording the compatibility
  evidence.

## See Also

- `desi-data-access` for public `vac/RELEASE/` paths, and internal DR2 VACs
  (`$DESI_ROOT/vac/dr2/`) in its internal-releases reference.
- `desi-redshift-catalogs` for parent spectroscopic samples.
- `desi-spectra-analysis` for spectra-level interpretation.
- `desi-qso` for quasar-specific VACs.
- `desi-lya` for Lyman-alpha forest products and released forest/cosmology
  outputs.
