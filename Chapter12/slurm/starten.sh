#!/bin/bash
# Submit both runs and the cleanup after them.
set -euo pipefail
ROOT=$HOME/ch12
[ -x "$ROOT/gpu/bin/vllm" ] || { echo "Erst holen.sh ausfuehren."; exit 1; }
cd "$ROOT/repo/Chapter12"
ONE=$(sbatch --parsable slurm/ch12_check.sbatch)
TWO=$(sbatch --parsable slurm/ch12_detective.sbatch)
sbatch --dependency=afterok:"$ONE":"$TWO" --kill-on-invalid-dep=yes \
  --partition=std \
  --job-name=ch12-packen --time=00:30:00 \
  --output="$HOME/ch12-packen.out" \
  --wrap "sleep 60; bash $ROOT/repo/Chapter12/slurm/packen.sh"
echo "FERTIG: Laeufe $ONE und $TWO sind abgeschickt, das Aufraeumen folgt"
