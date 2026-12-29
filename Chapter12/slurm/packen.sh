#!/bin/bash
# Pack the results, then delete everything large.
set -euo pipefail
ROOT=$HOME/ch12
cd "$ROOT/repo/Chapter12"
if squeue -h -u "$USER" -o "%j" | grep -qE "^ch12-(check|detective)$"; then
  echo "Ein Lauf ist noch aktiv."; exit 1
fi
tar czf "$HOME/ch12-runs.tar.gz" runs logs ch12-*.out
tar tzf "$HOME/ch12-runs.tar.gz" > /dev/null
rm -rf "$ROOT/env" "$ROOT/gpu" "$ROOT/hf" "$ROOT/pkgs" \
  "$ROOT/cache" "$ROOT/data"
ls -lh "$HOME/ch12-runs.tar.gz"
du -sh "$ROOT"
grep -h "PASS\|FAIL" runs/cluster/check.txt || echo "check.txt fehlt"
echo "FERTIG: alles Grosse ist weg, die Ergebnisse liegen in ~/ch12-runs.tar.gz"
