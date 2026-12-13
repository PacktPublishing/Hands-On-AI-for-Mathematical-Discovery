#!/bin/bash
#SBATCH --job-name=ch6-run
#SBATCH --partition=std
#SBATCH --cpus-per-task=16
#SBATCH --mem=32G
#SBATCH --time=02:00:00
#SBATCH --output=ch6-run-%j.out

# Every measurement of Chapter 6 in one job on one CPU node: tests,
# the solver timings, the cross-entropy rates, and the census of all
# trees with 17 to N_MAX vertices, one process per core. Run
# tools/get-drat-trim.sh once before you submit.
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
export PYTHONNOUSERSITE=1  # ignore packages in ~/.local
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1  # one core each
export PATH="$PWD/tools:$PATH"  # drat-trim
RUN=${RUN:-runs/$(date +%F)-$(hostname -s)}
TASKS=${SLURM_CPUS_PER_TASK:-16}
N_MAX=${N_MAX:-30}
mkdir -p "$RUN"

python -c "import json; from expkit.provenance import environment;\
print(json.dumps(environment(), indent=1))" > "$RUN/env.json"
python -m unittest discover -s tests 2>&1 | tail -3 \
  > "$RUN/tests.txt"
python examples/schur_demo.py > "$RUN/schur.txt"
python examples/cem_rates.py > "$RUN/cem-rates.txt"
python examples/walk_cost.py > "$RUN/walk-cost.txt"
for N in $(seq 17 "$N_MAX"); do
  pids=()
  for T in $(seq 0 $((TASKS - 1))); do
    python -m cx.census configs/trees.json --n "$N" \
      --out "$RUN/census" --task "$T" --tasks "$TASKS" > /dev/null &
    pids+=($!)
  done
  for p in "${pids[@]}"; do wait "$p"; done
  python -m cx.census configs/trees.json --n "$N" \
    --out "$RUN/census" --merge >> "$RUN/census-log.txt"
done
python examples/census_table.py "$RUN/census" \
  > "$RUN/census-table.txt"
cat "$RUN"/tests.txt "$RUN"/schur.txt "$RUN"/cem-rates.txt \
  "$RUN"/walk-cost.txt "$RUN"/census-table.txt
