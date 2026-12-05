---
name: desi-lya
description: Use when an agent needs to work with DESI Lyman-alpha forest data products, high-redshift quasar forest samples, picca-style deltas, forest masks, BAL/DLA handling, continuum fitting products, forest correlations, or LyA cosmology inputs.
license: MIT
---

# Desi Lya

## Core Workflow

1. Pick the release with the rule in the `desi-data-access` skill (if none is
   named, ask; offer the newest public and newest internal release).
2. Start from released Lyman-alpha forest products when possible. Do not build a
   forest analysis directly from coadd spectra unless reproducing an established
   pipeline.
3. Identify the parent high-redshift QSO catalog and the forest product version.
   Preserve both sets of provenance.
4. Keep BAL, DLA, sky-line, continuum, and wavelength-mask information attached to
   the forest data.
5. Distinguish raw spectra, forest deltas, correlation products, distortion
   matrices, covariance products, and cosmology chains. They answer different
   questions.
6. For individual-object diagnostics, use `desi-spectra-analysis`, but do not
   substitute visual inspection of a coadd for pipeline forest products.

## Reference

Read `references/lya-products.md` before locating forest products or interpreting
forest-specific masks and derived quantities.

## Guardrails

- Do not treat all high-redshift QSOs as usable forest spectra without checking
  masks, BAL/DLA flags, and forest product selections.
- Do not mix forest product versions within a measurement.
- Do not ignore continuum-fitting provenance.
- Do not conflate tracer-QSO clustering samples with Lyman-alpha forest samples.

## See Also

- `desi-qso` for parent quasar catalogs and QSO-specific flags.
- `desi-spectra-analysis` for raw/coadd spectrum inspection.
- `desi-vacs` for value-added catalogs and released cosmology products.
- `desi-data-access` for locating public forest and VAC paths.
