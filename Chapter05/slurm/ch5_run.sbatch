#!/bin/bash
#SBATCH --job-name=ch5-run
#SBATCH --partition=gpu
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=16
#SBATCH --mem=64G
#SBATCH --time=02:00:00
#SBATCH --output=ch5-run-%j.out

# Every measurement of Chapter 5 in one job on one GPU node: tests,
# profile, benchmark, and the census on CPU and GPU. Activate an
# environment with requirements-gpu.txt before you submit.
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
export PYTHONNOUSERSITE=1  # ignore packages in ~/.local
RUN=${RUN:-runs/$(date +%F)-$(hostname -s)}
mkdir -p "$RUN"
export NUMBA_NUM_THREADS=$SLURM_CPUS_PER_TASK

python -c "import json; from expkit.provenance import environment;\
print(json.dumps(environment(), indent=1))" > "$RUN/env.json"
python -m unittest discover -s tests 2>&1 | tail -3 \
  > "$RUN/tests.txt"
python examples/profile_reference.py > "$RUN/profile.txt"
python examples/bench.py --json "$RUN/bench.json" > "$RUN/bench.txt"
for END in 10000000000 100000000000; do
  for TARGET in parallel gpu; do
    python -m basins.experiment configs/3x-1.json --end $END \
      --target $TARGET --shard 268435456 --out "$RUN/$TARGET" \
      --merge > "$RUN/census-$END-$TARGET.txt"
  done
done
python - "$RUN" > "$RUN/census-times.txt" <<'PY'
import json, sys
from pathlib import Path
for path in sorted(Path(sys.argv[1]).glob("*/*/result.json")):
    r = json.loads(path.read_text())
    print(path.parts[-3], r["config"]["end"], r["seconds"],
          r["precision"]["exact_redone"], r["result_sha256"][:12])
PY
cat "$RUN"/tests.txt "$RUN"/bench.txt "$RUN"/census-times.txt
