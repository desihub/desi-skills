---
name: desi-data-access
description: Use when an agent needs to locate, download, mirror, subset, or choose access paths for DESI data, including both public and internal collaboration releases. These include DR1/EDR release roots, NERSC paths, production names and paths, Globus, AWS, SPARCL, inspector, Astro Data Lab, zcatalogs, spectra, LSS catalogs, target catalogs, or value-added catalogs.
license: MIT
compatibility: Public releases work anywhere with internet access; internal collaboration productions need NERSC access and desi group membership.
---

# Desi Data Access

## Core Workflow

1. Identify whether the user is requesting public or internal collaboration data.
   - Public data are available as Data Release 1 (DR1) with associated Globus, AWS, and NERSC paths,
     and SPARCL access from NOIRLab.
   - Internal collaboration data is available through NERSC paths to DESI collaboration directories,
     accessible by members of the `desi` group at NERSC.
2. Identify whether the user is at a data center that already has the data (e.g. NERSC) or whether
   data need to be downloaded.
3. Identify the release. **If the user has not named a release or production,
   do not assume one.** Show them the newest options and ask which to use:
   - **Newest public release: DR1 (`iron`).** Usable by anyone, including in
     publications.
   - **Newest internal release: DR2 (`loa`).** DESI collaboration members only
     (NERSC, `desi` group); follow the collaboration's publication policy.
     Paths, LSS catalogs and VACs: `references/internal-releases.md`.
   - Mention briefly that `nevis`, the in-progress DR3 production, exists:
     partial catalogs, and (with `matterhorn`, the DR3 practice run) the only zcatalog v2 so far (the
     new `Z_CONF`/`GOOD_Z_*` redshift-quality flags; see the catalog-format
     table in the desi-redshift-catalogs skill). Use one only if the user asks
     for it by name.
   If the user does not answer, or the task is a quick look, use DR1 and say
   so. These names change: confirm them with `desi_prods.sh` (desi-nersc
   skill) and <https://data.desi.lbl.gov/doc/releases/>.
4. Identify the desired product class before constructing paths: redshift
   catalog, HEALPix coadd, tile coadd, target catalog, LSS catalog, mock, raw
   exposure, or value-added catalog.
5. Use local file access if available. If data need to be downloaded, choose the access method by scale:
   - A single file or exploratory browse: public HTTPS tree.
   - A small sky-position subset for testing: `desi_get_dr_subset` from `desihub/desida`.
   - Full spectra by target lookup: SPARCL for public HEALPix coadds, or local
     HEALPix coadds when file-level arrays and masks are needed.
   - Catalog queries and joins: Astro Data Lab, CosmoHub for LSS products, or a
     local FITS table.
   - Bulk transfer: Globus `DESI Public Data`.
   - NERSC users: read from `/dvs_ro/cfs/cdirs/desi/public/` (the read-only mount of `/global/cfs/cdirs/desi/public/`; faster for reads).
   - Cloud workflows: AWS `desidata` bucket.
6. Estimate size before downloading; see `references/public-data-releases.md` for
   typical DR1 file sizes. Many "small" DESI subsets are tens of GB.
7. Preserve provenance in outputs: release, data URL or filesystem path,
   spectroscopic production, catalog version, access date, and any cuts.
8. Include DESI citation and acknowledgment requirements when the user is
   preparing derived work.

## Path Construction

Use `scripts/make_desi_urls.py` to build public URLs, or NERSC paths with
`--nersc`. It knows the per-release layout (for example, EDR catalogs come from
the redshift VAC and EDR LSS lives under `vac/edr/lss/`). `--release` is
required, so ask the user which release they want first.

Paths are relative to this skill's directory.

```bash
python3 scripts/make_desi_urls.py zcatalog --release dr1
python3 scripts/make_desi_urls.py healpix --release dr1 --survey main --program dark --healpix 31542
python3 scripts/make_desi_urls.py lss --release edr --nersc
python3 scripts/make_desi_urls.py --help        # products available per release
```

For detailed path rules, read `references/data-organization.md`. For release,
license, and access method details, read `references/public-data-releases.md`.
For internal data (DR2/`loa`, DR3/`nevis`, `matterhorn`), read
`references/internal-releases.md`.

## DESI Data Inspector

Use the DESI Data Inspector described in `references/inspector.md` for
small scale inspection of spectra and catalogs. It supports URL-based
queries based on TARGETID, TILEID+FIBER(s), and sky position.
The results are viewable in a web browser or can be downloaded in the
DESI spectra FITS format. Target catalogs also support csv and json.
Inspector is best suited for a small number of spectra (10s to ~100), but
it is not intended for bulk downloads.

## Other information

DESI Early Data Release (EDR) is superseded by DR1, which contains a superset
of the EDR data. EDR should only be used if explicitly requested.

## Guardrails

- Do not download bulk DESI data unless the user explicitly confirms the scope.
- Do not assume a local DESI software stack is installed. DESI files use standard
  formats and can usually be read with standard FITS/HDF5 tools.
- If DESI software is available, use it as a convenience layer, not as the only
  valid route.
- When using DESI software, set release roots once through environment variables
  such as `DESI_ROOT`, `DESI_SPECTRO_REDUX`, and `SPECPROD` rather than
  hard-coding production paths throughout an analysis.
- Treat symlinks in public release trees carefully when mirroring with Globus or
  cloud storage.
- Distinguish public release paths from collaboration-internal processing paths.

## See Also

- `desi-redshift-catalogs` for zcatalog selection and redshift quality cuts.
- `desi-spectra-analysis` for coadd and spectra interpretation.
- `desi-large-scale-structure` for clustering catalogs, randoms, mocks, and
  weights.
- `desi-targeting-photometry` for target bits and imaging-derived quantities.
- `desi-vacs` for value-added catalogs.
- `desi-qso` for quasar targets and QSO catalogs.
- `desi-lya` for Lyman-alpha forest products.
- `desi-galaxy-samples` for BGS, LRG, and ELG sample guidance.
