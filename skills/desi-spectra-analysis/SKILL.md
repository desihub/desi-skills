---
name: desi-spectra-analysis
description: Use when an agent needs to read, plot, inspect, analyze, or explain DESI spectra, coadds, spectral arms, wavelength grids, flux/ivar/mask arrays, fiber maps, TARGETID matching, redrock classifications, sky residuals, rest-frame spectra, or line measurements from DESI FITS spectral products.
license: MIT
---

# Desi Spectra Analysis

## Core Workflow

1. Pick the release with the rule in the `desi-data-access` skill (if none is
   named, ask; offer the newest public and newest internal release).
2. Locate the spectrum product. Prefer HEALPix coadds (`healpix/`; in
   `nevis`/`matterhorn` and later, uniqpix coadds under `spectra/`) for
   object-centric full-depth spectra; use tile products when the task is explicitly about a
   tile, night, exposure, or observing history.
3. If starting from a catalog, keep `TARGETID`, `SURVEY`, `PROGRAM`, and
   `HEALPIX` (or `UNIQPIX`) so the spectrum file can be located unambiguously.
4. Match by `TARGETID` through the `FIBERMAP` or equivalent table extension.
5. Read all available arms. DESI spectra are split across blue, red, and
   infrared arms, commonly represented as `B_*`, `R_*`, and `Z_*` extensions in
   FITS products. The coadd wavelength grids are B: 3600-5800 Angstrom, R:
   5760-7620 Angstrom, Z: 7520-9824 Angstrom (linear, 0.8 Angstrom steps,
   vacuum).
6. Carry wavelength, flux, inverse variance, mask, resolution metadata, and
   redshift provenance together. Do not detach a plotted spectrum from its file,
   target, and redshift catalog source.
7. Apply masks and inverse-variance awareness before quantitative line fitting.
8. For rest-frame plots or line IDs, use a redshift from an explicit catalog row
   and state whether it is pipeline redrock, a VAC value, or a user-provided
   redshift.

## Helper Script

Use `scripts/plot_spectrum.py` for a quick diagnostic plot from a DESI coadd-like
FITS file:

Paths are relative to this skill's directory.

```bash
python3 scripts/plot_spectrum.py coadd-main-dark-31542.fits --targetid 39627848784286649 --output spectrum.png
```

Read `references/spectra-products.md` for details on file choice, array
semantics, plotting conventions, and common pitfalls.

## Guardrails

- Do not assume all DESI spectral files have identical extension layouts. Inspect
  HDU names first.
- Do not smooth, rebin, or continuum-normalize spectra without preserving the
  original data and documenting the transformation.
- Do not collapse `b`, `r`, and `z` arms into one grid unless the analysis can
  tolerate camera-boundary and resolution effects.
- Treat sky residuals, masks, and low inverse variance regions as analysis
  inputs, not cosmetic artifacts.
- Avoid making astrophysical claims from a single plotted spectrum without
  checking redshift quality and target provenance.

## See Also

- `desi-data-access` for locating spectra and redrock companion files.
- `desi-redshift-catalogs` for redshift provenance and quality flags.
- `desi-targeting-photometry` for target context and imaging quantities.
- `desi-vacs` for catalog-level line measurements and derived physical
  quantities.
