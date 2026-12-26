#!/bin/bash
# Run the tests and every example of the chapter from this folder.
# The outputs go to runs/<date>-<host>, or to $RUN if it is set.
# Chapter06 and Chapter08 must lie next to this folder.
set -euo pipefail
cd "$(dirname "$0")"
RUN=${RUN:-runs/$(date +%F)-$(hostname -s)}
mkdir -p "$RUN"
python - > "$RUN/env.json" <<'PY'
import json, platform, sys
from importlib.metadata import version
names = ["numpy", "scipy", "networkx", "python-flint", "sympy",
         "mpmath"]
print(json.dumps({"python": sys.version.split()[0],
                  "platform": platform.platform(),
                  "machine": platform.machine(),
                  **{n: version(n) for n in names}}, indent=1))
PY
lscpu > "$RUN/lscpu.txt" 2>/dev/null || true
python -m unittest discover -s tests > "$RUN/tests.log" 2>&1 ||
    { cat "$RUN/tests.log"; echo "tests failed"; exit 1; }
tail -3 "$RUN/tests.log" > "$RUN/tests.txt" && rm "$RUN/tests.log"
for demo in rump_demo dependency certify_demo ranking tie lm_sign \
            permute newton_demo tie_newton zeta_zeros printing; do
    python "examples/$demo.py" > "$RUN/$demo.txt"
done
python examples/certificate_file.py "$RUN" > "$RUN/certificate_file.txt"
echo "outputs in $RUN"
