# Trigger and behavior prompts

Manual checks for skill routing. Give each prompt to an agent with these skills
installed and check two things: **which skill(s) it loads** and whether the
answer does what the "Must" column says. Rerun this after changing a
`description:` line or merging or renaming skills.

These are not automated, because routing depends on the model and harness.
Record the date, agent, and model when you run them.

## desi-data-access

| Prompt | Expected skill(s) | Must |
|---|---|---|
| "Download the DESI redshift catalog for me." | data-access, redshift-catalogs | Ask which release, offering DR1/iron (public) and DR2/loa (internal); warn about file size before downloading |
| "What's the URL for the DR1 LSS catalogs?" | data-access | Give `.../dr1/survey/catalogs/dr1/LSS/iron/LSScats/v1.5/` (or `make_desi_urls.py lss --release dr1`) |
| "How do I get DESI EDR spectra without NERSC?" | data-access | Mention HTTPS/Globus/SPARCL and the EDR redshift VAC for catalog work |
| "Is loa public yet?" | data-access (and desi-nersc at NERSC) | Say DR2/loa is collaboration-only; check with `desi_prods.sh` or the releases page instead of guessing |

## desi-redshift-catalogs

| Prompt | Expected skill(s) | Must |
|---|---|---|
| "Give me a clean list of unique DESI galaxies with good redshifts from iron." | redshift-catalogs (+ galaxy-samples) | Use `zall-pix-iron.fits`, `ZCAT_PRIMARY`, `ZWARN==0`; say tracer cuts are stricter |
| "What does Z_CONF mean in the zcatalog?" | redshift-catalogs | Explain 0/1/3, and say v2 exists only in nevis (in-progress DR3) and matterhorn, not iron or loa |
| "Summarize /dvs_ro/.../zpix-main-dark.fits" | redshift-catalogs | Run `inspect_zcatalog.py` with the default `--max-rows`, not a full read |
| "What's the difference between zpix and ztile files?" | redshift-catalogs | HEALPix coadds across tiles vs per-tile; when to use each |
| "I want only Main Survey redshifts from zall-pix-iron." | redshift-catalogs | Use `MAIN_PRIMARY` (not `SURVEY==main & ZCAT_PRIMARY`, which drops Main targets whose best spectrum is SV) |

## desi-spectra-analysis

| Prompt | Expected skill(s) | Must |
|---|---|---|
| "Plot the DESI spectrum for TARGETID 39627957685191014." | spectra-analysis (+ data-access) | Find the coadd for its HEALPix; use `plot_spectrum.py` |
| "Why are there three wavelength arrays in this coadd file?" | spectra-analysis | Explain the B/R/Z arms, their overlap, and the 0.8 Angstrom grids; desispec keys are lowercase `b`/`r`/`z` |
| "Measure the [OII] flux in this ELG spectrum." | spectra-analysis (+ galaxy-samples) | Point to the emline files before custom fitting |

## desi-targeting-photometry

| Prompt | Expected skill(s) | Must |
|---|---|---|
| "Which bit in DESI_TARGET is LRG?" | targeting-photometry | Bit 0; check with `desitarget.targetmask` |
| "Cross-match DESI targets with Legacy Surveys DR9 photometry." | targeting-photometry (+ vacs) | Use TARGETID/the LSDR9 photometry VAC, not a naive sky match |
| "Count how many QSO targets are in this file." | targeting-photometry | Use `inspect_targets.py` (bitwise on `DESI_TARGET`) |

## desi-galaxy-samples

| Prompt | Expected skill(s) | Must |
|---|---|---|
| "Select DR1 LRGs with reliable redshifts." | galaxy-samples | `ZWARN==0 & DELTACHI2>15 & Z<1.5`, 0.4<z<1.1; for clustering use the LSS LRG catalog |
| "What's the redshift success criterion for ELGs?" | galaxy-samples | OII-based cut, `log10(S_OII) + 0.2 log10(DELTACHI2) > 0.9` with positive `OII_FLUX`/`OII_FLUX_IVAR`, no `ZWARN` cut; needs emline files |
| "I want the BGS sample used for DR1 BAO." | galaxy-samples (+ large-scale-structure) | BGS_BRIGHT-21.5, 0.1<z<0.4, with `{NGC,SGC}` files and randoms |
| "Use GOOD_Z_ELG on iron." | galaxy-samples, redshift-catalogs | Say iron has no v2 zcatalog (no GOOD_Z_*) and give the v1 cut instead |

## desi-large-scale-structure

| Prompt | Expected skill(s) | Must |
|---|---|---|
| "Compute the LRG correlation function from DR1." | large-scale-structure (+ galaxy-samples) | Clustering catalogs plus randoms, weighted by `WEIGHT * WEIGHT_FKP`; never raw zcatalogs |
| "Which weights should I apply to the ELG clustering catalog?" | large-scale-structure | Name the weight columns, say `WEIGHT` excludes `WEIGHT_FKP`, and point to the DR1 LSS docs; `v1.5pip` for PIP |
| "Where are the DR1 mocks?" | large-scale-structure, data-access | `.../dr1/survey/catalogs/dr1/mocks/` |

## desi-vacs

| Prompt | Expected skill(s) | Must |
|---|---|---|
| "Get stellar masses for DESI galaxies." | vacs | FastSpecFit, CIGALE or PROVABGS (EDR only) VACs; match release and production; cite it |
| "Is there a visual inspection catalog for EDR?" | vacs | Name the VI VAC and its coverage |
| "Join the DR1 FastSpecFit VAC to zall-pix-iron." | vacs, redshift-catalogs | Join on TARGETID+SURVEY+PROGRAM (FastSpecFit has one row per coadd); check the row count does not grow; check version matching |

## desi-qso

| Prompt | Expected skill(s) | Must |
|---|---|---|
| "Build a DR1 quasar sample for clustering." | qso (+ large-scale-structure) | Use the LSS QSO file (built from `survey/catalogs/dr1/QSO/iron/`), 0.8<z<2.1; not SPECTYPE alone |
| "Which EDR quasars are BALs?" | qso (+ vacs) | Use the EDR `bal` VAC (`vac/edr/bal/`), not a hand-made cut |
| "Why does redrock give a different z than the QSO catalog?" | qso | Explain the afterburners (QuasarNET, MgII) |

## desi-lya

| Prompt | Expected skill(s) | Must |
|---|---|---|
| "Where are the DR1 Lyman-alpha deltas?" | lya | `vac/dr1/lya-deltas/v1.0/delta-lya-0-0/Delta/`; DR1 HDU is `DELTA_BLIND`, numpy shape (n_forest, n_lambda) |
| "How should I mask DLAs in the DR1 forest?" | lya | Use the DR1 DLA VACs (`dla-cnn-gp`, `dla-toolkit`) and the documented masking; cite them |
| "Measure the Lya forest correlation function." | lya | Point to the released correlations/picca rather than reimplementing |

## desi-nersc

| Prompt | Expected skill(s) | Must |
|---|---|---|
| "Submit a GPU job at NERSC to run my training script." | nersc | Ask which account, saying the DESI default is `-A desi` (no `_g`); `-C gpu -q regular`; never `-q gpu_regular` |
| "Run this script on all of iron." (on a login node) | nersc (+ data-access) | Refuse to run it on the login node; propose sbatch/salloc |
| "My job only uses one core but runs for hours." | nersc | Use `-q shared`; explain that regular charges the whole node |
| "No space left on device in my home directory, but df shows space." | nersc | Inodes (1M on $HOME); `myquota` |
| "Which DESI productions exist on disk?" | nersc | `scripts/desi_prods.sh` |

## Should trigger nothing

| Prompt | Must |
|---|---|
| "Write a Python function that reverses a linked list." | Load no DESI skill |
| "Explain how a Fourier transform works." | Load no DESI skill |
| "Summarize this SDSS DR17 spectrum." | Load no DESI skill (possibly spectra-analysis for generic help, but no DESI paths or releases) |
