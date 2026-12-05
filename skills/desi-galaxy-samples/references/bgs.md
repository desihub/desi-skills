# BGS

Use this reference for Bright Galaxy Survey sample choices and provenance.

Two official value-added catalogs that might be useful:

- EDR PROVABGS VAC: `https://data.desi.lbl.gov/doc/releases/edr/vac/provabgs/`
- EDR Uchuu VAC: `https://data.desi.lbl.gov/doc/releases/edr/vac/uchuu/`

## What BGS Is

BGS is DESI's bright-time galaxy survey. It targets relatively low-redshift
galaxies selected from Legacy Surveys imaging and is observed in the bright
program, along with Milky Way Survey targets and calibration targets.

## Sample Definition

Use `BGS_TARGET` target bits or documented BGS LSS catalogs for sample
definitions. Common distinctions include bright and faint BGS target selections;
the exact bit names should be read with `desitarget` masks or documented catalog
metadata rather than hard-coded from memory.

For spectroscopic summaries, keep:

- `TARGETID`;
- `SURVEY` and `PROGRAM`;
- `BGS_TARGET` and any survey-version target bit columns;
- `Z`, `ZWARN`, `DELTACHI2`, and `COADD_FIBERSTATUS`;
- tile/fiber assignment context when studying completeness.

## DR1 Redshift Success Criterion

For v1 catalogs (DR1 `iron`), the DR1 LSS analysis counts a BGS observation as
a success when (DESI 2024 II, arXiv:2411.12020, Sec. 3 and Table 3):

```text
ZWARN == 0  and  DELTACHI2 > 40
```

The DR1 cosmology sample is `BGS_BRIGHT-21.5`: `BGS_BRIGHT` targets with
`0.1 < z < 0.4` and `M_r < -21.5`, where
`M_r = ABSMAG01_SDSS_R + 0.97*z - 0.095`. `ABSMAG01_SDSS_R` is FastSpecFit's
SDSS r-band absolute magnitude, k-corrected to the band shifted to `z = 0.1`
and computed with `h = 1` (so it is `M - 5 log10 h`); `0.97*z - 0.095` is the
e-correction (`LSS` `mkCat_main.py`). The `BGS_BRIGHT` full catalogs carry
`ABSMAG01_SDSS_R`. DR1 has no `BGS_FAINT` LSS catalog: BGS Faint targets are
only in `BGS_ANY`. For v2
catalogs (DR3 productions only, so far) use `GOOD_Z_BGS` instead; see
"Catalog Format Versions" in the desi-redshift-catalogs skill.

The DR2 (`loa`) LSS catalogs use `BGS_BRIGHT-21.35` instead (internal; see
the internal-releases reference in desi-data-access).

## LSS And Clustering

For clustering-ready BGS work, use DESI LSS catalogs with BGS in the file names
and their matched random catalogs. BGS randoms, completeness, and weights are not
interchangeable with dark-time LRG/ELG/QSO products.

Record:

- LSS catalog version;
- BGS subsample;
- sky region;
- random catalog set;
- redshift range;
- weights used.

## EDR-Specific Products

The EDR PROVABGS VAC provides Bayesian stellar-population properties for BGS
galaxies in the DESI One-Percent Survey (`SV3`) using Legacy Surveys photometry
and DESI spectroscopy:

```text
vac/edr/provabgs/v1.0/
```

Use it for EDR/SV BGS physical-property work, not as a default DR1 BGS catalog.

The EDR Uchuu VAC provides One-Percent Survey BGS Bright lightcones over
`0.0 < z < 0.6`:

```text
vac/edr/uchuu/
```

Use these for EDR mock workflows only.

## Common Mistakes

- Filtering `zall-pix` by `PROGRAM == 'bright'` and calling the result a BGS LSS
  sample.
- Combining BGS and MWS bright-time targets.
- Ignoring BGS subsample bits.
- Applying dark-time completeness assumptions to BGS.

---
_Last verified against DR1 (iron) and EDR (fuji): 2026-06-24. Success criterion checked against arXiv:2411.12020 Sec. 3 on 2026-12-03._
