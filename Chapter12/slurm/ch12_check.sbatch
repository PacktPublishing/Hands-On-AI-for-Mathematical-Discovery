#!/bin/bash
#SBATCH --job-name=ch12-check
#SBATCH --partition=std
#SBATCH --cpus-per-task=128
#SBATCH --mem=300G
#SBATCH --time=03:00:00
#SBATCH --output=ch12-check-%j.out

# The large run of Chapter 12: all real quadratic fields with
# D < 1e8, all isogeny classes with 2^13 < N <= 2^18, and the
# check of predictions/predictions.json against them.
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
ROOT=${ROOT:-$HOME/ch12}
PY=$ROOT/env/bin/python
export CH12_CACHE=$ROOT/data PYTHONNOUSERSITE=1 PYTHONUNBUFFERED=1
export OMP_NUM_THREADS=32
RUN=${RUN:-runs/cluster}
mkdir -p "$RUN" "$CH12_CACHE"
{ git log -1 --format="commit %H, %ci"
  sha256sum predictions/predictions.json
} > "$RUN/registration.txt"
{ lscpu | grep -E "^CPU\(s\)|Model name"
  $PY -c "import sys, numpy, scipy, sklearn, cypari2, mpmath
print('Python', sys.version.split()[0])
print('PARI', cypari2.Pari().version())
for m in numpy, scipy, sklearn, mpmath:
    print(m.__name__, m.__version__)"; } > "$RUN/env.txt"
$PY -m unittest discover -s tests > "$RUN/tests.txt" 2>&1
$PY -m arith.build real 100000000 "$CH12_CACHE/real.npz" 128 \
  | tee "$RUN/build.txt"
for M in 8192 16384 32768 65536 131072; do
  $PY -m arith.curves $M "$CH12_CACHE/curves-$M.npz" 128 \
    | tee -a "$RUN/build.txt"
done
$PY examples/check.py | tee "$RUN/check.txt"
$PY examples/murmur.py 8192 16384 32768 65536 131072 \
  > "$RUN/murmur.txt"
echo "done $(date +%T)"
