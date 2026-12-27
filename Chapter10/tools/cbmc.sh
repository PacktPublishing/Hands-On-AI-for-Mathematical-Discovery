#!/bin/bash
# Model checking of c/check.h with CBMC. With --first, it looks at
# the first version of the file, which has a bug.
set -uo pipefail
cd "$(dirname "$0")/../c"
SAFE="--bounds-check --pointer-check --signed-overflow-check
  --undefined-shift-check --conversion-check"

run() { cbmc "$@" --unwind 33 harness.c |
  grep -E "FAILURE$|^VERIFICATION"; }

if [ "${1:-}" = --first ]; then
  run -DFIRST $SAFE --unwinding-assertions
  exit
fi
echo "no overflow, no access outside an array, up to 32 vertices:"
run $SAFE --unwinding-assertions
echo "matched edges share no vertex, up to ${LIMIT:=18} vertices:"
run -DDISJOINT -DLIMIT="$LIMIT" --unwinding-assertions
