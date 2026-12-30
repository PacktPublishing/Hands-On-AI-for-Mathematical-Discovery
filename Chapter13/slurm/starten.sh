#!/bin/bash
# Submit the live run and the cleanup after it.
set -euo pipefail
ROOT=$HOME/ch13
[ -x "$ROOT/gpu/bin/vllm" ] || { echo "Erst holen.sh ausfuehren."; exit 1; }
cd "$ROOT/repo/Chapter13"
ONE=$(sbatch --parsable slurm/ch13_live.sbatch)
sbatch --dependency=afterok:"$ONE" --kill-on-invalid-dep=yes \
  --partition=std \
  --job-name=ch13-packen --time=00:30:00 \
  --output="$HOME/ch13-packen.out" \
  --wrap "sleep 60; bash $ROOT/repo/Chapter13/slurm/packen.sh"
echo "FERTIG: Lauf $ONE ist abgeschickt, das Aufraeumen folgt"
