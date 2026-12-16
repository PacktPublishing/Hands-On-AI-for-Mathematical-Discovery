#!/bin/bash
#SBATCH --job-name=ch7-run
#SBATCH --partition=std
#SBATCH --cpus-per-task=2
#SBATCH --mem=16G
#SBATCH --time=01:00:00
#SBATCH --output=ch7-run-%j.out

# Every CPU computation of Chapter 7 in one job: tests, the tree
# tables, the envelope, the miner and its test, the regressions, the
# sequences (run tools/get-oeis.sh first for the OEIS lookups), and
# the genetic program. The language model runs in ch7_llm.sbatch.
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
export PYTHONNOUSERSITE=1  # ignore packages in ~/.local
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
RUN=${RUN:-runs/$(date +%F)-$(hostname -s)}
mkdir -p "$RUN"

python -c "import json; from expkit.provenance import environment;\
print(json.dumps(environment(), indent=1))" > "$RUN/env.json"
python -m unittest discover -s tests 2>&1 | tail -3 > "$RUN/tests.txt"
python examples/envelope_demo.py > "$RUN/envelope.txt"
python examples/mine_demo.py > "$RUN/mine.txt"
python examples/mine_test.py "$RUN/mined.jsonl" > "$RUN/mine-test.txt"
python examples/broom_relation.py > "$RUN/broom-relation.txt"
python examples/power_law.py > "$RUN/power-law.txt"
python examples/sequences.py > "$RUN/sequences.txt"
python examples/gp_demo.py > "$RUN/gp.txt"
for f in tests envelope mine mine-test broom-relation power-law \
         sequences gp; do
  echo "== $f"; cat "$RUN/$f.txt"
done
