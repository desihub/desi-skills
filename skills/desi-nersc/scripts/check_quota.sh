#!/bin/bash
# check_quota.sh — show HOME/PSCRATCH quotas and CFS project quotas for your groups.
# Run BEFORE a large write: quota errors come back as cryptic write failures.
# Read-only and fast: no recursive directory walks (du/find) over CFS.
# Run on a login node: NERSC's myquota does not work on compute nodes.

set -u

case "$(hostname)" in
  nid*) echo "Note: on a compute node; myquota needs a login node. Showing what works here."; on_compute=1 ;;
  *)    on_compute=0 ;;
esac

echo "=== myquota (HOME, PSCRATCH) ==="
if [ "$on_compute" -eq 1 ]; then
  echo "  skipped (run on a login node)"
elif command -v myquota >/dev/null 2>&1; then
  myquota 2>&1 || echo "  myquota failed"
else
  echo "  myquota not on PATH (are you on a Perlmutter login node?)"
fi

echo
echo "=== CFS project quotas (groups you belong to) ==="
shown=0
if command -v prjquota >/dev/null 2>&1; then
  for g in $(id -Gn); do
    [ -d "/global/cfs/cdirs/$g" ] || continue
    if out=$(prjquota "$g" 2>/dev/null) && [ -n "$out" ]; then
      echo "--- $g ---"
      echo "$out" | sed 's/^/  /'
      shown=$((shown+1))
    fi
  done
fi
[ $shown -eq 0 ] && echo "  (none reported; try \`prjquota <project>\` on a login node)"

echo
echo "Tip: inode limits, not bytes, are often what runs out (pip/conda caches, many small"
echo "     outputs). Watch the inode columns above."
