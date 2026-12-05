---
name: desi-redshift-catalogs
description: Use when an agent needs to inspect, filter, join, summarize, or explain DESI redshift catalogs and zcatalog files, including ZCAT_PRIMARY, MAIN_PRIMARY, Z, ZWARN, DELTACHI2, SPECTYPE, TARGETID, survey/program distinctions, HEALPix versus tile redshifts, zall vs. zpix vs. ztile files, best-redshift selections, and the v2 zcatalog format (Z_BEST, Z_CONF, GOOD_SPEC, GOOD_Z_* flags, -extra files, UNIQPIX).
license: MIT
compatibility: Public catalogs work anywhere; internal productions (e.g. zcatalog v2) need NERSC access and desi group membership.
---

# Desi Redshift Catalogs

## Core Workflow

1. Confirm release and production. Use the desi-data-access skill if not
   explicitly specified by the user.
2. Choose the correct catalog:
   - Recommended all-target best-redshift workflow: `zall-pix-{production}.fits`.
     For v1 productions (e.g. `iron` (DR1), `loa` (DR2)) it is under
     `spectro/redux/{production}/zcatalog/v1/`; EDR `fuji` has no `v1/`
     directory. v2 productions (currently only `nevis`, the in-progress DR3, and `matterhorn`, its practice run) use
     `zcatalog/v2/zall/` and split files; see "Catalog format versions" in
     `references/redshift-catalogs.md`.
   - Uniform single survey/program workflow: `zpix-SURVEY-PROGRAM.fits`.
   - Tile-cumulative redshift workflow: `zall-tilecumulative-{production}.fits`.
   - Specific tile workflow: `ztile-SURVEY-PROGRAM-cumulative.fits`.
   - Cosmology clustering workflow: use LSS catalogs instead of raw zcatalogs.
3. Inspect columns before applying cuts. DESI catalog formats can change by
   release and version. For large files, read only the rows and columns needed.
4. For a baseline unique-target sample, start from rows with
   `ZCAT_PRIMARY == True`, `OBJTYPE == 'TGT'`, and `ZWARN == 0`. For a Main
   Survey-only sample use `MAIN_PRIMARY == True` instead (`SV_PRIMARY` for SV):
   `SURVEY == 'main' & ZCAT_PRIMARY` drops Main targets whose best spectrum is
   from SV. Exclude `PROGRAM == 'other'` unless the science case needs it.
   Higher-purity samples should inspect `DELTACHI2` and use thresholds specified
   by the relevant DESI paper or target-class selection.
5. Preserve columns needed for joins and provenance: `TARGETID`, `SURVEY`,
   `PROGRAM`, `HEALPIX` (`UNIQPIX` in nevis/matterhorn), `TILEID` when present, `SPECTYPE`, `Z`, `ZWARN`, and
   `ZCAT_PRIMARY`.
6. Report the exact file path, version, row count before/after cuts, and any
   target-class assumptions.

## Helper Script

Use `scripts/inspect_zcatalog.py` to inspect a FITS zcatalog without writing
custom code:

Paths are relative to this skill's directory.

```bash
python3 scripts/inspect_zcatalog.py /path/to/zall-pix-iron.fits                 # first 1M rows
python3 scripts/inspect_zcatalog.py /path/to/zall-pix-iron.fits --columns-only  # header only
python3 scripts/inspect_zcatalog.py ztile-main-dark-cumulative.fits --extra ztile-main-dark-cumulative-extra.fits  # v2
```

It reads only the columns it needs, from the first `--max-rows` rows (default
1,000,000; `--all` for every row), using `fitsio` if available.

Read `references/redshift-catalogs.md` before making release-specific or
science-facing claims about redshift quality.

## Guardrails

- Do not use `SPECTYPE` alone as a target selection proxy; target bits and
  spectroscopic classification answer different questions.
- Do not silently drop repeated observations. Decide whether the task needs
  unique targets, tile-level redshifts, or per-observation records.
- Do not assume `ZCAT_PRIMARY` is always the right uniform sample definition. It
  is a best-row selector and can choose deeper SV or dark-time rows when those
  are the best measurement for a target.
- Do not use raw zcatalogs for precision clustering measurements when DESI LSS
  catalogs are available.

## See Also

- `desi-data-access` for data release paths and transfer methods.
- `desi-large-scale-structure` for clustering use cases that require randoms and
  weights.
- `desi-qso` for quasar catalogs and QSO redshift handling.
- `desi-lya` for high-redshift QSO forest samples.
- `desi-galaxy-samples` for BGS/LRG/ELG redshift-success cuts and `GOOD_Z_*`
  flags.
