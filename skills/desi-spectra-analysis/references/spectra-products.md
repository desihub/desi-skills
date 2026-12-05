# Spectra Products

Use this reference when reading, plotting, or interpreting DESI spectra.

Official sources:

- DESI data organization: `https://data.desi.lbl.gov/doc/organization/`
- DESI bitmask data model: `https://desidatamodel.readthedocs.io/en/latest/bitmasks.html`
- DR1 known issues: `https://data.desi.lbl.gov/doc/releases/dr1/known-issues/`
- EDR known issues: `https://data.desi.lbl.gov/doc/releases/edr/known-issues/`

## File Choice

- HEALPix coadds: best default for object-centric full-depth spectra. In
  iron/loa/fuji they are grouped by HEALPix pixel (`NSIDE=64`, NESTED;
  `HPXNSIDE`/`HPXPIXEL` in the primary header) under `healpix/`. From
  matterhorn on, the grouping is adaptive uniqpix under `spectra/` (header
  `SPGRP = 'uniqpix'`, `UNIQPIX`); the files and HDUs are the same. See "Uniqpix
  Spectra" in the desi-data-access data-organization reference.
- Tile cumulative coadds: use when the question is about a tile or tile-level
  observing product.
- Per-night products: use for night-level or variability/QA questions.
- Exposure-level products: release-dependent; inspect the data model before use.

In HEALPix directories, common file prefixes are `spectra` (gzipped), `coadd`,
`redrock`, `rrdetails`, `emline`, `qso_mgii`, and `qso_qn` (plus `rrmodel` from
matterhorn on). Start with `coadd` for most
object spectra and keep the matching `redrock` file nearby for redshift
provenance.

## Common FITS Pattern

Many DESI spectral products contain:

- `FIBERMAP`: target, fiber, sky-position, and observing metadata.
- `EXP_FIBERMAP`: exposure-level provenance for coadds, when present.
- `B_WAVELENGTH`, `R_WAVELENGTH`, `Z_WAVELENGTH`: wavelength arrays.
- `B_FLUX`, `R_FLUX`, `Z_FLUX`: flux arrays.
- `B_IVAR`, `R_IVAR`, `Z_IVAR`: inverse variance arrays.
- `B_MASK`, `R_MASK`, `Z_MASK`: mask arrays.
- `B_RESOLUTION`, `R_RESOLUTION`, `Z_RESOLUTION`: resolution matrices, when
  present.
- `SCORES`: per-spectrum summary statistics (e.g. median flux and S/N per
  arm, TSNR2), used for QA.

Do not assume the layout. Inspect HDU names for the actual file.

## Arm Wavelength Coverage

| Arm | Extension prefix | Coadd wavelength grid |
|---|---|---|
| Blue | `B_` | 3600-5800 Angstrom |
| Red | `R_` | 5760-7620 Angstrom |
| IR | `Z_` | 7520-9824 Angstrom |

The grids are linear with 0.8 Angstrom steps, in vacuum wavelengths (checked
on DR1 coadds; read `*_WAVELENGTH` rather than hard-coding them). The
spectrograph passbands are slightly wider than these grids. Arms overlap in
wavelength. Do not interpolate across arms unless a single-grid
product is explicitly needed.

## Resolution Matrix

DESI spectral files typically include a per-arm `RESOLUTION` extension with
shape similar to `n_targets x n_diagonals x n_wavelength`. This encodes the
effective line-spread function as a band-diagonal matrix. It is per-spectrum and
per-wavelength, can have non-Gaussian tails, can be asymmetric, and is not fully
flux-conserving at every wavelength.

If using `desispec.io.read_spectra`, access sparse matrices through
`spectra.R[arm][row]` and compare `R.dot(model)` to the observed flux. If
reading raw HDUs, construct a `scipy.sparse.dia_matrix` from the stored
diagonals or use `desispec.resolution.Resolution` when `desispec` is available.
Discard or downweight the first and last few wavelength bins of each arm for
precision model comparisons because edge effects are strongest there.

For both EDR/Fuji and DR1/Iron, the DESI known-issues pages note that coadd
resolution matrices are suboptimal because individual resolution matrices were
not weighted correctly during coaddition. The effect is usually small, but it can
matter for detailed spectral modeling; regenerate coadds with current `desispec`
when resolution precision is central to the task.

## Sky And Calibration Extensions

Some products include sky or calibration-related products such as:

- `sky-*.fits.gz` (exposure level, like `frame`/`sframe`/`cframe`): the sky model subtracted from each fiber.
  Coadd and spectra files carry no sky HDU.

Strong sky-line residuals, especially around O I 5577 Angstrom, Na D 5893
Angstrom, and OH bands beyond 7000 Angstrom, are often flagged in masks but can
still affect adjacent pixels. Inspect the mask before interpreting features near
known sky lines.

## `coadd-*.fits` Vs `spectra-*.fits`

- `coadd-*.fits`: one row per target, one wavelength grid per arm, co-added
  flux. This is the standard choice for object-centric analysis.
- `spectra-*.fits`: one row per exposure contribution per target. Use for
  variability, epoch-level, observing-history, or QA studies.

Extension layouts differ between products. Always inspect HDU names before
reading.

In coadds, target-level columns stay in `FIBERMAP`; exposure-specific columns
such as individual `TILEID`, `FIBER`, `NIGHT`, or `EXPID` may be represented in
`EXP_FIBERMAP` instead of the coadd `FIBERMAP`.

## Using `desispec` For Reading

If `desispec` is available, `desispec.io.read_spectra(path)` handles extension
layout variations across file types and returns a `Spectra` object. Key
attributes include `.wave`, `.flux`, `.ivar`, `.mask`, and `.fibermap`. The
`.wave`, `.flux`, `.ivar`, and `.mask` attributes are dicts keyed by
lowercase arm, `'b'`, `'r'`, `'z'` (`spec.bands`); iterate over arms explicitly rather than assuming a single unified
array.

Use `read_spectra` in preference to raw `fits.open` for production analysis.

Useful `desispec` operations:

- Slice a `Spectra` object with a row mask to keep a target class or target list.
- Use `desispec.spectra.stack` to combine compatible `Spectra` objects.
- Use `desispec.io.write_spectra` to save a deterministic subset.
- Use `desispec.io.read_spectra_parallel` when starting from a target table that
  spans many HEALPix files.
- Use `desispec.coaddition.coadd_cameras` only when a single camera-combined
  wavelength grid is acceptable; keep separate arms for analyses sensitive to
  camera boundaries or arm-specific resolution.

## Inverse Variance And Masks

`IVAR` is inverse variance, equal to `1 / error^2`. `IVAR == 0` means the pixel
has effectively infinite error and should be excluded from quantitative work.
`MASK == 0` means no known mask bit is set. In standard spectra and coadd files,
masked pixels have `IVAR` set to zero, so filtering on positive inverse variance
is usually equivalent to requiring unmasked pixels for fitting.

DESI uses several different spectroscopic masks:

- `SPECMASK` is the wavelength-dependent spectral mask. In FITS spectra and
  coadd files it appears as `B_MASK`, `R_MASK`, and `Z_MASK`; in frame-like files
  it appears as `MASK`. All `SPECMASK` bits are bad for that flux bin, so
  non-zero values should be excluded or explicitly modeled.
- `FIBERSTATUS` applies to an entire fiber or coadded target spectrum. It appears
  in `FIBERMAP` for frame/sframe/cframe/spectra products, in `EXP_FIBERMAP` for
  coadds, as `COADD_FIBERSTATUS` in coadd/redrock products, and as
  `QAFIBERSTATUS` in QA products.
- `CCDMASK` applies to 2D spectrograph CCD preprocessing images and is stored in
  `preproc` `MASK` HDUs. Do not confuse it with per-wavelength `SPECMASK`.

Unlike `SPECMASK`, not every `FIBERSTATUS` bit means the spectrum is unusable.
Bits such as `RESTRICTED` are informational, while bits such as `BROKENFIBER`,
`BADPOSITION`, `BADFIBER`, bad amplifier bits, and petal-level QA bits usually
need exclusion or careful treatment. The DESI bitmask data model notes that
`NEARCHARGETRAP` and `VARIABLETHRU` are DR2/Loa-era bits and were not set in
DR1/Iron.

Common `SPECMASK` bits include `SOMEBADPIX`, `ALLBADPIX`, `COSMIC`, `LOWFLAT`,
`BADFIBERFLAT`, `BRIGHTSKY`, `BADSKY`, `BAD2DFIT`, `NODATA`, `BADFIBER`, and
`BADCOLUMN`. Decode masks by bit operations; a single integer can encode
multiple problems.

For DR1/Iron, the DESI known-issues page reports a flux-calibration bug that
makes the variance of all spectra too small (`IVAR` too large), so formal errors
are underestimated. The effect is small at low S/N and grows with S/N, up to a
factor of ~5 in variance at S/N ~100 per pixel. Treat formal
errors from DR1 spectra as pipeline estimates that may need validation for
precision line fitting, stellar work, or stacked-spectrum uncertainty budgets.

## Plotting Rules

- Match target rows through `TARGETID` in the metadata table.
- Plot flux with the corresponding wavelength for each arm.
- Use inverse variance and masks for quantitative work.
- Label the plot with `TARGETID`, file path, release, and redshift source when
  available.
- Avoid joining arms by interpolation unless the task requires a single grid.

For Data Lab plus SPARCL workflows, DESI spectra are retrieved by SPARCL
`specid`, which corresponds to DESI `TARGETID` for DESI records. The returned
records may include multiple survey/program spectra for the same target; select
`specprimary` or match back to `zcat_primary` depending on the task.

## Analysis Rules

- Redshift provenance matters. State whether the redshift comes from redrock,
  a VAC, manual inspection, or user input.
- Rest-frame wavelengths require division by `1 + z`.
- Strong sky residuals and masked regions can mimic or hide spectral features.
- Line measurements should document continuum model, mask treatment, wavelength
  frame, units, resolution treatment, and uncertainty method.
- For population analyses, prefer catalog-level VACs such as FastSpecFit or
  EMFit when they already provide the desired measurements.

For EDR/Fuji and the DR1 Guadalupe supplementary production, the DESI
known-issues pages document that `emline` equivalent widths are overestimated by
`(1 + Z)**2`. The issue is corrected in later productions such as DR1/Iron.
Check the release and spectroscopic production before using `emline` equivalent
widths directly.

## QA And Failure Diagnostics

For suspicious spectra or localized redshift failures, prefer tile or exposure
products over HEALPix coadds because the issue may be tied to a camera, petal,
fiber range, night, or exposure.

Useful frame distinctions:

- `frame`: raw extracted spectra in electrons per Angstrom.
- `sframe`: fiber-flatfielded, sky-subtracted spectra in electrons per Angstrom.
- `cframe`: fiber-flatfielded, sky-subtracted, flux-calibrated spectra in
  `1e-17 erg/s/cm2/Angstrom`.

In frame image views, rows are fibers and columns are wavelengths. Vertical
structures indicate wavelength-localized sky subtraction or flux-calibration
issues; CCD-level problems often appear curved because wavelength-to-CCD-row
mapping changes with fiber. Groups of about 50 adjacent fibers can be meaningful
because they map to localized focal-plane or CCD groupings. A false high-redshift
QSO cluster can be produced by a broad negative dip that redrock interprets as
Lyman-alpha, so inspect spectra and sky-subtracted sky fibers before trusting a
localized redshift anomaly.

For DR1/Iron, night 20211212 had a petal/spectrograph 9 calibration issue for
fibers 4500-4999 on a small set of tiles. A supplementary reprocessing exists at
`spectro/redux/reproc_20211212_iron/`, while the main Iron HEALPix summaries were
not replaced. Use the DR1 known-issues page when diagnosing those tile/fiber
combinations.

---
_Last verified against DR1 (iron) and EDR (fuji): 2026-06-24_
