# LRG

Use this reference for DESI luminous red galaxy sample choices and provenance.

Official source for EDR One-Percent Survey LRG mocks:
`https://data.desi.lbl.gov/doc/releases/edr/vac/uchuu/`

## What LRG Is

LRG targets are luminous red galaxies selected for dark-time extragalactic
science. Their target selection uses Legacy Surveys optical and infrared
photometry to select massive galaxies over intermediate redshifts.

## Sample Definition

Use DESI target bits or documented LRG LSS catalogs. Keep target selection and
spectroscopic outcomes separate:

- target bits define intended LRG targeting;
- `SPECTYPE` describes the pipeline spectroscopic class;
- zcatalog quality columns describe redshift confidence;
- LSS catalogs define clustering-ready samples.

Typical LRG redshifts are roughly `0.4 < z < 1.1`, but this is a sanity check,
not a complete sample definition.

## DR1 Redshift Success Criterion

For v1 catalogs (DR1 `iron`), the DR1 LSS analysis counts an LRG observation as
a success when (DESI 2024 II, arXiv:2411.12020, Sec. 3 and Table 3; the same
cut is in `desispec.validredshifts` and `LSS.common_tools.goodz_infull`):

```text
ZWARN == 0  and  DELTACHI2 > 15  and  Z < 1.5
```

DR1 clustering uses `0.4 < z < 1.1`, in bins `0.4-0.6`, `0.6-0.8`, `0.8-1.1`.
For v2 catalogs (DR3 productions only, so far) use `GOOD_Z_LRG` instead.

## Quality And Provenance

Record:

- release and spectroscopic production;
- target-bit columns and target version;
- parent zcatalog path and LSS catalog path, if any;
- `ZWARN`, `DELTACHI2`, `COADD_FIBERSTATUS`, and redshift range cuts;
- North/South or photometric-region treatment;
- LSS weights and random catalog set for clustering work.

## EDR-Specific Mocks

The EDR Uchuu VAC provides One-Percent Survey LRG lightcones over
`0.4 < z < 1.1`:

```text
vac/edr/uchuu/
```

Use these for EDR/SV mock workflows. They are not substitutes for DR1 LRG LSS
data catalogs, DR1 random catalogs, or DR1 covariance mocks.

## Common Mistakes

- Treating every `SPECTYPE == 'GALAXY'` row as an LRG.
- Applying a redshift range without target-bit or LSS catalog selection.
- Ignoring photometric-region differences in target selection or systematics.
- Dropping weights/randoms in clustering analyses.

---
_Last verified against DR1 (iron) and EDR (fuji): 2026-06-24. Success criterion checked against arXiv:2411.12020 Sec. 3 on 2026-12-03._
