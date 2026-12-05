# Targets And Photometry

Use this reference when connecting DESI spectroscopic rows to target selection
and imaging properties.

Official sources:

- DESI data organization: `https://data.desi.lbl.gov/doc/organization/`
- Public database access: `https://data.desi.lbl.gov/doc/access/database/`
- DESI bitmask data model: `https://desidatamodel.readthedocs.io/en/latest/bitmasks.html`
- Legacy Surveys DR9 imaging bitmasks: `https://www.legacysurvey.org/dr9/bitmasks/`
- DR1 known issues: `https://data.desi.lbl.gov/doc/releases/dr1/known-issues/`
- EDR known issues: `https://data.desi.lbl.gov/doc/releases/edr/known-issues/`

## Separate These Concepts

- Target selection: why an object was selected for possible observation.
- Fiber assignment: whether and how a fiber was assigned on a tile.
- Availability: whether a target was geometrically reachable by at least one
  positioner on a tile.
- Observation count state: whether a target still needed more observations after
  previous passes.
- Spectroscopic classification: what the pipeline inferred from the spectrum.
- Redshift success: whether the redshift fit passed selected quality criteria.
- Photometric parent sample: the imaging catalog from which target candidates
  were selected.

These concepts often share `TARGETID` and sky position, but they are not
substitutes for one another.

## Target Bit Column Names

| Column | Scope |
|---|---|
| `DESI_TARGET` | Main Survey dark- and bright-time science targets |
| `BGS_TARGET` | Bright Galaxy Survey target bits |
| `MWS_TARGET` | Milky Way Survey target bits |
| `SCND_TARGET` | Secondary target bits |
| `SV1_DESI_TARGET`, `SV1_BGS_TARGET`, `SV1_MWS_TARGET`, `SV1_SCND_TARGET` | SV1 equivalents |
| `SV2_DESI_TARGET`, `SV2_BGS_TARGET`, `SV2_MWS_TARGET`, `SV2_SCND_TARGET` | SV2 equivalents |
| `SV3_DESI_TARGET`, `SV3_BGS_TARGET`, `SV3_MWS_TARGET`, `SV3_SCND_TARGET` | SV3 equivalents |

The correct column set depends on the survey phase of the row. Inspect `SURVEY`
before choosing which bit column to read.

## Common Target Classes

- LRG: luminous red galaxy targets, usually dark-time extragalactic targets.
- ELG: emission-line galaxy targets, usually dark-time extragalactic targets.
- QSO: quasar targets, including high-redshift Lyman-alpha forest targets.
- BGS: Bright Galaxy Survey targets, bright-time extragalactic targets.
- MWS: Milky Way Survey stellar targets, bright-time targets.
- Standards, sky, and calibration targets: needed for observations and pipeline
  calibration; handle separately from science targets.

## Bright-Time Targets

BGS observations use `PROGRAM == 'bright'`; MWS shares the bright program. BGS
has multiple target-bit-defined subsamples such as bright and faint selections.
MWS targets are stellar; velocity precision and stellar-parameter quality can be
more relevant than cosmological redshift accuracy. Bright-time LSS products and
random catalogs are distinct from dark-time products.

## Bit Masks

Use official DESI target mask definitions when interpreting bit columns. If the
`desitarget` package is installed, prefer its mask utilities. Otherwise, consult
the DESI bitmask data model and the canonical target-mask YAML files linked from
that page.

Do not hard-code bit numbers from memory. DESI has multiple target bit columns
and release-dependent context.

Target masks record reasons a target was selected for DESI observations. They
appear in `*_TARGET` columns in `TARGETS`, `FIBERASSIGN`, and `FIBERMAP` tables.
Common stable target bits listed by the DESI data model include:

| Bit name | Bit number | Meaning |
|---|---:|---|
| `LRG` | 0 | Luminous red galaxy target |
| `ELG` | 1 | Emission-line galaxy target |
| `QSO` | 2 | Quasar target |
| `SKY` | 32 | Blank sky location |
| `STD_*` | 33-35 | Standard-star target classes |
| `BGS_ANY` | 60 | At least one BGS bit is set |
| `MWS_ANY` | 61 | At least one MWS bit is set |
| `SCND_ANY` | 62 | At least one secondary-target bit is set |

Treat these as routing aids, not a substitute for reading the relevant target
mask. Main Survey target bits are defined in the main `DESI_TARGET`,
`BGS_TARGET`, `MWS_TARGET`, and `SCND_TARGET` masks; Survey Validation phases
use `SV1_*`, `SV2_*`, and `SV3_*` masks whose detailed bit names and semantics
can differ.

`OBSCONDITIONS` is also a bitmask. Main Survey target masks use values such as
`DARK`, `BRIGHT`, `BACKUP`, `TWILIGHT12`, and `TWILIGHT18` to indicate observing
conditions in which a target class may be observed. It is not itself a target
class.

## Legacy Surveys Imaging Release

DESI Main Survey target selection used Legacy Surveys DR9 north and south
imaging. DR9 and DR10 use different photometric calibrations, morphological
models, and catalog columns. Do not apply Main Survey target-selection cuts to
DR10 photometry without re-deriving those cuts for DR10.

## Galactic Extinction

Legacy Surveys flux columns named `FLUX_*` are not corrected for Galactic
extinction. Columns named `FLUX_IVAR_*` are inverse variances. For
extinction-corrected magnitudes, apply the MW transmission following Legacy
Surveys documentation. DESI target selection applied extinction corrections
before computing target bits.

Fluxes are in nanomaggies, so the extinction-corrected AB magnitude is

```text
mag = 22.5 - 2.5 * log10(FLUX_X / MW_TRANSMISSION_X)
MW_TRANSMISSION_X = 10**(-0.4 * R_X * EBV)
R_g, R_r, R_z = 3.214, 2.165, 1.211   R_W1, R_W2 = 0.184, 0.113
```

(Legacy Surveys catalog page; BASS/MzLS use the DECam coefficients). Target
catalogs and the DR1 QSO catalog carry `MW_TRANSMISSION_*`; v1 zcatalogs carry
`EBV` but not `MW_TRANSMISSION_*`, so compute it from `EBV` with the
coefficients above. Guard against `FLUX_X <= 0` before taking the log.

## Photometry

DESI target selection is tied to Legacy Surveys imaging. Before applying
photometric cuts:

- Identify the Legacy Surveys release.
- Distinguish flux, inverse variance, mask bits, and derived magnitude columns.
- Confirm whether values are corrected for Galactic extinction.
- Preserve `RA`, `DEC`, `TARGETID`, and source/cross-match metadata.
- Keep WISE bands and optical bands separate in documented units.

Legacy Surveys imaging masks are not DESI target-selection masks. `MASKBITS`
summarizes imaging-quality and bright-object context in Tractor and sweep
catalogs, including bits such as `NPRIMARY`, `BRIGHT`, `SATUR_G/R/Z`,
`ALLMASK_G/R/Z`, `WISEM1`, `WISEM2`, `BAILOUT`, `MEDIUM`, `GALAXY`, and
`CLUSTER`. `WISEMASK_W1` and `WISEMASK_W2` have the same WISE artifact bit
definitions for their respective bands, including bright-star, spike, ghost,
latent, halo, and saturation masks. Use the Legacy Surveys DR9 bitmask
documentation for these imaging masks.

Legacy Surveys DR9 photometry VACs are available when a workflow needs released
target plus Tractor photometry tables instead of reconstructing joins manually:

```text
# DR1/Iron
vac/dr1/lsdr9-photometry/iron/v1.1/

# EDR/Fuji
vac/edr/lsdr9-photometry/fuji/v2.1/
```

See `https://data.desi.lbl.gov/doc/releases/dr1/vac/lsdr9-photometry/` and
`https://data.desi.lbl.gov/doc/releases/edr/vac/lsdr9-photometry/`.

## Secondary Targets

Secondary targets, identified by non-zero `SCND_TARGET` values or survey-specific
secondary columns, are observed opportunistically on fibers not allocated to
primary science targets. They do not follow the same target density,
completeness, or fiber-assignment strategy as primary targets. Treat them
separately from LRG/ELG/QSO/BGS/MWS analyses unless the science case explicitly
requires them.

## Fiber Assignment Context

Fiber assignment takes an input set of tiles, a focal-plane/hardware model, sky
and standard-star inputs, and MTL-style target catalogs, then assigns fibers
according to reachability, priorities, requested observations, and collision
constraints. The assignment result is not the same as target selection.

Important columns and concepts:

- `PRIORITY` or `PRIORITY_INIT`: target-class priority used by fiber assignment.
- `SUBPRIORITY`: random tie-breaker within otherwise equal-priority targets.
- `NUMOBS_INIT`: requested number of observations.
- `NUMOBS_MORE`: remaining requested observations after previous passes.
- `FAFLAVOR`: tile/program flavor used in some operations products, such as
  `maindark` or `mainbright`.

Among targets with the same priority, targets needing more remaining observations
can be attempted before otherwise similar targets with fewer remaining
observations. For survey-level simulations or completeness studies, update MTL
state between passes rather than treating each pass as independent.

For EDR/SV1, the DESI known-issues page notes that proper motion was applied in
Fiberassign at the tile design date, changing `TARGET_RA`, `TARGET_DEC`, and
`REF_EPOCH` from the input photometry while remaining internally consistent.
For EDR/Fuji, it also notes that `SUBPRIORITY` values were overwritten during
Survey Validation and propagated into `FIBERMAP`. Do not use those original EDR
values as pristine parent-target tie-breakers without checking the relevant EDR
documentation.

## Joining Spectra To Photometry

Preferred join key is `TARGETID` when both tables come from DESI products. For
external catalogs, use sky-coordinate matching with an explicit angular radius
and record duplicate handling.

Public database table names and columns are lowercase. Astro Data Lab maps NERSC
schema `iron` to `desi_dr1` and NERSC schema `fuji` to `desi_edr`. The public
database includes catalog-level table families such as `target`, `fiberassign`,
`photometry`, `zpix`, and `ztile`, but it does not provide the spectra
themselves or most VACs.

Report:

- Catalog releases and paths.
- Join key or match radius.
- Row counts before and after the join.
- Any target bit, photometric, redshift, or quality cuts.

---
_Last verified against DR1 (iron) and EDR (fuji): 2026-06-24_
