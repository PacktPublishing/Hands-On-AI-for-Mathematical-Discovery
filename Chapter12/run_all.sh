#!/bin/bash
# Every run of this chapter without the cluster: the data (25
# minutes on two cores) and all examples. Outputs go to runs/.
set -euo pipefail
cd "$(dirname "$0")"
OUT=${1:-runs/$(date +%F)-local}
mkdir -p "$OUT" cache
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-2}
{ lscpu | grep -E "^CPU\(s\)|Model name"
  python3 -c "import sys, numpy, scipy, sklearn, cypari2, mpmath
print('Python', sys.version.split()[0])
print('PARI', cypari2.Pari().version())
for m in numpy, scipy, sklearn, mpmath:
    print(m.__name__, m.__version__)"; } > "$OUT/env.txt"
python3 -m unittest discover -s tests > "$OUT/tests.txt" 2>&1
{ python3 -m arith.build imaginary 1000000 cache/imaginary.npz
  python3 -m arith.build real 10000000 cache/real.npz
  for M in 2048 4096 8192; do
    python3 -m arith.curves $M cache/curves-$M.npz
  done; } > "$OUT/build.txt"
for name in labels onetwo onethree euler constants zones torsion \
    rootno transfer murmur predict; do
  python3 "examples/$name.py" > "$OUT/$name.txt"
  echo "$name $(date +%T)"
done
