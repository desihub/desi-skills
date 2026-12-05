#!/bin/bash
# smoke.sh — run every helper script once: --help, then on small real DESI
# files at NERSC with a small --max-rows. Light enough for a login node
# (each step reads a few thousand rows; well under 1 GB and a few seconds),
# but feel free to run it in an salloc. Needs numpy plus fitsio or astropy;
# the plot step also needs matplotlib.
#
# Without DESI data visible (not at NERSC) only the --help and pure-Python
# steps run. Exit status is the number of failed steps.

set -u
here=$(cd "$(dirname "$0")/.." && pwd)
S=$here/skills
out=$(mktemp -d "${TMPDIR:-/tmp}/desi-smoke.XXXXXX")
trap 'rm -rf "$out"' EXIT
fail=0; n=0

run() {  # run <label> <expect: ok|fail> <command...>
  local label=$1 expect=$2; shift 2
  n=$((n+1))
  if "$@" > "$out/log" 2>&1; then rc=0; else rc=$?; fi
  if { [ "$expect" = ok ] && [ $rc -eq 0 ]; } || { [ "$expect" = fail ] && [ $rc -ne 0 ]; }; then
    echo "ok    $label"
  else
    echo "FAIL  $label (exit $rc)"; sed 's/^/      /' "$out/log" | tail -15; fail=$((fail+1))
  fi
}

for f in "$S"/*/scripts/*.py; do
  run "--help $(basename "$f")" ok python3 "$f" --help
done
for f in "$S"/*/scripts/*.sh; do
  run "bash -n $(basename "$f")" ok bash -n "$f"
done

U=$S/desi-data-access/scripts/make_desi_urls.py
run "make_desi_urls zcatalog dr1" ok python3 "$U" zcatalog --release dr1
run "make_desi_urls healpix dr1" ok python3 "$U" healpix --release dr1 --healpix 31542
run "make_desi_urls rejects edr mocks" fail python3 "$U" mocks --release edr
run "make_desi_urls requires --release" fail python3 "$U" zcatalog
run "make_desi_urls edr healpix needs --survey" fail python3 "$U" healpix --release edr --healpix 10000
run "make_desi_urls edr healpix sv3" ok python3 "$U" healpix --release edr --survey sv3 --healpix 10000
run "make_desi_urls rejects edr --survey main" fail python3 "$U" healpix --release edr --survey main --healpix 10000
run "make_desi_urls rejects negative healpix" fail python3 "$U" healpix --release dr1 --healpix -1

R=/dvs_ro/cfs/cdirs/desi
if [ ! -d "$R/public/dr1" ]; then
  echo "DESI data not visible; skipped the data steps."
  echo "$n steps, $fail failed"; exit $fail
fi
IRON=$R/public/dr1/spectro/redux/iron
ZV1=$IRON/zcatalog/v1/zpix-sv2-backup.fits
LSS=$R/public/dr1/survey/catalogs/dr1/LSS/iron/LSScats/v1.5/BGS_BRIGHT-21.5_SGC_clustering.dat.fits
HP=$IRON/healpix/main/dark/315/31542
NEVIS=$R/spectro/redux/nevis/zcatalog/v2/sv2

Z=$S/desi-redshift-catalogs/scripts/inspect_zcatalog.py
run "inspect_zcatalog v1" ok python3 "$Z" "$ZV1" --max-rows 2000
run "inspect_zcatalog --columns-only" ok python3 "$Z" "$ZV1" --columns-only
run "inspect_zcatalog rejects non-table --hdu" fail python3 "$Z" "$ZV1" --hdu 0
run "inspect_zcatalog rejects --max-rows 0" fail python3 "$Z" "$ZV1" --max-rows 0
if [ -r "$NEVIS/ztile-sv2-dark-cumulative.fits" ]; then
  run "inspect_zcatalog v2 --extra" ok python3 "$Z" "$NEVIS/ztile-sv2-dark-cumulative.fits" \
      --extra "$NEVIS/ztile-sv2-dark-cumulative-extra.fits" --max-rows 2000
  run "inspect_zcatalog v2 rejects mismatched --extra" fail python3 "$Z" \
      "$NEVIS/ztile-sv2-dark-cumulative.fits" --extra "$NEVIS/ztile-sv2-bright-cumulative-extra.fits" --max-rows 2000
  run "inspect_zcatalog rejects an -extra file as the path" fail python3 "$Z" \
      "$NEVIS/ztile-sv2-dark-cumulative-extra.fits" --max-rows 2000
else
  echo "skip  inspect_zcatalog v2 (nevis not readable: internal data)"
fi
run "summarize_lss_catalog" ok python3 "$S/desi-large-scale-structure/scripts/summarize_lss_catalog.py" "$LSS" --max-rows 2000
run "summarize_lss_catalog full (Z_not4clus)" ok python3 "$S/desi-large-scale-structure/scripts/summarize_lss_catalog.py" \
    "$R/public/dr1/survey/catalogs/dr1/LSS/iron/LSScats/v1.5/LRG_full_HPmapcut.dat.fits" --max-rows 2000
run "inspect_targets (zcatalog)" ok python3 "$S/desi-targeting-photometry/scripts/inspect_targets.py" "$ZV1" --max-rows 2000
TID=$(python3 -c "
import sys
try:
    import fitsio; print(fitsio.read(sys.argv[1], 'REDSHIFTS', columns=['TARGETID'], rows=[0])['TARGETID'][0])
except ImportError:
    from astropy.io import fits; print(fits.getdata(sys.argv[1], 'REDSHIFTS')['TARGETID'][0])
" "$HP/redrock-main-dark-31542.fits")
run "plot_spectrum" ok python3 "$S/desi-spectra-analysis/scripts/plot_spectrum.py" "$HP/coadd-main-dark-31542.fits" \
    --redrock "$HP/redrock-main-dark-31542.fits" --targetid "$TID" --output "$out/spec.png"
run "plot_spectrum wrote a PNG" ok test -s "$out/spec.png"
run "plot_spectrum rejects a frame-like file" fail python3 "$S/desi-spectra-analysis/scripts/plot_spectrum.py" \
    "$IRON/exposures/20210510/00087920/cframe-b0-00087920.fits.gz" --output "$out/cframe.png"

echo "$n steps, $fail failed"
exit $fail
