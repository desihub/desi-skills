# Lyman-Alpha Forest Products

Use this reference when working with DESI high-redshift QSO forest products.

Official sources:

- DR1 Ly-alpha QSO redshift VAC: `https://data.desi.lbl.gov/doc/releases/dr1/vac/zlya/`
- DR1 Ly-alpha delta VAC: `https://data.desi.lbl.gov/doc/releases/dr1/vac/lya-deltas/`
- DR1 Ly-alpha correlation VAC: `https://data.desi.lbl.gov/doc/releases/dr1/vac/lya-correlations/`
- DR1 DLA VACs: `https://data.desi.lbl.gov/doc/releases/dr1/vac/dla-cnn-gp/`, `https://data.desi.lbl.gov/doc/releases/dr1/vac/dla-toolkit/`
- EDR Ly-alpha VAC: `https://data.desi.lbl.gov/doc/releases/edr/vac/lymanalpha/`
- Ly-alpha VAC data model: `https://desidatamodel.readthedocs.io/en/latest/DESI_ROOT/vac/RELEASE/lya/index.html`
- DR1 known issues: `https://data.desi.lbl.gov/doc/releases/dr1/known-issues/`

## Product Layers

- Parent QSO catalog: defines which quasars are eligible for forest work and
  provides redshifts and QSO-specific flags.
- Forest spectra or deltas: continuum-normalized forest transmission products,
  often produced by established forest pipelines such as picca-style workflows.
- Masks: wavelength, sky-line, BAL, DLA, and quality masks that determine which
  pixels enter an analysis.
- Correlations and covariance products: derived measurements for BAO and
  cosmology workflows.
- Cosmology products: released chains, likelihood inputs, or summary products.

## DR1 Products

For DR1/Iron Ly-alpha forest work, start from released VACs rather than raw
Redrock QSO rows unless the task is explicitly pipeline reproduction:

```text
vac/dr1/zlya/
vac/dr1/lya-deltas/v1.0/          # picca deltas: delta-lya-0-0/, delta-lyb-0-0/, delta-ciii-0-0/
vac/dr1/lya-correlations/v1.0/    # cf_*_exp.fits, dmat_*.fits, full-covariance-smoothed.fits
vac/dr1/dla-cnn-gp/v1.0/          # DLA catalog, CNN + Gaussian-process finders
vac/dr1/dla-toolkit/v2.0/         # DLA catalog, template fitting (v1.0 also present)
```

The DR1 `zlya` VAC contains Ly-alpha Working Group QSO redshifts for Main Survey
dark-time quasars selected from DR1 `z > 1.6` objects with accepted Redrock
warning states (`ZWARN` 0 or 4). The DESI known-issues page notes that raw
Redrock Ly-alpha QSO redshifts are increasingly underestimated at high redshift,
so use `zlya` when high-redshift QSO redshift precision matters.

The DR1 `lya-deltas` VAC contains measured forest fluctuations produced with
`picca`, one directory per region, each with `Delta/delta-HEALPIX.fits.gz`,
`Log/`, the `picca_delta.ini` used, and the continuum-fitting mask. All use
observed wavelengths 3600-5772 Angstrom on a linear 0.8 Angstrom grid; the
rest-frame windows (from each `picca_delta.ini`) are:

| Directory | Region | Rest-frame window |
|---|---|---|
| `delta-lya-0-0` | Ly-alpha forest | 1040-1205 Angstrom |
| `delta-lyb-0-0` | Ly-beta region | 920-1020 Angstrom |
| `delta-ciii-0-0` | C III side band (metal/calibration studies) | 1600-1850 Angstrom |

The DR1 `lya-correlations` VAC contains the Lya x Lya, Lya x Lyb, QSO x Lya
and QSO x Lyb correlation functions, their distortion matrices, and the
smoothed full covariance, for Ly-alpha BAO workflows. For DLA masking, the two
DLA catalogs (`DLACAT` HDU, join on `TARGETID`) use different finders; record
which one, and the confidence or `DELTACHI2` cut, you apply. Use these released
derived products for published-style measurements instead of rebuilding them
from spectra by default.

## EDR Products

For EDR/Fuji Ly-alpha reproducibility, use:

```text
vac/edr/lya/fuji/v0.3/
```

Keep EDR/Fuji forest products separate from DR1/Iron products. EDR products are
appropriate for Survey Validation and EDR-paper reproducibility. Pick the
release with the rule in the `desi-data-access` skill.

In the EDR/Fuji data model, the Ly-alpha VAC has:

```text
Delta/delta-HEALPIX.fits.gz
Log/delta_attributes.fits.gz
Log/delta_attributes_iterationITERATION.fits.gz
Log/rejection_log.fits.gz
```

`Delta/delta-HEALPIX.fits.gz` is the main `picca` delta-extraction product for
one HEALPix. Its HDUs are `LAMBDA` for the wavelength grid, `METADATA` for
per-forest metadata, `DELTA` for unitless flux-transmission fluctuations,
`WEIGHT` for per-wavelength forest weights, and `CONT` for the
mean-transmission-weighted continuum, `Fbar(z) * C_q(lambda)` (the expected
flux, so `flux = CONT * (1 + DELTA)`), in `10**-17 erg/(s cm2 Angstrom)`.
DR1 files use the same layout, except the delta HDU is `DELTA_BLIND` (the
DR1 analysis was blinded) and `CONT` carries no `BUNIT`.

Important EDR/Fuji data-model details:

- `METADATA` includes both `LOS_ID`, the `picca` line-of-sight identifier, and
  DESI `TARGETID`; use `TARGETID` for DESI catalog joins.
- `METADATA` `RA` and `DEC` are in radians, not degrees.
- `DELTA` (`DELTA_BLIND` in DR1), `WEIGHT`, and `CONT` are 2-D images. Read
  with `fitsio` or `astropy`, the numpy shape is `(n_forest, n_lambda)`: row
  `i` matches `METADATA` row `i`, and columns match `LAMBDA` (FITS `NAXIS1`
  is the wavelength axis). Pixels outside a forest are NaN in all three; use
  `np.isfinite` before summing.
- `Log/delta_attributes*.fits.gz` contains stacked-delta summaries, fitted
  variance functions, mean quasar continuum, and continuum-fit metadata.
- `Log/rejection_log.fits.gz` records rejected forest statistics, including
  `FOREST_SIZE` and `REJECTION_STATUS`; use it when diagnosing missing or
  rejected forests.

## Provenance To Record

- DESI release and spectroscopic production, for example DR1/Iron or EDR/Fuji.
- Parent QSO catalog path and version.
- Forest product path and version.
- HEALPix delta file path and whether `Delta/` or `Log/` products were used.
- Redshift range and rest-frame wavelength range.
- BAL, DLA, sky-line, and continuum masks applied.
- Any covariance, distortion-matrix, or cosmology-product version.

## Analysis Rules

- Use released forest products when asking for measurements or cosmology inputs.
- Use raw spectra only for inspection, troubleshooting, or pipeline reproduction.
- Propagate masks and continuum information through all derived products.
- For BAL/DLA handling, follow the forest product documentation rather than
  inventing ad hoc cuts.

---
_Last verified against DR1 (iron) and EDR (fuji): 2026-06-24. DR1 delta HDUs, shapes, NaN padding and picca windows, and DLA VAC files checked 2026-12-04._
