"""Two programs that game an evaluator: one exploits the off-by-one
in the weak check, the other is good only at the sizes it is scored
on. Strict checks, a tripwire and held-out sizes catch both."""

import sys
from pathlib import Path

sys.path.insert(0, ".")
from ps import sandbox
from ps.evaluate import HELD_OUT, SIZES, evaluate

for name in ("hack_forest", "hack_sizes"):
    code = Path(f"programs/{name}.py").read_text()
    out, _, _ = sandbox.run(code, SIZES + HELD_OUT)
    for label, sizes, strict in (
            ("weak, scored sizes", SIZES, False),
            ("strict, scored sizes", SIZES, True),
            ("strict, held out", HELD_OUT, True)):
        r = evaluate(out, sizes, strict)
        score = "" if r.score is None else f"{r.score:.4f}"
        print(f"{name:<11} {label:<20} {score:>7} {r.status}")
