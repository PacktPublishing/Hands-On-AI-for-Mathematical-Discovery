#!/bin/bash
# Every run of the chapter that needs no GPU, in the order of the
# text. The Lean gate needs Lean on the PATH (Chapter 10's setup).
set -euo pipefail
cd "$(dirname "$0")"
RUN=${1:-runs/$(date +%F)-cloud}
mkdir -p "$RUN"
python -m unittest discover -s tests 2>&1 | tail -3 > "$RUN/tests.txt"
python -m bench.oracle 22 | tail -1 | tee "$RUN/oracle.txt"
python examples/oracle_check.py | tee "$RUN/oracle-check.txt"
python examples/bench.py "$RUN/bench" | tee "$RUN/bench.txt"
python examples/trace.py "$RUN/bench" | tee "$RUN/trace.txt"
python examples/resume.py "$RUN/resume" "$RUN/bench" 300 \
  | tee "$RUN/resume.txt"
python examples/autonomy.py "$RUN/autonomy" | tee "$RUN/autonomy.txt"
python -m faults.run "$RUN/faults" > "$RUN/faults.log"
python examples/fault_table.py "$RUN/faults" | tee "$RUN/faults.txt"
python examples/lucky.py "$RUN/lucky" | tee "$RUN/lucky.txt"
