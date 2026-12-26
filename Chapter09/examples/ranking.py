"""Chapter 8 compared its best programs with the chain of stars in
floating point. Here every value of lambda_1 + mu is a certified
ball, and a comparison counts only if the balls are disjoint."""

import sys

from flint import arb

sys.path.insert(0, ".")
sys.path.insert(0, "examples")
from ch8trees import trees
from cert.balls import show
from cert.certificates import certify

SCORED, HELD_OUT = [200, 1000, 5000], [150, 777, 2048, 4000]
TABLE = [*range(100, 1001, 100), *range(1500, 10001, 500)]
SIZES = sorted(set(TABLE + SCORED + HELD_OUT))
NAMES = ["chain", "islands4", "islands1", "weak"]


def score(balls, sizes):
    """Chapter 8's score as a ball: the mean of
    3 ((n - 1) / 4)^(1/3) / (lambda_1 + mu) over the sizes."""
    total = sum(3 * (arb(n - 1) / 4).root(3) / balls[n]
                for n in sizes)
    return total / len(sizes)


value = {}
for name in NAMES:
    out = trees(name, SIZES)
    value[name] = {n: certify(out[n]) for n in SIZES}
    scored = show(score(value[name], SCORED), 8)
    held = show(score(value[name], HELD_OUT), 8)
    print(f"{name:<9} score    {scored}")
    print(f"{'':<9} held out {held}")
for name in NAMES[1:]:
    wins, losses, open_ = 0, 0, []
    for n in TABLE + [150, 777, 2048]:
        a, b = value[name][n], value["chain"][n]
        if a < b:
            wins += 1
        elif a > b:
            losses += 1
        else:
            open_.append(n)
    print(f"{name} against the chain at {len(TABLE) + 3} sizes: "
          f"{wins} wins, {losses} losses")
    if open_:
        sizes = ", ".join(map(str, sorted(open_)))
        print(f"  undecided at n = {sizes}")
