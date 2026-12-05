#!/usr/bin/env python3
"""Print a compact summary of a DESI LSS FITS catalog (clustering, full or random).

Reads the header first and then only the columns it summarizes (redshift,
weights, PHOTSYS/NTILE/ZWARN/SPECTYPE) from the first --max-rows rows (default
1,000,000; --all for every row), with fitsio if installed or memory-mapped
astropy otherwise. Clustering catalogs carry Z; full catalogs carry Z_not4clus, with NaN or a
sentinel (e.g. 999999 for QSO) for targets without a redshift; those are
excluded from the statistics and counted.
"""

import argparse
from pathlib import Path

import numpy as np

PREFERRED_HDUS = ("LSS",)
DEFAULT_MAX_ROWS = 1_000_000


def positive_int(text):
    """argparse type: an integer >= 1."""
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError(f"must be >= 1, got {value}")
    return value


class FitsTable:
    """Minimal column reader: fitsio if available, else astropy memmap."""

    def __init__(self, path, hdu=None, preferred=PREFERRED_HDUS):
        self.path = str(path)
        try:
            import fitsio

            self._fits = fitsio.FITS(self.path)
            self.backend = "fitsio"
            tables = [
                (i, h.get_extname().upper()) for i, h in enumerate(self._fits)
                if h.get_exttype() in ("BINARY_TBL", "ASCII_TBL")
            ]
        except ImportError:
            try:
                from astropy.io import fits
            except ImportError as exc:
                raise SystemExit("fitsio or astropy is required: pip install fitsio") from exc
            self._fits = fits.open(self.path, memmap=True)
            self.backend = "astropy"
            tables = [
                (i, (h.name or "").upper()) for i, h in enumerate(self._fits)
                if isinstance(h, (fits.BinTableHDU, fits.TableHDU))
            ]
        if not tables:
            raise SystemExit(f"no table HDU in {self.path}")
        self.ext = self._resolve(hdu, tables, preferred)
        self.extname = dict(tables).get(self.ext, "")
        if self.backend == "fitsio":
            self._hdu = self._fits[self.ext]
            self.colnames = self._hdu.get_colnames()
            self.nrows = self._hdu.get_nrows()
        else:
            self._hdu = self._fits[self.ext]
            self.colnames = list(self._hdu.columns.names)
            self.nrows = self._hdu.header.get("NAXIS2", 0)

    @staticmethod
    def _resolve(hdu, tables, preferred):
        if hdu is not None:
            if str(hdu).isdigit():
                if int(hdu) not in dict(tables):
                    raise SystemExit(f"HDU {hdu} is not a table HDU; table HDUs: {[i for i, _ in tables]}")
                return int(hdu)
            for i, name in tables:
                if name == str(hdu).upper():
                    return i
            raise SystemExit(f"HDU {hdu!r} not found; table HDUs: {[n or i for i, n in tables]}")
        for want in preferred:
            for i, name in tables:
                if name == want:
                    return i
        return tables[0][0]

    def _astropy_rows(self, n):
        """Return the first n rows as an astropy FITS_rec, reading only their bytes.

        astropy's hdu.data reads the whole table even with memmap=True (22 GB
        for zall-pix-iron.fits), so read the rows' raw bytes and parse them in
        memory. Compressed files, tables with a heap (variable-length columns)
        and full reads use hdu.data.
        """
        import io

        from astropy.io import fits

        hdr = self._hdu.header
        if (n >= self.nrows or hdr.get("PCOUNT", 0)
                or self.path.lower().endswith((".gz", ".fz", ".bz2", ".zip"))):
            return self._hdu.data[:n]
        with open(self.path, "rb") as fh:
            fh.seek(self._fits.fileinfo(self.ext)["datLoc"])
            raw = fh.read(n * hdr["NAXIS1"])
        raw += b"\0" * (-len(raw) % 2880)
        sub = hdr.copy()
        sub["NAXIS2"] = n
        blob = fits.PrimaryHDU().header.tostring() + sub.tostring()
        return fits.open(io.BytesIO(blob.encode("ascii") + raw))[1].data

    def read(self, columns, nrows):
        """Return {column: ndarray} for the first nrows rows."""
        columns = [c for c in columns if c in self.colnames]
        if not columns:
            return {}
        n = min(nrows, self.nrows)
        if self.backend == "fitsio":
            data = self._hdu.read(columns=columns, rows=np.arange(n))
            out = {c: data[c] for c in columns}
        else:
            data = self._astropy_rows(n)
            out = {c: np.asarray(data[c]) for c in columns}
        for c, v in out.items():
            if v.dtype.kind in "SU":
                out[c] = np.char.strip(v.astype(str))
        return out


def counts(values, limit=12):
    """Return the most common values as (value, count) pairs."""
    uniq, cnt = np.unique(values, return_counts=True)
    order = np.argsort(cnt)[::-1][:limit]
    return [(uniq[i], int(cnt[i])) for i in order]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("path", type=Path)
    parser.add_argument("--hdu", help="HDU number or name (default: LSS, else the first table)")
    parser.add_argument("--max-rows", type=positive_int, default=DEFAULT_MAX_ROWS,
                        help=f"Read at most this many rows (default {DEFAULT_MAX_ROWS:,})")
    parser.add_argument("--all", action="store_true", help="Read every row")
    args = parser.parse_args(argv)

    table = FitsTable(args.path, args.hdu)
    nread = table.nrows if args.all else min(args.max_rows, table.nrows)
    print(f"path: {args.path}")
    print(f"hdu: {table.ext} {table.extname}   reader: {table.backend}")
    print(f"rows: {table.nrows:,}")
    print(f"columns: {', '.join(table.colnames)}")
    if nread < table.nrows:
        print(f"NOTE: statistics below use the first {nread:,} of {table.nrows:,} rows. Use --all for every row.")

    zcols = [c for c in ("Z", "Z_not4clus") if c in table.colnames]
    wanted = zcols + ["PHOTSYS", "NTILE", "ZWARN", "SPECTYPE"] + \
        [c for c in table.colnames if c.upper().startswith("WEIGHT")]
    d = table.read(wanted, nread)
    bad = [c for c, v in d.items() if v.dtype.kind == "f" and v.ndim == 1 and not np.all(np.isfinite(v))]
    if bad:
        print(f"Warning: non-finite values in: {', '.join(bad)}")

    for col in ("PHOTSYS", "NTILE", "ZWARN", "SPECTYPE"):
        if col in d:
            label = col + (" (pre-clustering catalogs; usually absent from clustering files)" if col == "ZWARN" else "")
            print(f"{label}:")
            for value, count in counts(d[col]):
                print(f"  {value}: {count:,}")
    for zc in zcols:
        z = d[zc].astype(float)
        # Unobserved targets in full catalogs are NaN (most tracers) or a
        # sentinel such as 999999 (QSO); no real redshift is above 99.
        nonfinite = int((~np.isfinite(z)).sum())
        sentinel = int((np.isfinite(z) & (z > 99)).sum())
        z = z[np.isfinite(z) & (z <= 99)]
        note = " (full catalog: before the clustering cuts)" if zc == "Z_not4clus" else ""
        if len(z):
            print(f"{zc}: min={z.min():.4f}, median={np.median(z):.4f}, max={z.max():.4f}{note}")
        else:
            print(f"{zc}: no valid redshifts{note}")
        if nonfinite or sentinel:
            print(f"  excluded: {nonfinite:,} NaN/inf and {sentinel:,} sentinel (> 99) values, "
                  "i.e. targets with no redshift")

    weights = [c for c in d if c.upper().startswith("WEIGHT") and d[c].ndim == 1]
    if weights:
        print("weight columns (min / mean / max / n_zero / n_nonfinite):")
        for c in weights:
            w = d[c].astype(float)
            ok = np.isfinite(w)
            if ok.any():
                print(f"  {c}: {w[ok].min():.4f} / {w[ok].mean():.4f} / {w[ok].max():.4f} / "
                      f"zeros={int((w == 0).sum())} / nonfinite={int((~ok).sum())}")
            else:
                print(f"  {c}: all non-finite")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
