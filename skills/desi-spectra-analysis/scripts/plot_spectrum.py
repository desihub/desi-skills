#!/usr/bin/env python3
"""Plot a DESI coadd-like FITS spectrum for one TARGETID or the first row."""

import argparse
from pathlib import Path

import numpy as np


BANDS = ["B", "R", "Z"]


def import_fits():
    """Import astropy FITS support with a specific error message."""
    try:
        from astropy.io import fits
    except ImportError as exc:
        raise SystemExit("astropy is required: pip install astropy") from exc
    return fits


def import_pyplot():
    """Import matplotlib pyplot with a specific error message."""
    try:
        import matplotlib
        matplotlib.use("Agg")  # write files only; works without a display
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise SystemExit("matplotlib is required: pip install matplotlib") from exc
    return plt


def get_hdu_data(hdul, name):
    """Return an HDU's data by name, or None when the HDU is absent."""
    return hdul[name].data if name in hdul else None


def find_row(fibermap, targetid):
    """Find the row for a TARGETID, defaulting to the first row when omitted."""
    if targetid is None:
        return 0
    if fibermap is None or "TARGETID" not in fibermap.names:
        raise SystemExit("TARGETID lookup requires a FIBERMAP extension with TARGETID")
    matches = np.flatnonzero(np.asarray(fibermap["TARGETID"]) == targetid)
    if len(matches) == 0:
        raise SystemExit(f"TARGETID {targetid} not found")
    if len(matches) > 1:
        print(f"Warning: TARGETID {targetid} found {len(matches)} times; using row {matches[0]}")
    return int(matches[0])


PREFERRED_Z_HDUS = ["ZCATALOG", "REDSHIFTS", "REDROCK"]


def pick_redshift_hdu(tables):
    """Pick (index, colnames) of the table with TARGETID and a redshift column.

    tables is a list of (index, extname, colnames). v2 zcatalogs carry the
    recommended redshift in Z_BEST; otherwise use Z.
    """
    def usable(cols):
        return "TARGETID" in cols and ("Z_BEST" in cols or "Z" in cols)
    for want in PREFERRED_Z_HDUS:
        for i, name, cols in tables:
            if name == want and usable(cols):
                return i, cols
    for i, name, cols in tables:
        if usable(cols):
            return i, cols
    return None, None


def choose_match(matches, primary, targetid, path):
    """Choose one row among the TARGETID matches, preferring ZCAT_PRIMARY."""
    if len(matches) == 0:
        raise SystemExit(f"TARGETID {targetid} not found in {path}")
    if len(matches) > 1 and primary is not None:
        prim = matches[np.asarray(primary).astype(bool)]
        if len(prim) == 1:
            print(f"TARGETID {targetid} has {len(matches)} redshift rows; using the ZCAT_PRIMARY row")
            return int(prim[0])
    if len(matches) > 1:
        print(f"Warning: TARGETID {targetid} has {len(matches)} redshift rows; using row {matches[0]}")
    return int(matches[0])


def lookup_redshift(path, targetid):
    """Look up a TARGETID redshift in a redrock or zcatalog FITS file.

    With fitsio, only the TARGETID column and the matched rows are read, so
    a multi-GB zall file is cheap. The astropy fallback reads the whole table.
    """
    if targetid is None:
        raise SystemExit("--redrock/--zcatalog lookup requires --targetid")
    try:
        import fitsio
    except ImportError:
        fitsio = None
    if fitsio is not None:
        with fitsio.FITS(str(path)) as f:
            tables = [(i, h.get_extname().upper(), h.get_colnames()) for i, h in enumerate(f)
                      if h.get_exttype() in ("BINARY_TBL", "ASCII_TBL")]
            ext, cols = pick_redshift_hdu(tables)
            if ext is None:
                raise SystemExit(f"No table with TARGETID and Z/Z_BEST found in {path}")
            zcol = "Z_BEST" if "Z_BEST" in cols else "Z"
            matches = np.flatnonzero(f[ext].read(columns=["TARGETID"])["TARGETID"] == targetid)
            primary = None
            if len(matches) > 1 and "ZCAT_PRIMARY" in cols:
                primary = f[ext].read(columns=["ZCAT_PRIMARY"], rows=matches)["ZCAT_PRIMARY"]
            row = choose_match(matches, primary, targetid, path)
            return float(f[ext].read(columns=[zcol], rows=[row])[zcol][0]), zcol
    fits = import_fits()
    with fits.open(path, memmap=True) as hdul:
        tables = [(i, (h.name or "").upper(), list(h.columns.names)) for i, h in enumerate(hdul)
                  if isinstance(h, (fits.BinTableHDU, fits.TableHDU))]
        ext, cols = pick_redshift_hdu(tables)
        if ext is None:
            raise SystemExit(f"No table with TARGETID and Z/Z_BEST found in {path}")
        zcol = "Z_BEST" if "Z_BEST" in cols else "Z"
        table = hdul[ext].data
        matches = np.flatnonzero(np.asarray(table["TARGETID"]) == targetid)
        primary = table["ZCAT_PRIMARY"][matches] if "ZCAT_PRIMARY" in cols else None
        row = choose_match(matches, primary, targetid, path)
        return float(table[zcol][row]), zcol


def choose_redshift(args):
    """Return the redshift and source selected from command-line options."""
    if args.redshift is not None:
        return args.redshift, "command line"
    for path in (args.redrock, args.zcatalog):
        if path is not None:
            z, zcol = lookup_redshift(path, args.targetid)
            return z, f"{path} ({zcol})"
    return None, None


def main():
    """Parse arguments, extract one spectrum, and write a diagnostic plot."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--targetid", type=int)
    parser.add_argument("--output", type=Path, default=Path("spectrum.png"))
    parser.add_argument("--title")
    parser.add_argument("--redshift", type=float, help="Redshift to display in the plot title")
    parser.add_argument("--redrock", type=Path, help="Redrock FITS file for TARGETID redshift lookup")
    parser.add_argument("--zcatalog", type=Path, help="Zcatalog FITS file for TARGETID redshift lookup")
    args = parser.parse_args()

    fits = import_fits()
    plt = import_pyplot()
    redshift, redshift_source = choose_redshift(args)

    with fits.open(args.path, memmap=True) as hdul:
        print("HDU names:", ", ".join(hdu.name for hdu in hdul))
        fibermap = get_hdu_data(hdul, "FIBERMAP")
        row = find_row(fibermap, args.targetid)

        plotted = 0
        for band in BANDS:
            wave = get_hdu_data(hdul, f"{band}_WAVELENGTH")
            flux = get_hdu_data(hdul, f"{band}_FLUX")
            ivar = get_hdu_data(hdul, f"{band}_IVAR")
            mask = get_hdu_data(hdul, f"{band}_MASK")
            if wave is None or flux is None:
                continue
            y = flux[row]
            if mask is not None:
                y = y.copy()
                y[mask[row] != 0] = float("nan")
            if ivar is not None:
                y = y.copy()
                y[ivar[row] <= 0] = float("nan")
            plt.plot(wave, y, lw=0.7, label=band)
            plotted += 1
        if plotted == 0:
            raise SystemExit(
                f"No B/R/Z _WAVELENGTH and _FLUX HDUs in {args.path}. This script reads "
                "coadd/spectra files; frame-like files (cframe, sframe) and camera-combined "
                "(BRZ_*) files are not supported.")

    title = args.title or f"{args.path.name}"
    if args.targetid is not None:
        title += f" TARGETID={args.targetid}"
    if redshift is not None:
        title += f" z={redshift:.4f}"
        print(f"redshift: {redshift:.6f} from {redshift_source}")
    plt.title(title)
    plt.xlabel("Observed wavelength (Angstrom)")
    plt.ylabel(r"Flux (10$^{-17}$ erg s$^{-1}$ cm$^{-2}$ Angstrom$^{-1}$)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(args.output, dpi=160)
    plt.close()
    print(f"wrote {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
