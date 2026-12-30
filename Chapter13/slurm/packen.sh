#!/bin/bash
# Pack the results, then delete everything large.
set -euo pipefail
ROOT=$HOME/ch13
cd "$ROOT/repo/Chapter13"
if squeue -h -u "$USER" -o "%j" | grep -qE "^ch13-live$"; then
  echo "Der Lauf ist noch aktiv."; exit 1
fi
tar czf "$HOME/ch13-runs.tar.gz" runs logs ch13-*.out
tar tzf "$HOME/ch13-runs.tar.gz" > /dev/null
rm -rf "$ROOT/env" "$ROOT/gpu" "$ROOT/hf" "$ROOT/pkgs" \
  "$ROOT/cache" "$ROOT/repo/Chapter13/data"
ls -lh "$HOME/ch13-runs.tar.gz"
du -sh "$ROOT"
cat runs/cluster/replay.txt 2>/dev/null || echo "replay.txt fehlt"
echo "FERTIG: alles Grosse ist weg, die Ergebnisse liegen in ~/ch13-runs.tar.gz"
