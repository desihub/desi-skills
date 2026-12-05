# Data Organization

Use this reference when constructing DESI public release paths.

Official source: `https://data.desi.lbl.gov/doc/organization/`

## Root Variables

- `DESI_ROOT`: top of a data release tree.
- Public DR1 `DESI_ROOT`: `https://data.desi.lbl.gov/public/dr1`.
- Public EDR `DESI_ROOT`: `https://data.desi.lbl.gov/public/edr`.
- NERSC public root for all releases: `/global/cfs/cdirs/desi/public`; read it through `/dvs_ro/cfs/cdirs/desi/public`.
- `MOUNTAIN`, `SPECPROD`, or local variable `specprod`: spectroscopic production
  name, `iron` for DR1 and `fuji` for EDR.
- `DESI_SPECTRO_REDUX`: usually `$DESI_ROOT/spectro/redux`; some DESI helper
  functions use this plus `SPECPROD` to locate files.

When DESI software is available, prefer setting these once and using
`desispec.io.findfile` or a local path helper instead of scattering absolute
paths through notebooks or scripts. Note that `findfile` uses the keyword
`faprogram` for the observing program:

```python
desispec.io.findfile("coadd", healpix=31542, survey="main", faprogram="dark")
```

## Survey And Program

`SURVEY` records the observing phase, such as `main`, `sv1`, `sv2`, `sv3`,
`special`, or `cmx`. `PROGRAM` records the fiber-assignment observing program:

- `dark`: dark-time extragalactic targets, mainly LRG, ELG, and QSO.
- `bright`: bright-time targets, mainly BGS and MWS.
- `backup`: bright stars for poor conditions.
- `other`: specialized or early commissioning/SV cases.

DESI reductions intentionally keep products split by `SURVEY` and `PROGRAM`.
Even if the same `TARGETID` was observed in multiple programs or surveys, the
HEALPix coadds and `zpix` catalogs do not combine across those boundaries.

## Primary Directories

```text
spectro/
  data/                  raw data
  redux/MOUNTAIN/        reduced spectra, redshifts, tiles, zcatalogs
survey/catalogs/RELEASE/ LSS, QSO, mocks, and related survey catalogs
target/                  target catalogs and fiber assignment products
vac/RELEASE/             value-added catalogs
```

## Redshift Catalogs

DR1 preferred zcatalog version is `v1`; DR1 `v0` is deprecated. The DESI
organization docs note that multiple zcatalog versions can exist and that the
highest released version is generally the one to use unless reproducing a
specific older result.

```text
spectro/redux/iron/zcatalog/v1/zall-pix-iron.fits
spectro/redux/iron/zcatalog/v1/zall-tilecumulative-iron.fits
```

Use `zall-pix-iron.fits` for most object-centric best-redshift tasks. Use tile
cumulative catalogs when the task is tile-based.

For narrower workflows, the release tree also contains:

```text
spectro/redux/iron/zcatalog/v1/zpix-SURVEY-PROGRAM.fits
spectro/redux/iron/zcatalog/v1/ztile-SURVEY-PROGRAM-cumulative.fits
```

Use `zpix-SURVEY-PROGRAM` when uniformity within one survey/program is more
important than choosing the single highest-S/N row across all DR1 observations.

For EDR, prefer the EDR redshift VAC rather than the original Fuji zcatalogs
when a catalog-level redshift product is needed:

```text
vac/edr/zcat/fuji/v1.0/zall-pix-edr-vac.fits
vac/edr/zcat/fuji/v1.0/zall-tilecumulative-edr-vac.fits
```

See `https://data.desi.lbl.gov/doc/releases/edr/vac/zcat/`.

## HEALPix Spectra

Full-depth coadds are grouped by survey, program, HEALPix group, and HEALPix:

```text
spectro/redux/MOUNTAIN/healpix/SURVEY/PROGRAM/HPIXGROUP/HEALPIX/
```

`HEALPIX` is a NESTED pixel at `NSIDE=64` (header `HPXNSIDE`, `HPXNEST`), and
`HPIXGROUP = floor(HEALPIX / 100)`. From `nevis`/`matterhorn` on, coadds use
NUNIQ `UNIQPIX` instead (see the desi-spectra-analysis reference).

Example:

```text
spectro/redux/iron/healpix/main/dark/315/31542/
```

HEALPix coadds can combine observations across tiles for a target, but not across
different surveys or programs.

Common files in a HEALPix directory include:

- `spectra-SURVEY-PROGRAM-HEALPIX.fits.gz`: uncoadded spectra, with one row per
  target-observation contribution.
- `coadd-SURVEY-PROGRAM-HEALPIX.fits`: coadded spectra, usually one row per
  target within that survey/program/HEALPix.
- `redrock-SURVEY-PROGRAM-HEALPIX.fits`: redrock redshifts and classifications.
- `rrdetails-SURVEY-PROGRAM-HEALPIX.h5`: detailed redrock alternatives and
  redshift-scan information.
- `emline-SURVEY-PROGRAM-HEALPIX.fits`: Gaussian emission-line measurements.
- `qso_mgii-*` and `qso_qn-*`: QSO-identification helper outputs.
- `hpixexp*.csv`: exposure provenance for the HEALPix product.
- `*.sha256sum`: checksum files for transfer verification.

## Uniqpix Spectra (matterhorn, nevis and later)

Starting with `matterhorn`, and continuing with `nevis` and future productions,
the fixed-nside HEALPix grouping of cross-tile coadds has been replaced by
**uniqpix**: adaptive-resolution HEALPix, where dense sky regions are split into
smaller pixels so each pixel holds a bounded number of targets. Accordingly the
`healpix/` directory of earlier productions becomes `spectra/`, and `HEALPIX`
becomes `UNIQPIX`. Source: desispec PR 2755
(<https://github.com/desihub/desispec/pull/2755>).

```text
spectro/redux/MOUNTAIN/spectra/SURVEY/PROGRAM/PIXGROUP/UNIQPIX/
```

- `PIXGROUP = floor(UNIQPIX / 100)`, as for HEALPix groups. Example:
  `spectro/redux/matterhorn/spectra/main/dark/1/127/coadd-main-dark-127.fits`.
- File names are the same as in a HEALPix directory, with `UNIQPIX` in place of
  `HEALPIX` (`coadd-`, `spectra-`, `redrock-`, `emline-`, `qso_*`,
  `rrdetails-`, `rrmodel-`), and `pixexp-*.csv` for exposure provenance.
- `UNIQPIX` uses the standard HEALPix NUNIQ encoding (nested ordering):
  `nside = 2**floor(log2(UNIQPIX / 4) / 2)` and `pixel = UNIQPIX - 4*nside**2`.
  For example, 127 is nside 4, pixel 63, and 16384 is nside 64, pixel 0.
- Each `spectra/SURVEY/PROGRAM/` directory has
  `uniqpix-SURVEY-PROGRAM.fits` (`UNIQPIX`, `NTARGETS`, `NSPECTRA`) and
  `hpix2upix-SURVEY-PROGRAM.fits` (and `.json`). The latter maps every nested
  HEALPix at `NSIDE` (header keyword; 256 so far) to the uniqpix containing it:

```python
import fitsio, healpy as hp
hpix2upix, hdr = fitsio.read("hpix2upix-main-dark.fits", header=True)  # image array
hpix = hp.ang2pix(hdr["NSIDE"], ra, dec, lonlat=True, nest=True)
uniqpix = hpix2upix[hpix]   # -1 means no DESI coverage in this survey/program
```

- The v2 `zpix`/`zall-pix` catalogs carry a `UNIQPIX` column instead of
  `HEALPIX`; use it with `SURVEY` and `PROGRAM` to find a target's coadd.
- In code, `desispec.io.findfile` defaults to uniqpix for these productions
  (`groupname='healpix'` still works for older ones).

## Tile Spectra

DR1 tile products live under:

```text
spectro/redux/iron/tiles/cumulative/TILEID/LASTNIGHT/
spectro/redux/iron/tiles/pernight/TILEID/NIGHT/
```

Use cumulative tile products for all observations of the same tile. Use per-night
products when night-level behavior matters.

EDR/Fuji includes additional tile groupings from Survey Validation workflows:

```text
spectro/redux/fuji/tiles/1x_depth/
spectro/redux/fuji/tiles/4x_depth/
spectro/redux/fuji/tiles/lowspeed/
spectro/redux/fuji/tiles/perexp/
```

These are EDR-specific choices: `1x_depth` and `4x_depth` approximate main-depth
and four-times-main-depth products, `lowspeed` reflects poor observing
conditions, and `perexp` is exposure-level.

Tile product directories contain analogous `spectra`, `coadd`, `redrock`,
`rrdetails`, `rrmodel`, and QSO-helper files, but they are organized by tile,
night, and spectrograph/petal instead of sky HEALPix. Choose tile products for
time evolution, QA, fiber assignment, and per-tile observing questions.

## Hardware And File Naming

DESI has 10 petals/spectrographs with 500 fibers each. For most public data
products:

```text
PETAL = SPECTROGRAPH = FIBER // 500
```

Spectral arms are normally named `b`, `r`, and `z`. Hardware cameras combine arm
and spectrograph labels, such as `b0`, `r1`, or `z9`; many analysis products use
only the arm prefix in HDU names such as `B_FLUX` or `R_WAVELENGTH`.

## LSS Catalogs

DR1 LSS catalogs:

```text
survey/catalogs/dr1/LSS/iron/LSScats/v1.2/
survey/catalogs/dr1/LSS/iron/LSScats/v1.5/
```

For most scientific clustering work, use files with `clustering` in the name and
consult DESI publications for which version applies to the analysis.

The DR1 release also includes a Guadalupe supplementary LSS VAC for the first
20% of Year 1 data:

```text
vac/dr1/lss/guadalupe/v1.0/
```

Treat this as a supplement for Guadalupe-specific reproducibility, not as the
default DR1 LSS catalog. See
`https://data.desi.lbl.gov/doc/releases/dr1/vac/lss/`.

EDR LSS VACs live under:

```text
vac/edr/lss/v2.0/
```

See `https://data.desi.lbl.gov/doc/releases/edr/vac/lss/`.

## Mocks

DR1 mock catalogs are under:

```text
survey/catalogs/dr1/mocks/
```

Public DR1 includes EZmocks for covariance estimation and AbacusSummit mocks for
validation workflows.

---
_Last verified against DR1 (iron) and EDR (fuji): 2026-06-24_
