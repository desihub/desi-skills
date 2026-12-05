#!/usr/bin/env python3
"""Inspect DESI target-bit columns in a FITS catalog.

Reads only the target-bit columns plus SURVEY/PROGRAM, from the first
--max-rows rows (default 1,000,000; --all for every row), with fitsio if
installed or memory-mapped astropy otherwise. Bit names come from desitarget
if it is importable; otherwise raw bit numbers are reported.
"""

import argparse
from pathlib import Path

import numpy as np

PREFERRED_HDUS = ("TARGETS", "ZCATALOG", "FIBERMAP")

TARGET_COLUMNS = [
    "DESI_TARGET",
    "BGS_TARGET",
    "MWS_TARGET",
    "SCND_TARGET",
    "SV1_DESI_TARGET",
    "SV1_BGS_TARGET",
    "SV1_MWS_TARGET",
    "SV1_SCND_TARGET",
    "SV2_DESI_TARGET",
    "SV2_BGS_TARGET",
    "SV2_MWS_TARGET",
    "SV2_SCND_TARGET",
    "SV3_DESI_TARGET",
    "SV3_BGS_TARGET",
    "SV3_MWS_TARGET",
    "SV3_SCND_TARGET",
]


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


def load_target_masks():
    """Return available desitarget masks keyed by target column name."""
    masks = {}
    module_specs = [
        ("desitarget.targetmask", ""),
        ("desitarget.sv1.sv1_targetmask", "SV1_"),
        ("desitarget.sv2.sv2_targetmask", "SV2_"),
        ("desitarget.sv3.sv3_targetmask", "SV3_"),
    ]
    for module_name, prefix in module_specs:
        try:
            module = __import__(module_name, fromlist=["dummy"])
        except ImportError:
            continue
        for column, name in [
            (f"{prefix}DESI_TARGET", "desi_mask"),
            (f"{prefix}BGS_TARGET", "bgs_mask"),
            (f"{prefix}MWS_TARGET", "mws_mask"),
            (f"{prefix}SCND_TARGET", "scnd_mask"),
        ]:
            if hasattr(module, name):
                masks[column] = getattr(module, name)
    return masks


def counts(values, limit=12):
    """Return the most common values as (value, count) pairs."""
    uniq, cnt = np.unique(values, return_counts=True)
    order = np.argsort(cnt)[::-1][:limit]
    return [(uniq[i], int(cnt[i])) for i in order]


def mask_names(mask):
    names = getattr(mask, "names", None)
    return list(names() if callable(names) else names or [])


def print_target_column(name, values, mask, limit=15):
    """Print per-bit counts for one target column with vectorized numpy."""
    values = values.astype(np.int64)
    nonzero = int(np.count_nonzero(values))
    print(f"{name}: nonzero rows {nonzero:,} / {len(values):,}")
    if not nonzero:
        return
    if mask is not None and mask_names(mask):
        bits = [(b, int(np.count_nonzero(values & np.int64(mask[b])))) for b in mask_names(mask)]
        label = "target bits (desitarget names)"
    else:
        bits = [(f"bit {i}", int(np.count_nonzero(values & (np.int64(1) << i)))) for i in range(63)]
        label = "set bits (desitarget not importable; raw bit numbers)"
    bits = sorted((b for b in bits if b[1]), key=lambda b: -b[1])[:limit]
    print(f"  {label}:")
    for b, c in bits:
        print(f"    {b}: {c:,}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("path", type=Path)
    parser.add_argument("--hdu", help="HDU number or name (default: TARGETS/ZCATALOG/FIBERMAP, else the first table)")
    parser.add_argument("--max-rows", type=positive_int, default=DEFAULT_MAX_ROWS,
                        help=f"Read at most this many rows (default {DEFAULT_MAX_ROWS:,})")
    parser.add_argument("--all", action="store_true", help="Read every row")
    args = parser.parse_args(argv)

    table = FitsTable(args.path, args.hdu)
    nread = table.nrows if args.all else min(args.max_rows, table.nrows)
    present = [c for c in TARGET_COLUMNS if c in table.colnames]
    print(f"path: {args.path}")
    print(f"hdu: {table.ext} {table.extname}   reader: {table.backend}")
    print(f"rows: {table.nrows:,}")
    print(f"target bit columns: {', '.join(present) or '(none)'}")
    if nread < table.nrows:
        print(f"NOTE: counts below use the first {nread:,} of {table.nrows:,} rows. Use --all for every row.")

    d = table.read(present + ["SURVEY", "PROGRAM"], nread)
    for col in ("SURVEY", "PROGRAM"):
        if col in d:
            print(f"{col}:")
            for value, count in counts(d[col]):
                print(f"  {value}: {count:,}")
    masks = load_target_masks()
    for col in present:
        print_target_column(col, d[col], masks.get(col))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
