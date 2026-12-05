---
name: desi-qso
description: Use when an agent needs to work with DESI quasar targets or quasar catalogs, including QSO target bits, redrock QSO classifications, QSO afterburner catalogs, tracer-QSO samples, quasar redshift quality, BAL/DLA flags, or QSO VAC joins.
license: MIT
---

# Desi QSO

## Core Workflow

1. Pick the release with the rule in the `desi-data-access` skill (if none is
   named, ask; offer the newest public and newest internal release).
2. Identify whether the task is about QSO targets, spectroscopic QSO
   classifications, a curated QSO catalog, or a QSO VAC. These are related but
   not interchangeable.
3. Use the dedicated DESI quasar catalog or QSO VAC for science samples when
   available. Do not define a final QSO sample solely with `SPECTYPE == 'QSO'`.
4. Preserve `TARGETID`, `Z`, `ZWARN`, `DELTACHI2`, target-bit columns, QSO catalog
   version, parent zcatalog path, and any afterburner or visual-inspection
   redshift columns.
5. Distinguish tracer-QSO use cases from high-redshift Lyman-alpha forest use
   cases. For forest analysis, switch to `desi-lya`.
6. Track BAL and DLA flags when present because they affect sample purity,
   continuum interpretation, and Lyman-alpha forest masking.
7. Report matched and unmatched row counts when joining QSO catalogs or VACs to a
   parent spectroscopic sample.

## Reference

Read `references/qso-products.md` before selecting a QSO sample, joining QSO
VACs, or interpreting QSO-specific columns.

## Guardrails

- Do not equate redrock `SPECTYPE == 'QSO'` with a curated QSO sample.
- Do not mix target candidates, confirmed QSOs, tracer QSOs, and forest QSOs
  without stating the selection.
- Do not ignore BAL/DLA flags when preparing samples for forest or continuum
  work.
- Do not use a QSO VAC without version-matching it to the spectroscopic
  production.

## See Also

- `desi-lya` for Lyman-alpha forest products and high-redshift forest samples.
- `desi-vacs` for VAC versioning and joins.
- `desi-redshift-catalogs` for parent zcatalogs and redshift quality columns.
- `desi-targeting-photometry` for QSO target bits and photometric context.
