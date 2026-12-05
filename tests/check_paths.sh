#!/bin/bash
# check_paths.sh — check that every concrete DESI path or public-data URL named
# in the skills exists on disk at NERSC. Uses `test -e` only: no reads, no
# directory walks. Run from anywhere on a NERSC node with desi group access.
#
# Checked:
#   - absolute paths under /global/cfs/cdirs/desi, /dvs_ro/cfs/cdirs/desi and
#     /global/common/software/desi
#   - https://data.desi.lbl.gov/public/... URLs, mapped to $DESI_ROOT/public
#   - release-relative paths, backticked or at the start of a code line (spectro/redux/..., survey/..., vac/...),
#     accepted if they exist under $DESI_ROOT or a public release root
#   - every product make_desi_urls.py can build without per-object arguments
# Skipped: anything with a placeholder ({x}, <x>, $VAR, *, RELEASE-style caps).
#
# -v lists every path checked. Exit status is the number of missing paths (0 = all present).

set -u
verbose=""; [ "${1:-}" = "-v" ] && verbose=1
here=$(cd "$(dirname "$0")/.." && pwd)
desi_root=${DESI_ROOT:-/global/cfs/cdirs/desi}
ro_root=/dvs_ro/cfs/cdirs/desi
if [ ! -d "$ro_root/public" ]; then
  echo "DESI data not visible at $ro_root (not at NERSC, or not in the desi group)"; exit 2
fi

list=$(mktemp "${TMPDIR:-/tmp}/desi_paths.XXXXXX") || exit 2
trap 'rm -f "$list"' EXIT

python3 - "$here/skills" <<'PY' > "$list"
import re, sys, pathlib
root = pathlib.Path(sys.argv[1])
abs_re = re.compile(r"(?:/global/cfs/cdirs/desi|/dvs_ro/cfs/cdirs/desi|/global/common/software/desi)[A-Za-z0-9._/+{}<>$*-]*")
url_re = re.compile(r"https://data\.desi\.lbl\.gov/public/[A-Za-z0-9._/+{}<>$*-]*")
prefix = r"(?:spectro/redux|survey/catalogs|vac|target/catalogs)/"
rel_re = re.compile(r"`(" + prefix + r"[^` ]*)`|^\s*(" + prefix + r"\S*)", re.M)
# Skip templates: {x}, <x>, $X, globs, and these placeholder words. Add new
# placeholder words here; anything else uppercase (README.txt, DARK1B) is checked.
PLACEHOLDERS = ("MOUNTAIN", "RELEASE", "SURVEY", "PROGRAM", "TRACER", "VERSION",
                "HPIXGROUP", "HEALPIX", "PIXGROUP", "UNIQPIX", "TILEID",
                "LASTNIGHT", "NIGHT", "EXPID", "PETAL", "YYYYMMDD")
bad = re.compile(r"[{}<>$*]|(?<![A-Za-z])(?:" + "|".join(PLACEHOLDERS) + r")(?![A-Za-z])")
seen = set()
for p in sorted(root.rglob("*")):
    if p.suffix not in (".md", ".py", ".sh", ".sbatch") or not p.is_file():
        continue
    text = p.read_text(errors="replace")
    found = [("abs", m.group(0)) for m in abs_re.finditer(text)]
    found += [("abs", "/dvs_ro/cfs/cdirs/desi/public/" + m.group(0).split("/public/", 1)[1]) for m in url_re.finditer(text)]
    found += [("rel", m.group(1) or m.group(2)) for m in rel_re.finditer(text)]
    for kind, path in found:
        path = path.rstrip(".,;:)")
        if bad.search(path) or (kind, path) in seen:
            continue
        seen.add((kind, path))
        print(kind, path, p.relative_to(root.parent))
PY

missing=0; checked=0
check() {  # check <path> <where-named>
  checked=$((checked+1))
  [ -n "$verbose" ] && echo "check $1"
  if test -e "$1"; then :; else echo "MISSING $1   ($2)"; missing=$((missing+1)); fi
}
while read -r kind path src; do
  if [ "$kind" = abs ]; then
    check "$path" "$src"
  else
    checked=$((checked+1)); ok=""
    [ -n "$verbose" ] && echo "check */$path"
    for base in "$ro_root" "$ro_root/public/dr1" "$ro_root/public/edr"; do
      test -e "$base/$path" && { ok=1; break; }
    done
    [ -n "$ok" ] || { echo "MISSING */$path   ($src)"; missing=$((missing+1)); }
  fi
done < "$list"

urls=$here/skills/desi-data-access/scripts/make_desi_urls.py
for rel in dr1 edr; do
  for prod in root zcatalog tile-zcatalog zcatalog-original lss mocks vac; do
    p=$(python3 "$urls" "$prod" --release $rel --nersc 2>/dev/null) || continue
    check "$p" "make_desi_urls.py $prod --release $rel"
  done
done

echo "checked $checked paths, $missing missing"
exit $missing
