# Public Data Releases

Use this reference when choosing a release, access method, download scope, or
citation path.

## Release Defaults

- Newest public release: DR1. How to choose a release when the user has not
  named one is defined once, in this skill's `SKILL.md` (step 3).
- DR1 public root: `https://data.desi.lbl.gov/public/dr1/`.
- EDR public root: `https://data.desi.lbl.gov/public/edr/`.
- DR1 spectroscopic production: `iron`.
- EDR spectroscopic production: `fuji`.
- NERSC public root: `/dvs_ro/cfs/cdirs/desi/public/` for reads (`/global/cfs/cdirs/desi/public/` is the same tree).
- DESI release index: `https://data.desi.lbl.gov/doc/releases/`.

The DESI documentation lists DR1 as released on 2025-03-19 and EDR as released
on 2023-06-13.

## DR1 Summary

DR1 includes spectra for more than 18 million unique targets from Main Survey
observations taken between May 2021 and June 2022, plus reprocessed Survey
Validation data. Public DR1 data are CC BY 4.0 and require citation and
acknowledgment text in derived work.

Official DR1 summary values include 18,659,804 useful Main Survey spectra,
141,473 useful special spectra, and 1,613,846 useful commissioning and Survey
Validation spectra. The DR1 documentation defines a useful spectrum as
`ZCAT_PRIMARY == True`, `OBJTYPE == 'TGT'`, and `ZWARN == 0`; Main Survey
counts also exclude `PROGRAM == 'other'`.

Important public entry points:

- DR1 overview: `https://data.desi.lbl.gov/doc/releases/dr1/`
- DR1 data root: `https://data.desi.lbl.gov/public/dr1/`
- DR1 European mirror: `https://webdav-hdfs.pic.es/data/public/DESI/DR1`
- DR1 paper: `https://ui.adsabs.harvard.edu/abs/2026AJ....171..285D/abstract`
- DR1 known issues: `https://data.desi.lbl.gov/doc/releases/dr1/known-issues/`
- Data access docs: `https://data.desi.lbl.gov/doc/access/`
- Data organization docs: `https://data.desi.lbl.gov/doc/organization/`
- Data model: `https://desidatamodel.readthedocs.io/en/latest/`

## EDR Summary

EDR includes spectra for about 1.8 million unique targets from Survey Validation
observations taken between December 2020 and June 2021, plus selected
commissioning and special tiles from the same period. It includes SV1 target
selection validation observations, which used looser target cuts and deeper
spectra, and SV3 One-Percent Survey fields. Use EDR only when the task needs
Survey Validation data, an EDR-specific VAC, or reproducibility against an EDR
paper.

Important public entry points:

- EDR overview: `https://data.desi.lbl.gov/doc/releases/edr/`
- EDR data root: `https://data.desi.lbl.gov/public/edr/`
- EDR paper: `https://ui.adsabs.harvard.edu/abs/2024AJ....168...58D/abstract`
- EDR known issues: `https://data.desi.lbl.gov/doc/releases/edr/known-issues/`

## Access Methods

- HTTPS: browse and download individual files.
- `desi_get_dr_subset`: focused exploratory subset by sky position. The default
  EDR subset uses Rosette 1 near RA 179.6 deg, Dec 0.0 deg; the default DR1
  subset uses HEALPix 23040 near RA 56.0 deg, Dec -9.0 deg. Default options can
  still download about 40 GB and may include both HEALPix and tile products, so
  treat "tiny" tutorial subsets as large transfers.
- Astro Data Lab: database access for public DESI catalogs. TAP-aware clients can
  use `https://datalab.noirlab.edu/tap`; Python workflows can use the Data Lab
  query client against schemas such as `desi_dr1` and `desi_edr`.
- SPARCL: API retrieval of DESI spectra, currently useful for public HEALPix
  coadds that have been coadded across cameras. Retrieval by DESI `TARGETID`
  uses SPARCL's `specid` field for DESI records; returned order is not a join
  guarantee, so match records back by ID and use `specprimary` when selecting
  the primary spectrum.
- CosmoHub: interactive access to clustering-optimized LSS catalog tables.
- Globus: bulk transfer from the `DESI Public Data` collection.
- AWS: public `desidata` bucket with release directories such as `/dr1` and
  `/edr`. The AWS tree is not byte-for-byte identical to HTTPS/NERSC: all
  release `target` directories are merged into top-level `/target`, all
  `spectro/data` directories are merged into `/raw_spectro_data`, and symlinks
  are materialized as real files or directories.
- NERSC: direct filesystem access for users with accounts; read through
  `/dvs_ro/cfs/cdirs/desi/public/`.

The public database services expose catalog-level products, not the spectra
themselves and not most VACs. For DR1 spectra, use HTTPS, Globus, AWS, NERSC, or
SPARCL rather than expecting spectra from SQL queries. See
`https://data.desi.lbl.gov/doc/access/database/`.

## Typical File Sizes (DR1)

These values are for scope decisions. Use official data-model sizes where listed;
otherwise mark values as estimates and verify before transfer.

| Product | Size |
|---|---|
| `zall-pix-iron.fits` | 20.8 GB (official data model) |
| `zall-tilecumulative-iron.fits` | 23.6 GB (official data model) |
| Single HEALPix coadd directory | 10-500 MB estimate |
| LSS v1.5 LRG clustering catalog, data plus randoms | ~2 GB estimate |
| LSS v1.5 ELG LOP clustering catalog, data plus randoms | ~3 GB estimate |
| Full `desi_get_dr_subset` result for a small sky patch | >=40 GB estimate |
| Full DR1 bulk transfer | ~230 TB (DESI data team, 2026-12) |
| DR1 `spectro/redux/iron/` alone | ~200 TB (DESI data team, 2026-12) |

Always verify size via HTTPS HEAD requests, the DESI data-model page, or the
Globus catalog before initiating transfers larger than a few GB.

## Software

No DESI-specific software is required to read public DESI files; standard FITS,
HDF5, CSV, JSON, and YAML tools are valid. DESI packages are useful convenience
layers:

- `desitarget`: target bits and target selection utilities.
- `desispec`: spectra format utilities.
- `redrock`: redshift fitting/classification reference implementation.
- `desiutil`, `desimodel`: supporting utilities and model data.

Release-generation versions are documented separately:

- DR1 `iron`: DESI software release `23.1`; see
  `https://data.desi.lbl.gov/doc/releases/dr1/software-version/`.
- EDR `fuji`: DESI software release `22.2`; see
  `https://data.desi.lbl.gov/doc/releases/edr/software-version/`.

For DR1-era local analysis, the DESI docs recommend a modern stable environment
for analysis while noting that release-generation versions are documented
separately.

For reproducing the DR1 tutorial notebooks rather than doing generic file reads,
the local tutorials document a NERSC `DESI 25.3 DR1` kernel and local packages
such as `desiutil`, `desitarget`, `desispec`, `desimodel`, and `redrock`, with
support data installed through utilities such as `install_desimodel_data` and
`install_redrock_templates`. Treat those as tutorial-environment guidance, not a
requirement for all users of public files.

## Citation And Acknowledgments

For publications or derived products, cite the corresponding data release paper
and include DESI acknowledgment text from:

`https://data.desi.lbl.gov/doc/acknowledgments/`

The DESI public data documentation states that public data are licensed under
CC BY 4.0. When redistributing modified DESI data, indicate that changes were
made, preserve release provenance, and cite DR1 or EDR according to the data
actually used.

---
_Last verified against DR1 (iron) and EDR (fuji): 2026-06-24_
