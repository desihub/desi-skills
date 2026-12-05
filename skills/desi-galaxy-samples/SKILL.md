---
name: desi-galaxy-samples
description: Use when an agent needs to define, select, or check a DESI galaxy tracer sample - Bright Galaxy Survey (BGS_ANY, BGS Bright/Faint, BGS_BRIGHT-21.5), luminous red galaxies (LRG), emission-line galaxies (ELG, ELG_LOP, ELG_LOPnotqso), or LRG+ELG - including target bits, redshift ranges, per-tracer redshift success cuts, GOOD_Z_* flags, LSS clustering catalogs, randoms, and weights. For quasars use desi-qso.
license: MIT
---

# DESI Galaxy Samples (BGS, LRG, ELG)

DESI's galaxy tracers share one workflow and differ mainly in target bits,
redshift range, and redshift-success criterion. Quasars are also a DESI tracer,
but have their own catalogs and redshift handling: use `desi-qso`.

## Core Workflow

1. Pick the tracer and subsample explicitly (table below). Ask if the user's
   wording is ambiguous, e.g. "BGS" could mean BGS_ANY, BGS_BRIGHT, or the
   DR1 clustering sample BGS_BRIGHT-21.5.
2. Pick the release with the rule in the `desi-data-access` skill.
3. For clustering, completeness, or anything cosmology-facing, start from the
   LSS catalogs and their matched randoms and weights (`desi-large-scale-structure`).
   Do not rebuild these samples from raw zcatalogs.
4. Otherwise, define membership from target bits (`DESI_TARGET`, `BGS_TARGET`;
   `SV1_*`/`SV3_*` columns for SV) — never from `SPECTYPE`.
5. Apply the tracer's redshift-success criterion:
   - v1 zcatalogs (DR1 `iron`, DR2 `loa`): use the "v1 success cut" column.
     The cuts are the same for every release; for how DESI used each sample in
     the DR2 collaboration analyses, see the DR2 key papers.
   - v2 zcatalogs (currently DR3 productions only): use the `GOOD_Z_*` flag
     from the `-extra` file. It already requires the primary target class
     (BGS_ANY, LRG|LGE, ELG) and `GOOD_SPEC`; add target bits only for a
     subsample (BGS_BRIGHT, ELG_LOPnotqso, LRG without LGE). See "Catalog Format Versions" in the
     `desi-redshift-catalogs` reference before assuming a production has v2.
6. Check the redshift range as a sanity check, not as the sample definition.
7. Keep `TARGETID`, target-bit columns, `SURVEY`, `PROGRAM`, redshift-quality
   and fiber-status columns, and report release, file paths, catalog version,
   and every cut with row counts.

## Tracers

| Tracer | Program | Target bit | DR1 redshift range | v1 success cut | v2 flag | DR1 LSS file (`LSScats/v1.5/`) |
|---|---|---|---|---|---|---|
| BGS_ANY | bright | `DESI_TARGET` bit 60 | — | `ZWARN==0 & DELTACHI2>40` | `GOOD_Z_BGS` | `BGS_ANY_{NGC,SGC}_clustering.dat.fits` |
| BGS Bright / Faint | bright | `BGS_TARGET` bit 1 / bit 0 | — | same as BGS | `GOOD_Z_BGS` | `BGS_BRIGHT_{NGC,SGC}_clustering.dat.fits` (no DR1 Faint file; Faint is in `BGS_ANY`) |
| BGS_BRIGHT-21.5 | bright | BGS_BRIGHT + abs-mag cut | 0.1–0.4, M_r < -21.5 (`ABSMAG01_SDSS_R`, h=1, + e-corr) | same as BGS | `GOOD_Z_BGS` | `BGS_BRIGHT-21.5_{NGC,SGC}_clustering.dat.fits` |
| LRG | dark | `DESI_TARGET` bit 0 | 0.4–1.1 | `ZWARN==0 & DELTACHI2>15 & Z<1.5` | `GOOD_Z_LRG` | `LRG_{NGC,SGC}_clustering.dat.fits` |
| ELG_LOP / ELG_LOPnotqso | dark | `DESI_TARGET` bit 5 (notqso: not also a QSO target) | 0.8–1.6 | `OII_FLUX>0 & OII_FLUX_IVAR>0 & log10(OII_FLUX*sqrt(OII_FLUX_IVAR)) + 0.2*log10(DELTACHI2) > 0.9` (no `ZWARN` cut) | `GOOD_Z_ELG` | `ELG_LOPnotqso_{NGC,SGC}_clustering.dat.fits` |
| LRG+ELG | dark | LRG or ELG_LOPnotqso | 0.8–1.1 overlap | each tracer's own cut | per tracer | `LRG+ELG_LOPnotqso_{NGC,SGC}_clustering.dat.fits` |

Randoms are `{TRACER}_{NGC,SGC}_{0..17}_clustering.ran.fits`. The ELG cut needs
`OII_FLUX`/`OII_FLUX_IVAR` from the `emline-*.fits` files (join on `TARGETID`),
not the zcatalog or FastSpecFit. The cuts match `desispec.validredshifts`. The
references give the bin edges, magnitude definitions, and sources (DR1 paper,
arXiv:2411.12020, Table 3); check them before quoting numbers in science output.

Check bit numbers with `desitarget` rather than trusting this table blindly:

```bash
python3 -c "from desitarget.targetmask import desi_mask, bgs_mask; print(desi_mask.LRG, desi_mask.ELG_LOP, desi_mask.BGS_ANY, bgs_mask.BGS_BRIGHT)"
```

## References

- `references/bgs.md` — BGS subsamples, bright-time context, BGS LSS products.
- `references/lrg.md` — LRG selection context and LSS products.
- `references/elg.md` — ELG subsamples, OII-based redshift quality, LSS products.

## Guardrails

- Do not use `SPECTYPE` as a tracer definition; `SPECTYPE == 'GALAXY'` covers
  all three tracers and much else.
- Do not reuse one tracer's success cut for another: the `DELTACHI2`
  thresholds differ and ELGs use an OII-based cut.
- Do not mix bright-time (BGS) and dark-time (LRG/ELG) randoms or weights, and
  do not combine BGS with MWS just because both are bright-time.
- Do not treat BGS Bright and Faint, or ELG_LOP and ELG_LOPnotqso, as
  interchangeable; state which one is used.
- Do not combine North/South photometric regions, LSS versions, or target
  versions without documenting the choice.
- Do not drop redshift-failure, fiber-assignment, or imaging-systematic weights
  in clustering work.

## See Also

- `desi-qso` for quasar targets, catalogs, and redshifts.
- `desi-targeting-photometry` for target-bit columns and Legacy Surveys context.
- `desi-redshift-catalogs` for zcatalog columns and v1/v2 formats.
- `desi-large-scale-structure` for randoms, weights, mocks, and clustering.
- `desi-spectra-analysis` for checking individual (e.g. emission-line) spectra.
- `desi-data-access` for release choice and data paths.
