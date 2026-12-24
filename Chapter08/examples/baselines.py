"""Score the hand-written programs: the star that seeds the search,
the path, and the chain of stars from Chapter 7."""

import sys
from pathlib import Path

sys.path.insert(0, ".")
from ps import sandbox
from ps.evaluate import HELD_OUT, SIZES, evaluate
from ps.trees import lower_bound

print(f"{'program':<8} {'score':>8} {'held out':>9} "
      f"{'n = 1000':>9} {'bound':>7}")
for name in ("star", "path", "chain"):
    code = Path(f"programs/{name}.py").read_text()
    out, error, _ = sandbox.run(code, SIZES + HELD_OUT)
    r, h = evaluate(out, SIZES), evaluate(out, HELD_OUT)
    print(f"{name:<8} {r.score:>8.4f} {h.score:>9.4f} "
          f"{r.values[1000]:>9.3f} {lower_bound(1000):>7.3f}")
