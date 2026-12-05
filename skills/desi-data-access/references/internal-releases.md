# Internal DESI data (DR2/loa, DR3/nevis, matterhorn)

For DESI collaboration members only. Everything here needs NERSC access and
the `desi` Unix group (`id -Gn | grep -w desi`), or collaboration web
credentials. None of it may be shared outside the collaboration, and its use in
papers follows the collaboration's publication policy. Ask before quoting
internal results anywhere public.

`make_desi_urls.py` covers public releases only. For internal data use the
paths below directly, read through `/dvs_ro/cfs/cdirs/desi/...` at NERSC.

## Status at a glance (December 2026)

| Production | Release | Status | zcatalog | Use it for |
|---|---|---|---|---|
| `loa` | DR2 | Internal release | `v1` | The default internal data: DR2 science |
| `kibo` | DR2 interim | Internal, superseded by loa: use loa | `v1`, `v1.1` | Only to reproduce older analyses |
| `nevis` | DR3 | **In progress**: still being processed and changing | `v2` (+ dated snapshots) | DR3 development, or when the user asks for it |
| `matterhorn` | DR3 practice run | Unreleased practice run of the DR3 pipeline | `v2` | Testing DR3 science and building analyses while nevis is in progress; **not for publication** |
| `jura` | none | Old, unreleased | `v1` | Nothing new |

Check the current state with `desi_prods.sh` (desi-nersc skill): it reads the
`public/<drN>` symlinks and their permissions. The in-progress production is
named in that script and must be updated when it changes.

## DR2 (`loa`)

`public/dr2/` mirrors the layout of `public/dr1/`, but it is readable only by
the `desi` group until DR2 is made public. `$DESI_ROOT/spectro/redux/loa` is a
symlink to it.

```text
/dvs_ro/cfs/cdirs/desi/public/dr2/spectro/redux/loa/      healpix/, tiles/, zcatalog/v1/, exposures-loa.fits, tiles-loa.fits
/dvs_ro/cfs/cdirs/desi/public/dr2/target/catalogs/        targeting inputs
/dvs_ro/cfs/cdirs/desi/public/dr2/vac/dr2/                empty for now: DR2 VACs are in $DESI_ROOT/vac/dr2
```

The redshift catalogs have the same names and v1 format as DR1
(`zcatalog/v1/zall-pix-loa.fits`, `zpix-*`, `ztile-*`). The per-tracer redshift
success cuts (desi-galaxy-samples, desi-qso) are the same for every release.
For how DESI selected and used each sample in the DR2 collaboration analyses,
see the DR2 key papers.

Over HTTPS, internal paths are served under `https://data.desi.lbl.gov/desi/`
(for example `https://data.desi.lbl.gov/desi/spectro/redux/loa/`), which asks for
the collaboration username and password.

### DR2 LSS catalogs

```text
/dvs_ro/cfs/cdirs/desi/survey/catalogs/DA2/LSS/loa-v1/LSScats/<version>/
```

`DA2` ("data assembly 2", also linked as `Y3`) is DR2. `loa-v1` means
production `loa`, zcatalog `v1`. **Before using these catalogs, DESI members
must read the Y3 key-project and protected-scope documents** linked from
`survey/catalogs/DA2/README.txt` (DocDB 8568).

- **Recommended defaults** (December 2026): `v2.3` for BGS, `v2.2` for QSO,
  `v2.1` for LRG and ELG. Always record the version used.
- Later versions contain only the tracers that changed, so check that your
  tracer is there before using one. As of December 2026:

  | Version | Tracers | Clustering subdirectories |
  |---|---|---|
  | `v2.3` | `BGS_BRIGHT`, `BGS_BRIGHT-21.35` | `nonKP/` |
  | `v2.2` | `QSO` | `nonKP/` |
  | `v2.1` | `BGS_ANY`, `BGS_BRIGHT`, `ELG_LOPnotqso`, `ELGnotqso`, `LRG`, `QSO` | `PIP/` |
  | `v2` | all tracers (`BGS_ANY`, `BGS_BRIGHT`, `BGS_FAINT`, `ELG_LOPnotqso`, `ELGnotqso`, `LRG`, `QSO`) | `nonKP/`, `PIP/` |
  | `v1`, `v1.1` | all tracers, incl. `LRG+ELG_LOPnotqso` | `BAO/blinded/`, `nonKP/` (`v1.1` also `PIP/`) |

  `v2.3` and `v2.2` clustering catalogs are in `nonKP/`; `v2.1` clustering
  catalogs are in `PIP/` only.
- `v2.3` has only `BGS_BRIGHT` and `BGS_BRIGHT-21.35`. For `BGS_ANY` use
  `v2.1` (or `v2`); `BGS_FAINT` catalogs exist only in `v2` (clustering in
  `v2/nonKP/`; `v2.1` has `BGS_FAINT` randoms but no data catalogs).
- The DR2 BGS clustering sample is `BGS_BRIGHT-21.35` (DR1 used
  `BGS_BRIGHT-21.5`).
- Full catalogs and randoms (`{TRACER}_full_HPmapcut.dat.fits`,
  `{TRACER}_{N}_full_HPmapcut.ran.fits`) are in the version directory.
- Clustering catalogs are in subdirectories:
  - `nonKP/`: unblinded, with completeness weights as in the DR1 key project;
  - `PIP/`: unblinded, with PIP bit weights from the alternate-MTL realizations;
  - `BAO/blinded/` (`v1`, `v1.1` only): blinded catalogs for BAO analyses.
  File names follow DR1: `{TRACER}_{NGC,SGC}_clustering.dat.fits` and
  `{TRACER}_{NGC,SGC}_{0..17}_clustering.ran.fits`, plus combined files not
  split by `NGC`/`SGC`.
- Mocks: `survey/catalogs/DA2/mocks/`.

### DR2 value-added catalogs

```text
/dvs_ro/cfs/cdirs/desi/vac/dr2/
```

This is the internal counterpart of `public/dr1/vac/dr1/`. In December 2026 it
holds: `bao-cosmo-params`, `civ-absorber`, `cosmos-xmmlss`, `fastphot`,
`fastspecfit` (`fastspecfit/loa/v1.0`, `v2.0`), `glam-uchuu`,
`lsdr9-photometry`, `m92-survey`, `single-fiber-lens`. Match the VAC's
production and version to the catalogs you join it with (desi-vacs skill).

## DR3 (`nevis`, in progress) and `matterhorn` (DR3 practice)

```text
/dvs_ro/cfs/cdirs/desi/spectro/redux/nevis/        spectra/ (uniqpix coadds), tiles/, zcatalog/v2/, exposures-nevis.fits, tiles-nevis.fits
/dvs_ro/cfs/cdirs/desi/spectro/redux/matterhorn/   same layout
```

- `nevis` is still being processed: files change and grow. Record the access
  date, and prefer a dated zcatalog snapshot (`zcatalog/v2-YYYYMMDD/`) when
  results must be reproducible.
- Starting with `matterhorn`, and continuing with `nevis` and future
  productions, HEALPix grouping has been replaced by adaptive-resolution
  "uniqpix": cross-tile coadds are under
  `spectra/SURVEY/PROGRAM/PIXGROUP/UNIQPIX/` (the counterpart of `healpix/`),
  and catalogs carry `UNIQPIX` in place of `HEALPIX`. See "Uniqpix Spectra" in
  `data-organization.md`.
- `nevis` `zcatalog/v2/zall/` has tile-cumulative catalogs but no `zall-pix`
  yet.
- Both use the v2 zcatalog format (`Z_BEST`, `Z_CONF`, `GOOD_SPEC`,
  `GOOD_Z_*`); see "Catalog Format Versions" in the desi-redshift-catalogs
  reference.
- DR3 adds two programs, `dark1b` and `bright1b`. Their targets are included
  in the `dark` and `bright` catalogs and subdirectories (there are no separate
  `dark1b`/`bright1b` zcatalog files). The DA3 LSS area also has
  `tiles-DARK1B.fits` and `collisions-DARK1B.fits`.
- LSS work in progress is in `survey/catalogs/DA3/LSS/`: `matterhorn-v2/LSScats/`
  (`v0`, `v0.1`) and `nevis-v2test/` (tests). These are development catalogs:
  use them only on the LSS group's instructions.
- `matterhorn` is a practice run of the DR3 pipeline. While `nevis` is in
  progress, use it to test DR3 science and develop analyses (including the v2
  formats), then rerun on `nevis` or the final DR3. **Do not publish results
  from `matterhorn`.**

---
_Last verified: 2026-12-03 by listing each directory named here (one level at a
time) on Perlmutter, reading `survey/catalogs/DA2/README.txt`, and checking that
`https://data.desi.lbl.gov/desi/spectro/redux/loa/` asks for credentials (HTTP 401)._
