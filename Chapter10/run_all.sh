#!/bin/bash
# Repeat every run of this chapter that needs no GPU, and store the
# outputs. The census takes about 20 minutes on two cores; with
# CENSUS=0 it is left out. Needs Lean (tools/setup_lean.sh), gcc,
# and CBMC.
set -uo pipefail
cd "$(dirname "$0")"
OUT=${1:-runs/$(date +%F)-local}
mkdir -p "$OUT"
LEAN="lake env lean"

{ lscpu | grep -E "^CPU\(s\)|Model name"; lean --version
  echo "CBMC $(cbmc --version)"; } > "$OUT/env.txt"
lake build Discovery Census.Leg Census.Open > "$OUT/build.txt" 2>&1
$LEAN Audit.lean 2>&1 | fold -s -w 68 > "$OUT/audit.txt"
for name in First Tactics Fails; do
  $LEAN "examples/$name.lean" 2>&1 | fold -s -w 68 \
    > "$OUT/${name,,}.txt"
done
tools/kernels.sh > "$OUT/kernels.txt" 2>&1
tools/decide_times.sh > "$OUT/decide-times.txt" 2>&1
$LEAN Native.lean 2>&1 | fold -s -w 68 > "$OUT/native.txt"
python3 -m unittest tests.test_prover > "$OUT/tests.txt" 2>&1
python3 -m prover.names div_le_iff Finset.not_mem_empty \
  Finset.mem_neighborFinset Finset.card_le_of_subset |
  sed 's/, /\n    /g; s/: /:\n    /' > "$OUT/names.txt"

gcc -O2 -Wall -Wextra -o c/census c/census.c
for n in 13 15 16 17 18 24; do
  c/census $n
done > "$OUT/census-c.txt"
tools/cbmc.sh --first 2>&1 | fold -s -w 68 > "$OUT/cbmc-first.txt"
tools/cbmc.sh > "$OUT/cbmc.txt" 2>&1

if [ "${CENSUS:-1}" = 1 ]; then
  lake build Census > "$OUT/census-build.txt" 2>&1
  $LEAN AuditCensus.lean 2>&1 | fold -s -w 68 \
    > "$OUT/audit-census.txt"
fi
