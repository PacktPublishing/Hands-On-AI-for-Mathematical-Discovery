"""Compare the best programs of recorded runs with the chain of
stars: their scores to six digits, lambda_1 + mu at 28 sizes, most
of which the search never saw, and at how many of them each program
beats the chain."""

import sys
from pathlib import Path

sys.path.insert(0, ".")
from ps import sandbox
from ps.evaluate import HELD_OUT, SIZES as SCORED, evaluate
from ps.trees import lambda1, matching_number

SIZES = [*range(100, 1001, 100), *range(1500, 10001, 500)]

paths = [Path("programs/chain.py")]
paths += [Path(folder) / "best.py" for folder in sys.argv[1:]]
names = ["chain"] + [Path(folder).name for folder in sys.argv[1:]]
values = {}
for name, path in zip(names, paths):
    out, error, _ = sandbox.run(path.read_text(),
                                SIZES + list(SCORED + HELD_OUT),
                                seconds=300, megabytes=4096)
    assert error is None, error
    scored = evaluate(out, SCORED).score
    held = evaluate(out, HELD_OUT).score
    print(f"{name:<9} score {scored:.6f}, held out {held:.6f}")
    values[name] = [lambda1(out[n]) + matching_number(out[n])
                    for n in SIZES]

print("     n" + "".join(f"{name:>10}" for name in names))
for i, n in enumerate(SIZES):
    print(f"{n:>6}" + "".join(f"{values[k][i]:>10.4f}"
                              for k in names))
for name in names[1:]:
    wins = sum(a < b for a, b in zip(values[name], values["chain"]))
    print(f"{name} beats the chain at {wins} of {len(SIZES)} sizes")
