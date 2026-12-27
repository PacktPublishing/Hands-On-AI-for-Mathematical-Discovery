#!/bin/bash
# Export the main theorems with everything they rest on, and let the
# five independent kernels that come with Lean check them. A kernel
# that runs out of memory also ends with an error: read the message.
set -euo pipefail
cd "$(dirname "$0")/.."
BIN="$(lean --print-prefix)/bin"
OUT=$(mktemp -d)
trap 'rm -r "$OUT"' EXIT
lake env leanexport "${1:-Discovery}" -- ${2:-lower_bound \
  not_conjecture smallest_counterexample} > "$OUT/main.ndjson"
cat > "$OUT/nanoda.json" <<JSON
{"use_stdin": false, "export_file_path": "$OUT/main.ndjson",
 "permitted_axioms": ["propext", "Classical.choice", "Quot.sound"],
 "unpermitted_axiom_hard_error": true, "num_threads": 2,
 "nat_extension": true, "string_extension": true}
JSON
try() {
  name=$1; shift
  if "$@" > "$OUT/log" 2>&1; then echo "$name: accepted"
  else echo "$name: exit code $?"; tail -3 "$OUT/log"; fi
}
try leanchecker "$BIN/leanchecker-paranoid" --silent --from-export \
  "$OUT/main.ndjson"
try lean4lean "$BIN/lean4lean" --import "$OUT/main.ndjson"
try nanoda "$BIN/nanoda_bin" "$OUT/nanoda.json"
try con-leche "$BIN/con-leche" "$OUT/main.ndjson"
try con-ron "$BIN/con-ron" "$OUT/main.ndjson"
