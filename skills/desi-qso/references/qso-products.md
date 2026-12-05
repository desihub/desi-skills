# QSO Products

Use this reference when building DESI quasar target, catalog, or tracer samples.

Official sources:

- DR1 release page: `https://data.desi.lbl.gov/doc/releases/dr1/`
- DR1 AGN/Galaxy classification VAC (formerly `agnqso`): `https://data.desi.lbl.gov/doc/releases/dr1/vac/agngal/`
- DR1 Ly-alpha QSO redshift VAC: `https://data.desi.lbl.gov/doc/releases/dr1/vac/zlya/`
- EDR QSO VAC: `https://data.desi.lbl.gov/doc/releases/edr/vac/qso/`
- EDR BAL QSO VAC: `https://data.desi.lbl.gov/doc/releases/edr/vac/balqso/`
- EDR DLA QSO VAC: `https://data.desi.lbl.gov/doc/releases/edr/vac/dlaqso/`
- EDR MgII absorber VAC: `https://data.desi.lbl.gov/doc/releases/edr/vac/mgii-absorber/`
- DR1 known issues: `https://data.desi.lbl.gov/doc/releases/dr1/known-issues/`

## Product Types

- QSO targets: objects selected photometrically as quasar candidates before
  spectroscopy. Target status is not final quasar classification.
- Redrock QSO classifications: pipeline spectroscopic classifications in
  zcatalogs. Useful for inspection, but not always sufficient for final QSO
  samples.
- QSO catalogs and VACs: curated quasar products that may include afterburner
  classification, redshift refinements, BAL/DLA flags, and contaminant rejection.
- Tracer QSOs: quasars used as large-scale structure tracers; their redshift and
  quality selections are science-product dependent.

## Catalog Selection

Prefer the dedicated DESI QSO catalog or QSO VAC for science samples. When joining
to a parent sample:

- preserve `TARGETID`, parent zcatalog `Z`, `ZWARN`, `DELTACHI2`, and any
  QSO-specific redshift or confidence columns;
- report parent rows with and without QSO catalog matches;
- state whether the adopted redshift is from redrock, an afterburner, visual
  inspection, or a VAC value;
- preserve the QSO catalog path, version, release, and spectroscopic production.

For DR1/Iron, the DESI quasar catalog is
`survey/catalogs/dr1/QSO/iron/QSO_cat_iron_cumulative_v0.fits` (HDU `QSO_CAT`,
~2.2M rows, one per QSO-target spectrum kept by the selection, built from
tile-cumulative coadds: `TILEID`, `LASTNIGHT`). Its `Z` is the adopted QSO
redshift; `Z_RR` (Redrock) and `Z_QN` (QuasarNET) are kept alongside, with the
MgII afterburner columns (`DELTA_CHI2_MGII`, ...). This is the catalog the DR1
LSS QSO sample starts from. The per-coadd afterburner outputs sit next to the
redrock files: `qso_qn-*.fits` (QuasarNET line confidences and redshift) and
`qso_mgii-*.fits` (MgII broad-line fit). The quasar catalog logic uses them to
rescue QSOs that Redrock calls galaxies and to replace Redrock's `Z` with
QuasarNET's when they disagree. For AGN/galaxy classification across all
target classes use the `agngal` VAC (the same catalog as `agnqso`, renamed in 2026-02
because it covers all galaxies; both directories exist in `vac/dr1/`). For high-redshift Ly-alpha forest parent samples, use the DR1 `zlya`
VAC when the task needs Ly-alpha Working Group redshifts rather than raw Redrock
redshifts.

For EDR/Fuji, the QSO-related VACs are:

```text
vac/edr/qso/v1.0/              # QSO_cat_fuji_{cumulative,healpix,...}.fits
vac/edr/bal/fuji/v1.0/         # QSO_cat_fuji_{sv1,sv3}_dark_bal_mask_v1.0.fits
vac/edr/dla/fuji/v1/           # DLA catalogs
vac/edr/mgii-absorber/v1.0/    # MgII-Absorbers-EDR*.fits
```

Keep EDR/Fuji QSO products separate from DR1/Iron QSO products unless the task
is explicitly cross-release.

## DR1 Redshift Success Criterion

The DR1 LSS analysis counts a QSO observation as a success when it is **not
rejected by the quasar catalog**, i.e. Redrock, the MgII afterburner or
QuasarNET identifies it as a QSO (DESI 2024 II, arXiv:2411.12020, Sec. 3 and Table 3). QSO is the only DR1 tracer whose
success criterion uses spectral classification. DR1 clustering uses
`0.8 < z < 2.1` for primary analyses (`0.8 < z < 3.5` for the broad
selection), with the redshift from the first tile the QSO was observed on.
For v2 catalogs (DR3 productions only, so far) use `GOOD_Z_QSO` (and
`GOOD_Z_LYA` for Lyman-alpha forest quasars), and `Z_BEST`, which already
switches to QuasarNET's `Z_QSO` where appropriate.

## Quality Checks

- Check `ZWARN` and `DELTACHI2`, but expect QSO-specific products to add
  additional confidence columns or classifications.
- Separate stellar contaminants from confirmed quasars using the curated catalog
  logic when available.
- Treat BAL and DLA flags as science-relevant metadata, not decorative columns.
- For clustering, use LSS QSO catalogs when available rather than hand-filtering
  raw zcatalog rows.

The DR1 known-issues page documents two QSO-specific cautions:

- Raw Redrock Ly-alpha QSO redshifts are systematically underestimated with
  increasing redshift, exceeding 100 km/s at `z > 3`; use the DR1 `zlya` VAC for
  corrected Ly-alpha redshifts when that matters.
- A QuasarNet afterburner issue can create a slight excess near `Z_NEW ~= 1.4`
  and affects some quasars around `1.2 < z < 1.8`; inspect QSO-specific
  afterburner outputs and LSS catalog choices for analyses in that range.

---
_Last verified against DR1 (iron) and EDR (fuji): 2026-06-24. Success criterion checked against arXiv:2411.12020 Sec. 3 on 2026-12-03. DR1 QSO catalog, afterburner files, agngal rename and EDR VAC directories checked 2026-12-04._
