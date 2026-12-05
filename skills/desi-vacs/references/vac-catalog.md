# VAC Catalogs

Use this reference when locating, joining, or citing DESI value-added catalogs
(VACs).

Official sources:

- DESI VAC index: `https://data.desi.lbl.gov/doc/vac/`
- DESI VAC data-model index: `https://desidatamodel.readthedocs.io/en/latest/DESI_ROOT/vac/RELEASE/index.html`

## Location

DESI public VACs live under:

```text
vac/RELEASE/
```

For DR1 public data:

```text
https://data.desi.lbl.gov/public/dr1/vac/dr1/
```

The repeated `dr1` is expected: the first `dr1` is the release root, and the
second is the VAC release directory inside the tree.

For EDR public data:

```text
https://data.desi.lbl.gov/public/edr/vac/edr/
```

The DESI data-model VAC index documents only some VAC families. Treat it as a
schema reference for products that have pages there, not as the complete list of
released VACs. Use the DESI data documentation release pages for the full VAC
inventory.

## Join Rules

- Join on `TARGETID` + `SURVEY` + `PROGRAM` when both tables have those
  columns. `TARGETID` alone is not unique in `zpix`/`zall-pix` or in per-coadd
  VACs (FastSpecFit, emline), so a `TARGETID`-only join multiplies rows. For a
  one-row-per-target VAC, reduce the parent to one row per target first (e.g.
  `ZCAT_PRIMARY`). Check row counts before and after: a one-to-one join must
  not grow.
- If coordinate matching is required, record the match radius, coordinate frame,
  duplicate handling, and row counts before and after the join.
- VACs usually cover subsets. Always report parent rows with no VAC match.
- Preserve the VAC path, version, parent spectroscopic production, and release.

## Common DR1 VAC Families

DR1 has no visual-inspection VAC (`vac/dr1/` has no `vi/`); the VI catalogs are in EDR (`vac/edr/vi/`).

| VAC family | Typical use | Join/provenance notes |
|---|---|---|
| AGN/Galaxy classification (`agngal`) | Spectral and infrared AGN/galaxy diagnostics for extragalactic spectra of all target classes | Renamed from `agnqso` (same content, 2026-02-25); cite and use the `agngal` name. Not the DR1 quasar catalog: for that see `survey/catalogs/dr1/QSO/iron/` and `desi-qso`. See `https://data.desi.lbl.gov/doc/releases/dr1/vac/agngal/`. |
| FastSpecFit | Stellar continua, emission-line fluxes, equivalent widths, stellar masses, star-formation rates | One row per (`TARGETID`, `SURVEY`, `PROGRAM`) coadd; join on all three. DR1 versions are under `vac/dr1/fastspecfit/iron/` (`v1.0` to `v4.0`; layouts differ, e.g. `v3.0/catalogs/` has one file per survey-program, `fastspec-iron-{survey}-{program}.fits`, with main bright/dark split into `-nside1-hpNN` files, and HDUs `METADATA`, `SPECPHOT`, `FASTSPEC`). List the version directory before building a path. DR1 docs point to external FastSpecFit Iron documentation. |
| Stellar mass and physical properties (`cigale`, `stellar-mass-emline`) | SED-fit stellar masses, SFRs and other physical properties; stellar masses with emission-line measurements | `cigale/iron/v1.2/IronPhysProp_v1.2.fits` (HDU `DATA`, ~17M rows; an `_AfterBurner` variant alongside) and `stellar-mass-emline/v1.0/dr1_galaxy_stellarmass_lineinfo_v1.0.fits` (HDU `EMLINES_MASS`, ~15M rows). Both carry `TARGETID`, `SURVEY`, `PROGRAM`: join on all three. Compare with FastSpecFit before choosing; the methods differ. |
| QSO and Ly-alpha VACs | Afterburner classifications, BAL/DLA flags, quasar redshifts, Ly-alpha deltas, correlations | Cross-reference `desi-qso` and `desi-lya`; QSO VAC coverage is not equivalent to `SPECTYPE == 'QSO'`. |
| Cosmology products | BAO/full-shape chains, clustering measurements, window matrices, covariances | Use released products for published constraints rather than recomputing from snippets. |
| EMFit and related line catalogs | Emission-line measurements for specific galaxy samples | Check redshift range and target-class coverage before joining. |
| LS DR9 photometry | DESI target plus Tractor photometry tables | Use when released target/photometry joins are preferred over reconstructing joins manually. |

## Common EDR VAC Families

| VAC family | Typical use | Join/provenance notes |
|---|---|---|
| Redshift VAC (`zcat`) | Corrected EDR catalog-level redshifts | Prefer over original EDR `spectro/redux/fuji/zcatalog/zall-*.fits`; see `https://data.desi.lbl.gov/doc/releases/edr/vac/zcat/`. |
| QSO, BAL, DLA, MgII absorber | EDR quasar and absorber products | Use for EDR/SV quasar reproducibility; cross-reference `desi-qso` and `desi-lya`. |
| LSS | EDR clustering catalogs and One-Percent Survey workflows | Do not mix with DR1/Iron LSS catalogs in a single measurement. |
| Ly-alpha forest | EDR forest products | Use for EDR Ly-alpha reproducibility rather than DR1 Y1 forest products. |
| Visual Inspection | SV1 expert redshift checks and quality grades | DESI VI quality grades 4, 3, 2, 1, and 0 correspond to confident, probable, possible, bad, and no-signal classifications; DESI science uses grades >= 2.5 when a confident/pass threshold is needed. |
| Physical properties (`provabgs`, `cigale`, `stellar-mass-emline`) | PROVABGS Bayesian SED fits of SV3 BGS (`provabgs/v1.0/BGS_ANY_full.provabgs.sv3.v0.hdf5`, HDF5); CIGALE and stellar-mass/emission-line catalogs for `fuji` | Check coverage (PROVABGS is SV3 BGS only) and the file format before joining. |
| LS DR9 photometry | EDR target plus Tractor photometry tables | Keep separate from the DR1/Iron LS DR9 VAC version. |

The EDR VAC template page in the DESI documentation is a placeholder and should
not be treated as a data product.

## Citation Rules

For derived work, cite:

- the DESI data release;
- the VAC paper or documentation;
- any parent catalog paper required by the VAC;
- the exact file path, version, and access date used.

---
_Last verified against DR1 (iron) and EDR (fuji): 2026-06-24. DR1 and EDR VAC directory listings, FastSpecFit v3.0, CIGALE, stellar-mass-emline and agngal checked 2026-12-04._
