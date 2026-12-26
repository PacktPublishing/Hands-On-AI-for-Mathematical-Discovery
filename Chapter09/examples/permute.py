"""How large is the rounding noise in Chapter 8's floats? Relabel
each tree at random (breadth first, children in random order, so
that p[v] < v still holds), recompute lambda_1 + mu with Chapter
8's code, and look at the spread."""

import random
import sys

sys.path.insert(0, "examples")
sys.path.insert(0, "../Chapter08")
from ch8trees import trees
from ps.trees import lambda1, matching_number


def relabel(par, rng):
    children = [[] for _ in par]
    for v in range(1, len(par)):
        children[par[v]].append(v)
    order, new = [0], [-1]
    label = {0: 0}
    for v in order:  # breadth first; order grows as we go
        kids = children[v][:]
        rng.shuffle(kids)
        for c in kids:
            label[c] = len(order)
            order.append(c)
            new.append(label[v])
    return new


n = 3000
for name in ("chain", "islands1"):
    par = trees(name, [n])[n]
    rng = random.Random(0)
    values = [lambda1(q) + matching_number(q)
              for q in (relabel(par, rng) for _ in range(20))]
    print(f"{name:<9} 20 labelings: min {min(values)!r}")
    print(f"{'':<9}               max {max(values)!r}")
