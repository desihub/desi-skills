# LSS Catalogs

Use this reference for DESI large-scale structure catalog selection and
provenance.

Official sources:

- DESI data organization: `https://data.desi.lbl.gov/doc/organization/`
- DR1 release page (LSS section, version list): `https://data.desi.lbl.gov/doc/releases/dr1/`
- DR1 Guadalupe LSS VAC page: `https://data.desi.lbl.gov/doc/releases/dr1/vac/lss/`
- EDR LSS VAC page: `https://data.desi.lbl.gov/doc/releases/edr/vac/lss/`
- LSS VAC data model: `https://desidatamodel.readthedocs.io/en/latest/DESI_ROOT/vac/RELEASE/lss/index.html`
- EDR Uchuu VAC page: `https://data.desi.lbl.gov/doc/releases/edr/vac/uchuu/`

## DR1 Paths

DR1 public LSS catalog versions include:

```text
survey/catalogs/dr1/LSS/iron/LSScats/v1.2/
survey/catalogs/dr1/LSS/iron/LSScats/v1.5/
survey/catalogs/dr1/LSS/iron/LSScats/v1.5pip/
```

For most clustering analyses, use files with `clustering` in their names. These
are optimized for clustering measurements and are not interchangeable with raw
zcatalog files.

The DR1 VAC directory also contains a Guadalupe supplementary LSS product:

```text
vac/dr1/lss/guadalupe/v1.0/
```

Use the Guadalupe supplement only for analyses that explicitly need the
Guadalupe production (the first two months of the Main Survey). For full DR1/Iron clustering analyses,
start from the DR1 survey catalog paths above and match the version to the
publication or analysis note.

## EDR LSS VAC

EDR LSS products live under:

```text
vac/edr/lss/v2.0/
```

Use these for EDR/SV reproducibility or One-Percent Survey analyses. Do not mix
EDR/Fuji LSS products with DR1/Iron LSS products in the same clustering
measurement unless the goal is an explicit cross-release comparison.

Within EDR `v2.0`, `LSScats/clustering/` contains the final clustering-ready
data and random catalogs. `LSScats/full/` contains one row per reachable target
with more target, fiber-assignment, and spectroscopic detail; the clustering
catalogs are derived from these full catalogs. EDR-only intermediate directories
such as `inputs_wspec/`, `potential_assignments/`, and `altmtl/` are for
reproduction and diagnostics, not the normal starting point for clustering.

## Catalog Versions

DR1 publicly exposes `v1.2`, `v1.5`, and `v1.5pip`. `v1.2` is the version used
for the DR1 BAO analysis and `v1.5` for the DR1 full-shape analysis; `v1.5pip`
has the same layout as `v1.5` plus `BITWEIGHTS`/`PROB_OBS` in the clustering
files and `{BRIGHT,DARK}_bitweights.fits`, for PIP-weighted small-scale
clustering. Appendix B of DESI 2024 II (arXiv:2411.12020) lists the fixes
between versions; the DR1 paper (arXiv:2503.14745, Table 9) recommends `v1.5`
for clustering on scales above the fiber patrol radius (~90 arcsec). Match the
version to the publication the user is reproducing; otherwise use `v1.5`. `make_desi_urls.py`
(`desi-data-access`) defaults to `v1.5`; that is a convenience, not a science
recommendation.

Do not mix versions within a single analysis.

## Standard Weight Columns

| Column | Meaning |
|---|---|
| `COMP_TILE` | Assignment completeness for targets of the same type with the same tile set |
| `FRACZ_TILELOCID` | Fraction of targets at a tile-location with an observation after forcing each target to one tile-location |
| `BITWEIGHTS` | Two 64-bit masks encoding assignment across 128 alternative assignment histories |
| `PROB_OBS` | Fraction of 128 alternative assignment histories in which the target was assigned |
| `NZ` | Comoving tracer number density at the target redshift, in `h^3 Mpc^-3` |
| `WEIGHT_COMP` | Fiber-assignment completeness correction |
| `WEIGHT_SYS` | Imaging systematic correction |
| `WEIGHT_FKP` | FKP signal-to-noise optimization weight |
| `WEIGHT_ZFAIL` | Redshift failure correction |
| `WEIGHT` | Combined completeness, imaging-systematic and redshift-failure weight. It does **not** include `WEIGHT_FKP` |

For pair counts use `WEIGHT * WEIGHT_FKP` (on data and randoms), the standard
DESI choice; use `WEIGHT` alone only when you deliberately want no FKP
weighting. Don't rebuild `WEIGHT` from its components: in DR1 v1.5 it is not
exactly `WEIGHT_COMP * WEIGHT_SYS * WEIGHT_ZFAIL`. Never drop individual weight components without understanding
their effect on clustering amplitude and covariance.

## PIP And AltMTL Completeness

PIP weighting corrects for fiber-assignment incompleteness at small angular
scales. In the EDR LSS data model, clustering data catalogs include `BITWEIGHTS`
and `PROB_OBS`; random catalogs do not include `BITWEIGHTS`. For PIP-weighted
measurements, pairwise inverse-probability weights from `BITWEIGHTS` replace
the fiber-assignment completeness part of the data weight only: keep the
imaging-systematic, redshift-failure and FKP weights on the data, keep `WEIGHT`
(times `WEIGHT_FKP`) on the randoms, and add angular up-weighting. In DR1 use
`v1.5pip`. PIP-weighted clustering
is more accurate for small-scale measurements but is significantly more complex
to implement. Consult the release-specific LSS methodology paper before using
these columns.

## File Naming

### DR1 (`iron`, `LSScats/v1.5`)

DR1 files sit in one flat directory,
`survey/catalogs/dr1/LSS/iron/LSScats/v1.5/`, split by **galactic cap**
(`NGC`/`SGC`), not by photometric region:

```text
{TRACER}_{NGC,SGC}_clustering.dat.fits
{TRACER}_{NGC,SGC}_{RANN}_clustering.ran.fits
{TRACER}_{NGC,SGC}_nz.txt
{TRACER}_full{VETO}.dat.fits
{TRACER}_{RANN}_full{VETO}.ran.fits
{TRACER}_frac_tlobs.fits
hpmaps/
```

`TRACER` is `BGS_ANY`, `BGS_BRIGHT`, `BGS_BRIGHT-21.5`, `LRG`, `ELG_LOPnotqso`,
`LRG+ELG_LOPnotqso` (clustering files only) or `QSO`. `RANN` runs 0–17. `VETO`
is blank, `_HPmapcut` or `_noveto`. Check with
`ls /dvs_ro/cfs/cdirs/desi/public/dr1/survey/catalogs/dr1/LSS/iron/LSScats/v1.5/`
or the matching `https://data.desi.lbl.gov/public/dr1/...` URL.

### EDR (`vac/edr/lss/v2.0`) and DR1 Guadalupe VAC (`vac/dr1/lss/guadalupe/v1.0`)

Both use `clustering/` and `full/` subdirectories and the photometric region
(`N`/`S`), but their tracer names differ:

```text
LSScats/clustering/{TARGET}_{PHOTSYS}_clustering.dat.fits
LSScats/clustering/{TARGET}_{PHOTSYS}_{RANN}_clustering.ran.fits
LSScats/full/{TARGET}_full{VETO}.dat.fits
LSScats/full/{TARGET}_{RANN}_full{VETO}.ran.fits
LSScats/{TARGET}_{PHOTSYS}_nz.txt
```

In EDR (SV3 target classes), `TARGET` values include dark-time `QSO`, `ELG`,
`ELGnotqso`, `ELG_HIP`, `ELG_HIPnotqso`, `LRG`, and `LRG_main`, plus
bright-time `BGS_ANY` and `BGS_BRIGHT`. Guadalupe uses Main Survey names (e.g.
`ELG_LOPnotqso`); list its `LSScats/clustering/` directory before assuming a
name. `PHOTSYS` is `N` or `S`. `RANN` is a random catalog number from 0
through 17. `VETO` is blank after angular vetos have been applied and `_noveto`
before those vetos.

For large-scale clustering, `RA`, `DEC`, `Z`, `WEIGHT` and `WEIGHT_FKP` are
sufficient for standard statistics. Apply any cuts made to data
catalogs equally to their paired random catalogs.

## Spectroscopic Completeness Diagnostics

For diagnostic completeness calculations outside released LSS catalogs, keep the
steps separate:

- parent targets define what could have been observed in the region;
- fiber assignment outputs define which targets were available or assigned;
- exposure fibermaps define what actually received a fiber in observed
  exposures;
- redrock or ZMTL-style products define which observations produced acceptable
  redshifts.

Overlapping tiles create repeated `TARGETID` rows, so deduplicate only after
deciding whether the measurement is target-level, tile-level, or exposure-level.
For science clustering, prefer the released LSS catalogs because they already
encode the DESI completeness model, randoms, and weights.

## ELG Sample Split

DR1 defines ELG subsamples by target selection priority and overlap criteria.
The DR1 clustering sample is `ELG_LOPnotqso`: low-priority (`ELG_LOP`) targets with
QSO targets removed. DR1 also provides a combined `LRG+ELG_LOPnotqso` sample. Check the relevant paper or
catalog documentation to determine which subsample is intended before combining
or comparing results.

EDR LSS VAC naming uses `ELG_HIP` for the higher-priority subset and
`ELGnotqso`/`ELG_HIPnotqso` for ELG selections with QSO targets removed. QSO has
the highest priority, so objects satisfying both QSO and ELG selections may
belong in QSO analyses rather than ELG analyses depending on the science case.

## Imaging Footprint And Galactic Extinction

LSS clustering catalogs apply imaging footprint masks and Galactic extinction
cuts. Verify that any custom sky-region cut respects the same mask. Objects near
masked regions may have elevated imaging-systematic weights that require
additional scrutiny.

## Mocks

DR1 public mocks are under:

```text
survey/catalogs/dr1/mocks/
```

The public DR1 release includes:

- EZmocks: 1000 approximate realizations for covariance estimation.
- AbacusSummit mocks: 25 higher-fidelity realizations for validation and
  systematic tests.

EDR includes Uchuu-DESI One-Percent Survey lightcones under:

```text
vac/edr/uchuu/
```

The EDR Uchuu VAC provides 102 lightcones for BGS Bright, LRG, ELG, and QSO,
split by North and South One-Percent Survey hemispheres, plus matched random
files. Use these for EDR/SV mock workflows, not as substitutes for DR1
covariance mocks.

## Provenance To Record

- Release: for example `dr1` or `edr`.
- Spectroscopic production: for example `iron` for DR1 or `fuji` for EDR.
- LSS catalog version: for example `v1.5`, plus why that version was selected.
- Tracer: LRG, ELG, QSO, BGS, or another documented sample.
- Region: North/South, NGC/SGC, or other split encoded in file names.
- Catalog type: data, random, clustering, full, mock, covariance, or VAC.
- Weights used: completeness, imaging systematics, FKP, PIP/AltMTL where
  applicable.
- Redshift range and target/sample cuts.

## Analysis Rules

- Use random catalogs paired with the data catalog and version.
- Preserve all relevant weights through pair counting or catalog summaries.
- Do not mix LSS versions in a measurement unless explicitly testing version
  differences.
- Do not combine tracers or sky regions without documenting the selection.
- Prefer released cosmology products for BAO/RSD/full-shape constraints when
  the user asks for published numbers rather than pipeline reproduction.

## Common Pitfalls

- Starting from `zall-pix` for clustering because it is easier to read. This
  bypasses LSS-specific masks, completeness, randoms, and weights.
- Dropping random files from a transfer. Data files alone are insufficient for
  standard clustering measurements.
- Treating mock catalogs and data catalogs as if they have identical columns
  without inspecting both.
- Assuming the newest visible catalog directory is the right one for a paper.
  Match the version to the publication or analysis note.

---
_Last verified against DR1 (iron) and EDR (fuji): 2026-06-24. v1.5pip contents and DR1 weight columns checked 2026-12-04._
