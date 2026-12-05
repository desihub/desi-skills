# DESI Inspector

Use this reference when you need to retrieve DESI targets, spectra, and catalog
metadata via URL-based queries to the DESI Data Inspector at `https://inspector.desi.lbl.gov`.
Inspector is best for viewing a small number of spectra; it works up to a few hundred
spectra but isn't designed for bulk data access.

Official source documentation:
  * https://inspector.desi.lbl.gov
  * https://inspector.desi.lbl.gov/examples

## Tiles vs. healpix

DESI observes the sky by pointing at circular fields called **tiles**. Each tile is
assigned a unique `TILEID`, and individual fibers within that tile are assigned to
targets. A tile may be observed across multiple exposures spanning one or more nights,
and all exposures for a tile are coadded into a single tile-based spectrum identified
by `TILEID` + `FIBER`.

**Healpix coadds** go one step further: all tile-based spectra for a given target
(across every tile that observed it) are co-added together into a single deeper
spectrum, grouped by HEALPix sky pixel. This is the default because it gives the
best combined signal-to-noise for science. For productions that use uniqpix-based
grouping, inspector still calls these "healpix".

**When to use each:**
- Use **healpix** (the default for TARGETID and radec lookups) for the best combined
  spectrum of a target.
- Use **tiles** when you need per-observation provenance — e.g., finding which
  `TILEID`/`FIBER` observed a target, checking for fiber-level issues, or studying
  variability across epochs.

## URL pattern

```
https://inspector.desi.lbl.gov/RELEASE/TYPE[/GROUPING]/SELECTION[?OPTIONS]
```

| Segment      | Values / notes |
|--------------|----------------|
| `RELEASE`    | `edr`, `dr1`, `dr2`, `fuji`, `iron`, `loa`, `matterhorn` |
| `TYPE`       | `targets` (catalog rows) or `spectra` (flux arrays) |
| `GROUPING`   | optional: `tiles` or `healpix`; default depends on selection method (see below) |
| `SELECTION`  | see below |
| `OPTIONS`    | query-string filters and format; see below |

Note: In the `RELEASE` position, Inspector accepts either a release name
(e.g. `dr1`) or a spectroscopic production name (e.g. `iron`).

Public data (edr, dr1, fuji, iron) are available without authentication.
Private data (dr2, loa, matterhorn) will require a password.  DESI users should know
the password, but do not include the password in any code or notebooks even if private.

## Selection methods

The default grouping and allowed groupings differ by selection method:

| Selection method | Default grouping | Allowed groupings |
|------------------|------------------|-------------------|
| `TARGETID[,...]` | `healpix` | `healpix`, `tiles` |
| `radec/RA,DEC,RADIUS` | `healpix` | `healpix`, `tiles` |
| `TILEID/FIBERS` | `tiles` | `tiles` only — `/healpix/` will fail |

### Target ID list
```
/RELEASE/TYPE/TARGETID[,TARGETID,...]
/RELEASE/TYPE/healpix/TARGETID[,TARGETID,...]   # explicit healpix (same as default)
/RELEASE/TYPE/tiles/TARGETID[,TARGETID,...]     # tile-based: adds TILEID and FIBER columns
```
Examples:
- `/dr1/targets/39627908959964170,39627908959964322` — healpix coadd (default)
- `/dr1/targets/tiles/39627609339857460` — returns TILEID and FIBER for each observation
- `/dr1/spectra/tiles/39627609339857460` — tile-based spectra for that target

To get information for multiple targets, use a comma-separated list of IDs,
e.g. `/dr1/targets/39627908959964170,39627908959964322`, instead of multiple individual
`/dr1/targets/ID` queries.

### Cone search
```
/RELEASE/TYPE/radec/RA,DEC,RADIUS_ARCSEC
/RELEASE/TYPE/tiles/radec/RA,DEC,RADIUS_ARCSEC
```
Example: `/dr1/targets/radec/210,5,30` — targets within 30 arcsec of (210°, 5°)

### Tile + fiber
```
/RELEASE/TYPE/TILEID/FIBER_SPEC
/RELEASE/TYPE/tiles/TILEID/FIBER_SPEC            # equivalent — tiles is the default here
```
Fiber spec supports comma lists and ranges: `0-5,10,20:22`
- `0-5` inclusive, `0:5` exclusive (Python-style slice)

These are equivalent: `/dr1/targets/tiles/150/0:1000` and `/dr1/targets/150/0:1000`

Do NOT use `/healpix/` with this selection method — it will fail.

## Output formats

Append `?format=FORMAT` (default: `html`):

| format  | use case |
|---------|----------|
| `html`  | interactive browser view |
| `fits`  | binary table or spectra FITS file |
| `json`  | machine-readable catalog |
| `csv`   | pandas / astropy friendly |
| `ascii` | plain text table |

## Column filters

Append `?COLUMN=VALUE` query parameters (logical AND across all filters).

Comparison operators prefix the value:

| operator | meaning |
|----------|---------|
| *(none)* | equal   |
| `gt:`    | greater than |
| `lt:`    | less than |
| `ne:`    | not equal |

Examples:
```
?SPECTYPE=GALAXY&ZWARN=0&Z=gt:0.2&Z=lt:0.5
?SPECTYPE=QSO&Z=gt:2.1
```

## Spectra options

| parameter    | effect |
|--------------|--------|
| `plotnoise=1` | overlay noise model on interactive spectrum plot |

Tile-based vs. healpix coadds:
```
/dr1/spectra/tiles/radec/210,5,30     # tile-based
/dr1/spectra/healpix/radec/210,5,30  # cross-tile healpix coadds (default)
```

## Python usage

### Read a target catalog
```python
from astropy.table import Table

targets = Table.read(
    "https://inspector.desi.lbl.gov/dr1/targets/radec/210,5,30?format=csv",
    format="csv",
)
```

### Read spectra
```python
import matplotlib.pyplot as plt
from astropy.io import fits

url = "https://inspector.desi.lbl.gov/dr1/spectra/radec/210,5,30?format=fits"
with fits.open(url) as hdus:
    hdus.info()
    for camera in ("B", "R", "Z"):
        wave = hdus[f"{camera}_WAVELENGTH"].data
        flux = hdus[f"{camera}_FLUX"].data
        plt.plot(wave, flux[0])
plt.show()
```

### Filtered query
```python
from astropy.table import Table

url = (
    "https://inspector.desi.lbl.gov/dr1/targets/tiles/150/0:1000"
    "?SPECTYPE=GALAXY&ZWARN=0&Z=gt:0.2&Z=lt:0.5&format=csv"
)
galaxies = Table.read(url, format="csv")
```

## Quick reference

| task | URL |
|------|-----|
| Browse targets near a position | `/dr1/targets/radec/RA,DEC,RADIUS` |
| View spectra interactively | `/dr1/spectra/radec/RA,DEC,RADIUS` |
| Download target catalog as FITS | `/dr1/targets/radec/RA,DEC,RADIUS?format=fits` |
| Fetch specific targets by ID (healpix) | `/dr1/targets/ID1,ID2,...` |
| Find tile/fiber for a target ID | `/dr1/targets/tiles/TARGETID` |
| Fetch tile-based spectra for a target ID | `/dr1/spectra/tiles/TARGETID` |
| High-z QSOs on a tile | `/dr1/targets/tiles/TILEID/0:5000?SPECTYPE=QSO&Z=gt:2` |
| Spectra with noise model | `/dr1/spectra/radec/RA,DEC,RADIUS?plotnoise=1` |

---
_Last verified against https://inspector.desi.lbl.gov: 2026-05-05_
