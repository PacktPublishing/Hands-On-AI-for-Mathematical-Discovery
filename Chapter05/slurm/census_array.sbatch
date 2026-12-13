#!/bin/bash
#SBATCH --job-name=ch5-census
#SBATCH --partition=std
#SBATCH --array=0-7
#SBATCH --cpus-per-task=16
#SBATCH --mem=16G
#SBATCH --time=04:00:00
#SBATCH --output=ch5-census-%A_%a.out

# One census, eight tasks: task i takes every eighth shard. Submit
# again after an interruption; finished shards are not recomputed.
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
export PYTHONNOUSERSITE=1  # ignore packages in ~/.local
export NUMBA_NUM_THREADS=$SLURM_CPUS_PER_TASK
python -m basins.experiment configs/3x-1.json --target parallel \
  --end ${END:-1000000000000} --out ${OUT:-runs/census} \
  --task $SLURM_ARRAY_TASK_ID --tasks $SLURM_ARRAY_TASK_COUNT
