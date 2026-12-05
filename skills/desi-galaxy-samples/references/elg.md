# ELG

Use this reference for DESI emission-line galaxy sample choices and provenance.

Official sources:

- EDR One-Percent Survey ELG mocks: `https://data.desi.lbl.gov/doc/releases/edr/vac/uchuu/`
- DR1 known issues: `https://data.desi.lbl.gov/doc/releases/dr1/known-issues/`
- EDR known issues: `https://data.desi.lbl.gov/doc/releases/edr/known-issues/`

## What ELG Is

ELG targets are emission-line galaxy candidates selected for dark-time
extragalactic science. Their useful redshifts often come from strong nebular
emission lines, especially [O II], so redshift-quality behavior differs from LRG
or BGS samples.

## Sample Definition

Use DESI target bits or documented ELG LSS catalogs. Common ELG product names can
include subsample labels such as `ELG_LOP` or `ELG_LOPnotqso` (the DR1 clustering sample: ELG_LOP targets with QSO targets removed); treat those labels
as part of the sample definition and record them in outputs.

Typical ELG redshifts are roughly `0.6 < z < 1.6`, but this is a sanity check,
not a complete sample definition.

## DR1 Redshift Success Criterion

For v1 catalogs (DR1 `iron`), the DR1 LSS analysis counts an ELG observation as
a success when (DESI 2024 II, arXiv:2411.12020, Sec. 3 and Table 3; the same
cut is in `desispec.validredshifts`):

```text
OII_FLUX > 0  and  OII_FLUX_IVAR > 0
and  log10(S_OII) + 0.2 * log10(DELTACHI2) > 0.9
S_OII = OII_FLUX * sqrt(OII_FLUX_IVAR)      # [OII] doublet signal-to-noise
```

There is no `ZWARN` requirement: ELGs with `ZWARN` bit 2 (`SMALL_DELTA_CHI2`)
can pass, so don't add `ZWARN == 0`.

`OII_FLUX`/`OII_FLUX_IVAR` are not in v1 zcatalogs. Take them from the
`emline-*.fits` files next to the coadds (HDU `EMLINEFIT`, rows matched to the
companion `redrock-*.fits`; join on `TARGETID`). FastSpecFit fits the [OII]
lines differently, so its fluxes are not the input this cut was calibrated on. DR1 clustering uses `0.8 < z < 1.6` (bins `0.8-1.1`,
`1.1-1.6`). For v2 catalogs (DR3 productions only, so far) use `GOOD_Z_ELG`,
and `OII_FLUX` is in the `-extra` file.

## Quality And Provenance

Record:

- release and spectroscopic production;
- target-bit columns and target version;
- ELG subsample label;
- parent zcatalog path and LSS catalog path, if any;
- `ZWARN`, `DELTACHI2`, `COADD_FIBERSTATUS`, and redshift range cuts;
- redshift-success or line-quality criteria from the relevant DESI paper;
- LSS weights and random catalog set for clustering work.

For both EDR/Fuji and DR1/Iron, DESI known-issues documentation cautions that
Redrock galaxy fits above `z = 1.6` are not appropriate for standard LSS galaxy
samples. The standard ELG sanity range ending near `z = 1.6` is therefore more
than a convention; do not extend ELG galaxy samples above it without a
documented science reason and additional validation.

## EDR-Specific Mocks

The EDR Uchuu VAC provides One-Percent Survey ELG lightcones over
`0.88 < z < 1.34`:

```text
vac/edr/uchuu/
```

Use these for EDR/SV mock workflows. They are not substitutes for DR1 ELG LSS
data catalogs, DR1 random catalogs, or DR1 covariance mocks.

## Common Mistakes

- Treating every galaxy-classified spectrum as an ELG.
- Ignoring the distinction between ELG subsamples.
- Using a generic redshift-quality threshold without checking ELG-specific
  criteria.
- Building clustering samples directly from zcatalogs instead of LSS catalogs.

---
_Last verified against DR1 (iron) and EDR (fuji): 2026-06-24. Success criterion checked against arXiv:2411.12020 Sec. 3 on 2026-12-03._
