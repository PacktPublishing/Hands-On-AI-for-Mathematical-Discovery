#!/bin/bash
# Every run of this chapter that needs no GPU, about 15 minutes on
# two cores. The outputs go to a folder in runs/.
set -euo pipefail
cd "$(dirname "$0")"
OUT=${1:-runs/$(date +%F)-local}
mkdir -p "$OUT"
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-2}
{ lscpu | grep -E "^CPU\(s\)|Model name"
  python3 -c "import sys, numpy, scipy, skfem, flint
print('Python', sys.version.split()[0])
for m in numpy, scipy, skfem, flint:
    print(m.__name__, m.__version__)"; } > "$OUT/env.txt"
python3 -m unittest discover -s tests > "$OUT/tests.txt" 2>&1
for name in degree reference mesh published missed average \
    staircase three folds edge pair certify graph deaf figures; do
  python3 "examples/$name.py" > "$OUT/$name.txt"
  echo "$name $(date +%T)"
done
python3 -m blind.baseline > "$OUT/baseline.txt"
python3 -m blind.solution > "$OUT/solution.txt"
