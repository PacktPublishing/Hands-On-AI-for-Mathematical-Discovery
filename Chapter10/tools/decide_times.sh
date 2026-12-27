#!/bin/bash
# Three ways to let Lean compute: how long does each take for all
# trees on n vertices? The time for the imports alone comes first.
set -uo pipefail
cd "$(dirname "$0")/.."
F=$(mktemp --suffix=.lean)
trap 'rm "$F"' EXIT
MEMORY=${MEMORY:-4000}   # megabytes that Lean may use

run() {   # label, then the Lean text after the imports
  printf 'import Census.Leg\nnamespace Walk\n%s\nend Walk\n' \
    "$2" > "$F"
  start=$(date +%s.%N)
  answer=$(lake env lean -M "$MEMORY" "$F" 2>&1) && answer=
  end=$(date +%s.%N)
  case "$answer" in *memory*) answer="out of memory" ;; esac
  printf '%-34s %6.1f s  %s\n' "$1" \
    "$(echo "$end - $start" | bc)" "$answer" | sed 's/ *$//'
}

run "imports only" ""
for pair in "7 11" "13 1301" "15 7741"; do
  set -- $pair
  goal="example : scan $1 $2 (first $1) = 0 := by"
  run "$2 trees, native_decide" "$goal native_decide"
  run "$2 trees, legs of 500" "census $1 by 500"
  run "$2 trees, decide +kernel" "$goal decide +kernel"
done
