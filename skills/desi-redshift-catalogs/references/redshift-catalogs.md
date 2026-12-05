# Redshift Catalogs

Use this reference for common DESI zcatalog handling decisions.

Official sources:

- DR1 release: `https://data.desi.lbl.gov/doc/releases/dr1/`
- DR1 known issues: `https://data.desi.lbl.gov/doc/releases/dr1/known-issues/`
- EDR release: `https://data.desi.lbl.gov/doc/releases/edr/`
- EDR redshift VAC: `https://data.desi.lbl.gov/doc/releases/edr/vac/zcat/`
- DESI bitmask data model: `https://desidatamodel.readthedocs.io/en/latest/bitmasks.html`

## Catalog Format Versions

Authoritative definitions: the DESI data model,
[v1](https://desidatamodel.readthedocs.io/en/latest/DESI_SPECTRO_REDUX/SPECPROD/zcatalog/v1/index.html)
and
[v2](https://desidatamodel.readthedocs.io/en/latest/DESI_SPECTRO_REDUX/SPECPROD/zcatalog/v2/index.html).

<!-- Update this table when DR1/DR2 v2 catalogs are released. It is the only
     place in this repository that says which productions have v2. -->

| Production (release) | zcatalog versions | New quality flags? |
|---|---|---|
| `fuji` (EDR) | flat `zcatalog/` (no version dir); use the EDR redshift VAC | no |
| `iron` (DR1) | `v1` (`v0` deprecated) | **no** |
| `loa` (DR2, internal) | `v1` | **no** |
| `kibo` (DR2 interim, internal) | `v1`, `v1.1` | no |
| `nevis` (DR3, in progress) | `v2` plus dated snapshots `v2-YYYYMMDD` | **yes** |
| `matterhorn` (DR3 practice run: for developing analyses, not for publication) | `v2` | **yes** |
| `jura` (old, unreleased; not for new work) | `v1` | no |

**Only `nevis` and `matterhorn` have v2 catalogs today.** v2 catalogs for DR1 and
DR2 are planned but do not exist yet, so do not look for `zcatalog/v2/`,
`Z_BEST`, `Z_CONF`, `GOOD_SPEC` or `GOOD_Z_*` in `iron`, `loa`, `kibo`,
`jura` or `fuji`. Disk is the final word: check with `ls <production>/zcatalog/` or the
desi-nersc skill's `desi_prods.sh`. A dated `v2-YYYYMMDD` directory is a
snapshot; use plain `v2` unless the user asks for a date.

### v1 (all public releases, DR2)

One file per catalog (`zall-pix-*.fits`, `zpix-*`, `ztile-*`), with the Redrock
columns `Z`, `ZERR`, `ZWARN`, `SPECTYPE`, `DELTACHI2`, targeting and imaging
columns together. There is no built-in redshift-quality flag: use the baseline
cut below and, for tracer samples, the per-tracer success criteria (see the
desi-galaxy-samples and desi-qso skills).

### v2 (DR3 productions)

Layout:

```text
zcatalog/v2/zall/zall-pix-{prod}.fits              # start here (when present)
zcatalog/v2/zall/zall-tilecumulative-{prod}.fits
zcatalog/v2/{SURVEY}/zpix-{SURVEY}-{PROGRAM}.fits
zcatalog/v2/{SURVEY}/ztile-{SURVEY}-{PROGRAM}-cumulative.fits
```

Pixel-based (`zpix`, `zall-pix`) v2 catalogs have a `UNIQPIX` column (adaptive
HEALPix, NUNIQ encoding) instead of `HEALPIX`. The coadds are under
`spectra/SURVEY/PROGRAM/PIXGROUP/UNIQPIX/`, the uniqpix counterpart of `healpix/` (see the
desi-data-access data-organization reference).

Each catalog is split into files that line up **row by row** (same `TARGETID`
order); join by row index after checking `TARGETID` agrees:

- `<name>.fits` (HDU `ZCATALOG`): core redshift and targeting columns,
  including `Z_BEST`, `Z_CONF`, `GOOD_SPEC`, `ZCAT_PRIMARY`.
- `<name>-imaging.fits` (`ZCATALOG_IMAGING`): Legacy Surveys photometry.
- `<name>-extra.fits` (`ZCATALOG_EXTRA`): full Redrock output (`Z`, `ZWARN`,
  `DELTACHI2`, `COEFF`), `TSNR2_*`, emission lines (`OII_FLUX`, `OIII_FLUX`),
  QuasarNET/MgII (`Z_QSO`, `IS_QSO_*`), and the `GOOD_Z_*` flags.
- `exp_fibermap/<name>-expfibermap.fits`: per-exposure fibermap.

New columns:

- `Z_BEST` (+ `ZERR_BEST`, `ZWARN_BEST`, `SPECTYPE_BEST`, `DELTACHI2_BEST`, ...):
  the recommended redshift. It is Redrock's `Z` unless `GOOD_Z_QSO` or
  `GOOD_Z_LYA` is true and QuasarNET's `Z_QSO` differs by more than 1000 km/s,
  in which case it is `Z_QSO`.
- `Z_CONF`: 0 = no confidence; 1 = low (`ZWARN_BEST == 0` but not LSS quality);
  3 = high (passes LSS-like quality cuts). The value 2 is not defined. Non-zero
  values also require `GOOD_SPEC`.
- `GOOD_SPEC`: a science target with good hardware status.
- `GOOD_Z_BGS`, `GOOD_Z_LRG`, `GOOD_Z_ELG`, `GOOD_Z_QSO`, `GOOD_Z_LYA`: the row
  passes that tracer's redshift-quality cuts **and** `GOOD_SPEC` **and** (for
  BGS/LRG/ELG/QSO) is a target of that primary class: `BGS_ANY`, `LRG` or
  `LGE`, `ELG`, `QSO` in `DESI_TARGET` (`SVn_DESI_TARGET` in SV). All flags
  are False for `SURVEY == 'special'` and `cmx`. `GOOD_Z_BGS` also requires
  `Z < 0.8` and `GOOD_Z_LRG` `Z < 1.5`; `GOOD_Z_QSO`/`GOOD_Z_LYA` apply to
  `Z_QSO`, not `Z` (source: `desispec.scripts.zcatalog`,
  `desispec.validredshifts`).

Recommended v2 selections: `Z_BEST` with `Z_CONF == 3` for a general
high-confidence sample; `GOOD_Z_<TRACER>` (from `-extra`) for tracer work.
The flag already implies the primary class, so add target bits only for a
subsample: `BGS_BRIGHT`/`BGS_FAINT` (`BGS_TARGET`), `ELG_LOP`/`ELG_LOPnotqso`,
or LRG without LGE. These replace hand-applied
`ZWARN`/`DELTACHI2` cuts for v2 catalogs only.

As of December 2026 `nevis` has only tile-cumulative catalogs in `v2/zall/`
(no `zall-pix` yet); use `zall-tilecumulative` or the per-survey files until it
appears. `matterhorn` has both.

`scripts/inspect_zcatalog.py` detects the format from the columns and, with
`--extra`, counts the `GOOD_Z_*` flags.

## DR1 Files

For DR1, redshift catalogs are under:

```text
spectro/redux/iron/zcatalog/v1/
```

Use DR1 `v1`; DR1 `v0` is deprecated for new work because `v1` fixes target
metadata issues present in the original zcatalog summaries.

Common DR1 files:

```text
zall-pix-iron.fits
zall-tilecumulative-iron.fits
zpix-SURVEY-PROGRAM.fits
ztile-SURVEY-PROGRAM-cumulative.fits
```

Use `zall-pix-iron.fits` for most object-centric best-redshift tasks. Use the
tile-cumulative file when the analysis cares about tile-level products. Use a
single `zpix-SURVEY-PROGRAM.fits` catalog when sample uniformity within one
survey/program is more important than finding the deepest available row for each
target.

## EDR Files

For EDR catalog-level redshift work, prefer the EDR redshift VAC over the
original Fuji zcatalog summaries:

```text
vac/edr/zcat/fuji/v1.0/zall-pix-edr-vac.fits
vac/edr/zcat/fuji/v1.0/zall-tilecumulative-edr-vac.fits
vac/edr/zcat/fuji/v1.0/zall-pix-targeting-patch-edr.fits
```

The EDR VAC drops `TARGETID < 0` rows, adds time/provenance columns, and
supersedes the original EDR `spectro/redux/fuji/zcatalog/zall-*.fits` files for
most catalog use. Keep using EDR/Fuji rather than DR1/Iron only when reproducing
EDR analyses, using EDR-specific VACs, or studying Survey Validation behavior.

## Choosing A Zcatalog

| Catalog family | Use when |
|---|---|
| `zpix-SURVEY-PROGRAM.fits` | You want HEALPix coadd redshifts within one survey/program. |
| `ztile-SURVEY-PROGRAM-cumulative.fits` | You want cumulative tile redshifts without cross-tile coadds. |
| `zall-pix-SPECPROD.fits` | You want all `zpix` rows plus primary-row selection across surveys/programs. |
| `zall-tilecumulative-SPECPROD.fits` | You want all tile-cumulative rows plus primary-row selection. |

DR1 `zall-pix-iron.fits` is about 21 GB and has tens of millions of rows. Use
`fitsio.read(filename, "ZCATALOG", columns=[...])` or row slices instead of
reading the entire table unless memory and time are explicitly available.

## Baseline Useful-Spectra Cut

For a baseline unique-target sample:

```text
ZCAT_PRIMARY == True
OBJTYPE == 'TGT'
ZWARN == 0
```

For Main Survey summaries, also exclude:

```text
PROGRAM == 'other'
```

### Main-only or SV-only samples

`zall-pix` and `zall-tilecumulative` (iron, loa and later) also have
`MAIN_PRIMARY`/`MAIN_NSPEC` and `SV_PRIMARY`/`SV_NSPEC`, which pick the best
row among Main (or SV) observations only. EDR (`fuji`) has only the SV ones.
For a Main-only sample use `MAIN_PRIMARY == True`, not
`SURVEY == 'main' & ZCAT_PRIMARY == True`: the latter drops every Main target
whose best spectrum overall came from a deeper SV observation (about 1.5% of
Main targets in iron, measured on a 1-in-10 row sample).

Always report row counts before and after cuts.

In Data Lab's `desi_dr1.zpix` table, analogous public-query columns include
lowercase names such as `targetid`, `survey`, `program`, `z`, `zwarn`,
`spectype`, `zcat_primary`, `main_primary`, and `random_id`. Use `random_id`
only as a documented random downsample for exploratory queries; do not treat it
as a physical selection.

Astro Data Lab maps NERSC schema `iron` to public schema `desi_dr1` and NERSC
schema `fuji` to public schema `desi_edr`. The public database documentation is
at `https://data.desi.lbl.gov/doc/access/database/`.

## Higher-Purity Cuts

For science cases requiring higher spectroscopic purity, inspect `DELTACHI2` in
addition to `ZWARN`. A common example threshold is:

```text
DELTACHI2 > 25
```

This threshold is illustrative, not universal. The correct threshold is
target-class- and science-case-dependent. Consult the relevant DESI paper for the
exact cut used.

## Important Columns

- `TARGETID`: unique DESI target identifier; preserve for joins.
- `Z`: redshift estimate.
- `ZERR`: redshift error from redrock in DR1 iron zcatalog files.
- `ZWARN`: redshift warning bit mask; `0` is the common no-warning cut.
- `DELTACHI2`: difference in chi-squared between the best and second-best
  redshift template fit. Values below roughly 15-25 can indicate ambiguous fits
  even when `ZWARN == 0`; report this alongside `ZWARN`.
- `TSNR2_*`: template signal-to-noise-squared metrics for target-class-like
  templates. These can help compare depth but are not a substitute for documented
  redshift-success cuts.
- `SPECTYPE`: spectroscopic classification such as `GALAXY`, `QSO`, or `STAR`.
- `ZCAT_PRIMARY`: recommended primary redshift row for a target.
- `COADD_FIBERSTATUS`: fiber-level quality bit mask for coadded products.
  Non-zero values indicate fiber, hardware, or calibration issues that may need
  to be excluded for clean science samples.
- `SURVEY`, `PROGRAM`: survey phase and observing program.
- `HEALPIX`: object grouping for HEALPix coadd products.
- `TILEID`, `LASTNIGHT`, `NIGHT`: tile-level provenance when present.

## ZWARN Bitmask

`ZWARN` appears in redrock, emline, zmtl, mtl, zpix, ztile, zall, and LSS data
model products. `ZWARN == 0` means no warning bits are set; any non-zero value
means at least one warning or QA bit is set. Bits 0-15 are set by Redrock, while
bits 16-19 are DESI-specific post-processing or QA bits.

Common `ZWARN` bits to recognize:

| Bit name | Bit number | Meaning |
|---|---:|---|
| `SKY` | 0 | Sky fiber |
| `LITTLE_COVERAGE` | 1 | Too little wavelength coverage |
| `SMALL_DELTA_CHI2` | 2 | Best fit is too close to the second-best fit |
| `MANY_OUTLIERS` | 4 | Too many high-sigma outliers from the best model |
| `Z_FITLIMIT` | 5 | Fit minimum at the redshift range edge |
| `NODATA` | 9 | No usable spectral data, for example all `ivar == 0` |
| `LOW_DEL_CHI2` | 16 | DESI post-processing `DELTACHI2 < 25` warning for SV3 targets |
| `LOW_DEL_CHI2_BGS` | 17 | DESI post-processing `DELTACHI2 < 40` warning for SV3 BGS bright-time targets |
| `BAD_SPECQA` | 18 | Spectrum-level QA rejection |
| `BAD_PETALQA` | 19 | Petal-level QA rejection |

Do not treat a non-zero `ZWARN` value as a category number. Decode it as a
bitmask: multiple bits can be set at once. Use exact bit exceptions only when a
released DESI product documents them, such as Ly-alpha workflows that explicitly
accept selected warning states.

## Survey Validation Rows In DR1

`zall-pix-iron.fits` contains rows from `SURVEY` values such as `sv1`, `sv2`,
`sv3`, and `special` in addition to `main`. SV observations used different
target selection, exposure strategies, and completeness from the Main Survey.
Filter to `SURVEY == 'main'` unless the science case explicitly includes SV data.

Target-bit columns are survey-specific. Main Survey target bits live in columns
such as `DESI_TARGET`, `BGS_TARGET`, and `MWS_TARGET`; SV rows use columns such
as `SV1_DESI_TARGET`, `SV2_DESI_TARGET`, or `SV3_DESI_TARGET`. Do not parse Main
Survey target bits for SV rows.

## Expected Redshift Ranges By Target Class

Use these ranges as sanity checks, not science cuts.

| Target class | Typical z range |
|---|---|
| BGS | 0.01-0.6 |
| LRG | 0.4-1.1 |
| ELG | 0.6-1.6 |
| QSO tracer | 0.8-2.1 (DR1 clustering) |
| QSO Lyman-alpha forest | 2.1-4+ |
| MWS stars | approximately 0, radial velocity use case |

## Interpretation Rules

- `SPECTYPE` is a spectroscopic outcome, not the original DESI target class.
- Target class should be derived from DESI target bit columns or target catalogs.
- `ZCAT_PRIMARY` selects one canonical redshift row per target within the
  catalog family being used. In `zall-pix`, it chooses among HEALPix-coadd rows
  from different surveys/programs. In `zall-tilecumulative`, it chooses among
  tile-cumulative rows. It can choose an SV row over a Main Survey row if the SV
  row is higher quality. Do not apply `ZCAT_PRIMARY` when the task specifically
  requires tile-level, per-night, or uniform survey/program redshifts.
- A `ZWARN == 0` cut is a useful start, but science-specific samples may need
  additional `DELTACHI2`, fiber-status, target-class, redshift range,
  signal-to-noise, or quality cuts.
- LSS/cosmology analyses should use DESI LSS catalogs and their documented
  randoms/weights instead of hand-filtering zcatalogs.

## Release-Specific Known Issues

For DR1/Iron, use `zcatalog/v1` summary catalogs for target and fiber-status
metadata. The DR1 known-issues page states that individual coadd/redrock
`FIBERMAP` tables and deprecated `zcatalog/v0` retain several metadata issues
that are fixed in `v1`, including rare all-masked spectra with
`COADD_FIBERSTATUS == 0`, some incorrect fiber-position summary columns, and
some missing secondary target bits. If a workflow starts from individual
coadd/redrock files, join back to the matching `zcatalog/v1` `zpix-{survey}-{program}` file by `TARGETID` for these summary
metadata fields.

For both EDR/Fuji and DR1/Iron, Redrock galaxy templates extend to `z = 1.7`,
but the DESI known-issues pages caution that `1.6 < z < 1.63` is dominated by
single-line [O II] fits amid sky background and `1.63 < z < 1.7` has no major
galaxy emission lines. DESI LSS catalogs use galaxy redshifts below `z = 1.6`.

For EDR/Fuji, the EDR known-issues page documents negative `TARGETID` values for
non-functional positioners in original products, unreliable `MEAN_FIBER_RA`,
`MEAN_FIBER_DEC`, `STD_FIBER_RA`, and `STD_FIBER_DEC` columns, overwritten
`SUBPRIORITY` values during Survey Validation, and rare all-masked spectra with
`COADD_FIBERSTATUS == 0`. Prefer the EDR redshift VAC and use `TARGET_RA` and
`TARGET_DEC` for target position unless the task explicitly studies fiber
placement.

## Redrock Companion Products

The `redrock-*` FITS files contain the best redrock fit, including `SPECTYPE`,
`SUBTYPE`, `Z`, `ZWARN`, `DELTACHI2`, and template coefficients such as `COEFF`.
Redrock classifies both LRGs and ELGs as `SPECTYPE == 'GALAXY'`; target bits are
needed to distinguish the intended target class.

Detailed alternative fits and redshift scans are in `rrdetails-*` HDF5 files.
Use them when inspecting the second, third, or Nth best redrock solution, or when
diagnosing a low `DELTACHI2` ambiguity. For interactive inspection, the redrock
`rrplot` viewer can show chi-squared versus redshift scans and the N best fits
when given matching spectra/coadd and redrock-detail files.

---
_Last verified against DR1 (iron) and EDR (fuji): 2026-06-24. Catalog-format table verified 2026-12-03 by listing zcatalog/ in every desi-owned production and reading the nevis and matterhorn v2 headers._
