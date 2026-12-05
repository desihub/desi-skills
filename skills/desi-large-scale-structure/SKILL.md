---
name: desi-large-scale-structure
description: Use when an agent needs to work with DESI large-scale structure products, clustering catalogs, random catalogs, weights, completeness, PIP/AltMTL concepts, mocks, covariance inputs, BAO/RSD/full-shape products, or cosmology-ready DR1 LSS catalog paths.
license: MIT
---

# Desi Large Scale Structure

## Core Workflow

1. Pick the release with the rule in the `desi-data-access` skill (if none is
   named, ask; offer the newest public and newest internal release).
2. Determine whether the task is catalog exploration, clustering measurement,
   covariance/mock handling, or published cosmology-product lookup.
3. For clustering analyses, start from DESI LSS catalogs, not raw zcatalogs.
   Prefer files with `clustering` in their names for final clustering-ready
   products unless the user asks for pre-clustering catalogs.
4. Record release, spectroscopic production, LSS catalog version, why that
   version was selected, tracer, region, random catalog set, and every weight
   used.
5. Use matched random catalogs and documented completeness/systematic weights
   with data catalogs. Never compute clustering statistics from data catalogs
   alone unless the task is explicitly pedagogical.
6. For covariance estimates, identify whether the user wants EZmocks,
   AbacusSummit mocks, jackknife, or an already released covariance product.
7. For BAO/RSD/full-shape results, prefer released VAC/cosmology products and
   paper repositories before reimplementing measurement pipelines.

## Helper Script

Use `scripts/summarize_lss_catalog.py` to inspect a local FITS catalog:

Paths are relative to this skill's directory.

```bash
python3 scripts/summarize_lss_catalog.py LRG_NGC_clustering.dat.fits
```

Read `references/lss-catalogs.md` before making version-specific path or weight
recommendations.

## Guardrails

- Do not drop weights because a plot "looks fine"; weights are part of the data
  product.
- Do not combine North/South, bright/dark, tracer classes, or catalog versions
  without stating the choice.
- Do not infer DR1 cosmology constraints from catalog snippets; use the released
  cosmology chains/products for that.

## See Also

- `desi-data-access` for LSS catalog and mock paths; internal DR2 LSS catalogs
  (`DA2/LSS/loa-v1/LSScats/`) are described in its internal-releases reference.
- `desi-redshift-catalogs` for zcatalog context when diagnosing inputs.
- `desi-vacs` for released cosmology chains and value-added products.
- `desi-galaxy-samples` (BGS, LRG, ELG) and `desi-qso` for tracer-specific
  sample definitions and redshift-success cuts.
