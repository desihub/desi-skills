---
name: desi-targeting-photometry
description: Use when an agent needs to interpret DESI target selection, target bit masks, target classes, Legacy Surveys DR9 photometry, Tractor catalog quantities, imaging-derived features, cross-matches, or relationships between DESI spectroscopic targets and photometric parent samples.
license: MIT
---

# Desi Targeting Photometry

## Core Workflow

1. Identify whether the user is asking about target selection, observed spectra,
   photometric properties, or a parent imaging sample. These are related but not
   interchangeable.
2. Preserve `TARGETID`, sky position, release, target bit columns, survey, and
   program when joining spectroscopic and photometric data.
3. Use DESI target bits to define intended target classes. Use `SPECTYPE` and
   redshift catalogs to describe spectroscopic outcomes.
4. Distinguish target selection from fiber assignment. A selected target can be
   available to a tile, assigned a fiber, observed, coadded, and successfully
   redshifted in separate steps.
5. For Legacy Surveys photometry, inspect whether quantities are fluxes,
   extinction-corrected fluxes, inverse variances, mask bits, or derived
   magnitudes before applying cuts.
6. Prefer official `desitarget` masks when available. If not available, point to
   the relevant DESI data model or target selection paper instead of inventing
   bit definitions.
7. Record parent catalog release and cross-match method for every derived sample.

## Reference

Read `references/targets-and-photometry.md` before interpreting target classes,
photometric columns, or target bits.

## Helper Script

Use `scripts/inspect_targets.py` to inspect target-bit columns and survey/program
distributions in a FITS catalog:

Paths are relative to this skill's directory.

```bash
python3 scripts/inspect_targets.py /path/to/targets.fits
```

## Guardrails

- Do not infer intended target class solely from `SPECTYPE`.
- Do not mix Legacy Surveys releases without stating the release and column
  semantics.
- Do not treat target selection flags, fiber assignment outcomes, and redshift
  success flags as the same concept.

## See Also

- `desi-data-access` for target catalog paths.
- `desi-redshift-catalogs` for spectroscopic outcomes and redshift quality.
- `desi-spectra-analysis` for spectral inspection after target selection.
- `desi-galaxy-samples` (BGS, LRG, ELG) and `desi-qso` for tracer-specific
  target context.
