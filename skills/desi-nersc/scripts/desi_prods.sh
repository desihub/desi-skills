#!/bin/bash
# desi_prods.sh — list DESI spectroscopic productions at NERSC, how each is
# released, and which zcatalog format versions it has.
#
# Discovers productions instead of using a fixed list: a directory under
# $DESI_SPECTRO_REDUX counts as an official production if it is owned by the
# 'desi' account and has a zcatalog/ directory. Personal and test directories
# are skipped (use --all to include them). Read-only, one
# directory level at a time, no recursive walks.
#
# Release status comes from the filesystem:
#   public DRn    symlink into public/<drN>, and public/<drN> is world-readable
#   internal DRn  symlink into public/<drN>, but readable only by the desi group
#   in progress   the production now being processed for the next release;
#                 named in CURRENT below, because the filesystem cannot tell it
#                 apart from older unreleased productions
#   unreleased    any other real directory: older or test productions that
#                 were never released (e.g. jura); not for new science.
#                 Known ones get a short label from NOTE below.

set -u
# Update when the in-progress production changes (checked 2026-12-03).
CURRENT=nevis
# Known unreleased productions and what they are.
declare -A NOTE=([matterhorn]="DR3 practice" [jura]="old" [kibo]="superseded by loa")
owner=desi
[ "${1:-}" = "--all" ] && owner=""
# Read through the read-only mount unless DESI_ROOT is set (desi_environment.sh
# sets it to /global/cfs/cdirs/desi; listings are the same either way).
desi_root=${DESI_ROOT:-/dvs_ro/cfs/cdirs/desi}
redux=${DESI_SPECTRO_REDUX:-$desi_root/spectro/redux}

if [ ! -d "$redux" ]; then
  echo "DESI redux dir not visible: $redux"
  echo "Are you in the desi group? (id -Gn)"
  exit 1
fi

printf "%-12s %-14s %-11s %s\n" PRODUCTION STATUS MODIFIED "ZCATALOG VERSIONS"
for d in $(ls -1dt "$redux"/*/ 2>/dev/null); do
  d=${d%/}
  name=$(basename "$d")
  [ -d "$d/zcatalog" ] || continue
  if [ -n "$owner" ] && [ "$(stat -L -c %U "$d" 2>/dev/null)" != "$owner" ]; then continue; fi
  if [ "$name" = "$CURRENT" ]; then status="in progress"; else status=${NOTE[$name]:-unreleased}; fi
  link=$(readlink "$d" 2>/dev/null)
  if [ -n "$link" ]; then
    rel=$(echo "$link" | sed -n 's#.*public/\([a-z]*[0-9]*\)/.*#\1#p')
    if [ -n "$rel" ]; then
      perms=$(stat -L -c %A "$desi_root/public/$rel" 2>/dev/null)
      if [ "${perms:7:1}" = "r" ]; then status="public ${rel^^}"; else status="internal ${rel^^}"; fi
    else
      status="-> $link"
    fi
  fi
  mtime=$(stat -L -c %y "$d" 2>/dev/null | cut -d' ' -f1)
  versions=$(ls -1 "$d/zcatalog" 2>/dev/null | grep -E '^v[0-9]' | tr '\n' ' ')
  if [ -z "$versions" ] && ls "$d/zcatalog"/zall-*.fits >/dev/null 2>&1; then
    versions="(flat, no version dir)"
  fi
  # A released production can still carry a note (e.g. kibo: superseded).
  [ -n "$link" ] && [ -n "${NOTE[$name]:-}" ] && versions="$versions  [${NOTE[$name]}]"
  printf "%-12s %-14s %-11s %s\n" "$name" "$status" "${mtime:-?}" "$versions"
done

echo
echo "Notes:"
echo "  - Only v2 zcatalogs have Z_BEST/Z_CONF/GOOD_SPEC and GOOD_Z_*; v1 do not."
echo "  - Publish only from released productions. $CURRENT is in progress; matterhorn is a DR3"
echo "    practice run for developing analyses (not for publication); jura is old;"
echo "    kibo is superseded by loa (use loa)."
echo "  - v2-YYYYMMDD directories are dated snapshots; use plain v2 unless asked."
echo "  - The nightly pipeline ('daily') has no zcatalog/ and is not listed."
echo
echo "Public releases under $desi_root/public:"
for r in $(ls "$desi_root/public" 2>/dev/null | grep -E '^(edr|dr[0-9]+)$'); do
  [ -d "$desi_root/public/$r" ] || continue
  perms=$(stat -L -c %A "$desi_root/public/$r" 2>/dev/null)
  [ "${perms:7:1}" = "r" ] && vis="public" || vis="collaboration-only for now"
  printf "  %-6s %s\n" "$r" "$vis"
done

echo
echo "Current shell SPECPROD: ${SPECPROD:-(unset)}"
if [ -n "${SPECPROD:-}" ] && [ ! -d "$redux/$SPECPROD" ]; then
  echo "  WARNING: $redux/$SPECPROD does not exist."
fi
