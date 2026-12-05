#!/usr/bin/env python3
"""Print a compact summary of a DESI zcatalog FITS table (v1 or v2 format).

Reads the header first and then only the columns it needs, from the first
--max-rows rows (default 1,000,000; --all reads every row). It uses fitsio if
installed and otherwise falls back to memory-mapped astropy, so even the
multi-GB zall files stay cheap to inspect.

v1 catalogs (iron/DR1, loa/DR2, fuji/EDR) carry Z/ZWARN/DELTACHI2. v2
catalogs (currently only nevis, the in-progress DR3 production, and matterhorn)
add Z_BEST, Z_CONF and GOOD_SPEC, plus per-tracer GOOD_Z_* flags in a
row-matched -extra file (pass it with --extra).
"""

import argparse
from pathlib import Path

import numpy as np

PREFERRED_HDUS = ("ZCATALOG", "ZCATALOG_EXTRA", "ZCAT")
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


def numeric_summary(name, values, precision=4):
    finite = values[np.isfinite(values)]
    if len(finite) == 0:
        print(f"{name}: all values are non-finite")
        return
    print(
        f"{name}: min={finite.min():.{precision}f}, median={float(np.median(finite)):.{precision}f}, "
        f"max={finite.max():.{precision}f}"
    )


def frac(n, d):
    return f"{n:,} ({n / d:.3%})" if d else f"{n:,}"


def print_columns(columns, width=80):
    lines, line = [], []
    for c in columns:
        if line and sum(len(x) + 2 for x in line) + len(c) > width:
            lines.append("  " + ", ".join(line))
            line = []
        line.append(c)
    if line:
        lines.append("  " + ", ".join(line))
    print("columns:\n" + "\n".join(lines))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0], epilog=__doc__.split("\n", 1)[1],
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("path", type=Path)
    parser.add_argument("--hdu", help="HDU number or name (default: ZCATALOG, else the first table)")
    parser.add_argument("--extra", type=Path, help="v2 only: the matching -extra file, for GOOD_Z_* flags")
    parser.add_argument("--max-rows", type=positive_int, default=DEFAULT_MAX_ROWS,
                        help=f"Read at most this many rows (default {DEFAULT_MAX_ROWS:,})")
    parser.add_argument("--all", action="store_true", help="Read every row (can be slow and memory-hungry)")
    parser.add_argument("--columns-only", action="store_true", help="Print the header summary and stop")
    args = parser.parse_args(argv)

    table = FitsTable(args.path, args.hdu)
    if table.extname == "ZCATALOG_EXTRA" or any(c.startswith("GOOD_Z_") for c in table.colnames):
        raise SystemExit(f"{args.path} is a v2 -extra file. Pass the main catalog as the path "
                         "and this file with --extra.")
    v2 = "Z_BEST" in table.colnames or "Z_CONF" in table.colnames
    nread = table.nrows if args.all else min(args.max_rows, table.nrows)
    print(f"path: {args.path}")
    print(f"hdu: {table.ext} {table.extname}   reader: {table.backend}")
    print(f"rows: {table.nrows:,}   format: {'v2' if v2 else 'v1'}")
    print_columns(table.colnames)
    if args.columns_only:
        return 0
    if nread < table.nrows:
        print(f"NOTE: statistics below use the first {nread:,} of {table.nrows:,} rows "
              "(file order, not a random sample). Use --all for every row.")

    z, zwarn, dchi2, spectype = ("Z_BEST", "ZWARN_BEST", "DELTACHI2_BEST", "SPECTYPE_BEST") if v2 else \
                                ("Z", "ZWARN", "DELTACHI2", "SPECTYPE")
    wanted = [z, zwarn, dchi2, spectype, "SURVEY", "PROGRAM", "OBJTYPE", "ZCAT_PRIMARY",
              "Z_CONF", "GOOD_SPEC", "TARGETID"]
    d = table.read(wanted, nread)
    n = nread

    if z in d:
        numeric_summary(z, d[z].astype(float))
    for col in ("SURVEY", "PROGRAM", spectype, "OBJTYPE"):
        if col in d:
            print(f"{col}:")
            for value, count in counts(d[col]):
                print(f"  {value}: {count:,}")
    if zwarn in d:
        print(f"{zwarn} == 0: {frac(int(np.count_nonzero(d[zwarn] == 0)), n)}")
    if dchi2 in d:
        numeric_summary(dchi2, d[dchi2].astype(float), precision=1)
    if "ZCAT_PRIMARY" in d:
        prim = d["ZCAT_PRIMARY"].astype(bool)
        print(f"ZCAT_PRIMARY: {frac(int(prim.sum()), n)}")
        if zwarn in d:
            print(f"ZCAT_PRIMARY & {zwarn}==0: {frac(int((prim & (d[zwarn] == 0)).sum()), n)}")

    if v2:
        if "Z_CONF" in d:
            print("Z_CONF (0=none, 1=low: ZWARN_BEST==0 but not LSS quality, 3=high: LSS-like cuts):")
            for value, count in sorted(counts(d["Z_CONF"], limit=10)):
                print(f"  {value}: {frac(count, n)}")
        if "GOOD_SPEC" in d:
            print(f"GOOD_SPEC: {frac(int(d['GOOD_SPEC'].astype(bool).sum()), n)}")
        if args.extra:
            extra = FitsTable(args.extra)
            if extra.nrows != table.nrows:
                raise SystemExit(f"--extra has {extra.nrows:,} rows but the catalog has {table.nrows:,}")
            good_cols = [c for c in extra.colnames if c.startswith("GOOD_Z_")]
            e = extra.read(good_cols + ["TARGETID"], nread)
            if "TARGETID" in d and "TARGETID" in e and not np.array_equal(d["TARGETID"], e["TARGETID"]):
                raise SystemExit("--extra TARGETIDs do not match row by row; wrong file?")
            print("per-tracer GOOD_Z_* flags (from --extra; fraction of ALL rows, not of each tracer):")
            for c in good_cols:
                print(f"  {c}: {frac(int(e[c].astype(bool).sum()), n)}")
        else:
            print("Hint: pass --extra <...-extra.fits> to count the per-tracer GOOD_Z_* flags.")
    else:
        print("v1 catalog: no Z_CONF/GOOD_Z_* flags. For tracer work apply the per-tracer "
              "success cuts (see the desi-galaxy-samples and desi-qso skills); "
              "ZWARN==0 alone is only a baseline.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
