"""24 bodies for the blind test. The model sees 30 levels of each;
the next 30 stay with the judge. In six cases one level is missing
from the list, as if a solver had overlooked it."""

from dataclasses import dataclass

import numpy as np

from hearing import bodies
from hearing.galerkin import lowest

SHOWN, HIDDEN = 30, 30


@dataclass(frozen=True)
class Case:
    name: str
    body: str
    size: tuple
    missing: int      # position in the complete spectrum, or 0
    levels: tuple     # shown and hidden, without the missing one


def ellipsoid(count, *axes):
    return lowest(axes, count, degree=28)[0]


BODIES = {"ellipsoid": ellipsoid, "ball": bodies.ball,
          "half ball": bodies.half_ball, "box": bodies.box,
          "cylinder": bodies.cylinder}

# body, number of cases, number of sizes, level missing?
PLAN = [("ellipsoid", 6, 3, False), ("ellipsoid", 5, 3, True),
        ("spheroid", 2, 2, False), ("ball", 1, 1, False),
        ("box", 3, 3, False), ("cylinder", 3, 2, False),
        ("cylinder", 1, 2, True), ("half ball", 3, 1, False)]


def cases(seed=2026):
    rng, out = np.random.default_rng(seed), []
    for body, number, sizes, gap in PLAN:
        for _ in range(number):
            size = np.exp(rng.uniform(-0.4, 0.7, sizes)).round(3)
            if body == "spheroid":  # one semi-axis twice
                size = np.append(size, rng.choice(size))
            if body in ("ellipsoid", "spheroid", "box"):
                size = np.sort(size)
            kind = "ellipsoid" if body == "spheroid" else body
            count = SHOWN + HIDDEN + gap
            levels = BODIES[kind](count, *size)
            skip = int(rng.integers(4, SHOWN - 2)) if gap else 0
            if gap:
                levels = np.delete(levels, skip - 1)
            out.append(Case(f"case{len(out) + 1:02}", kind,
                            tuple(size.tolist()), skip,
                            tuple(np.round(levels, 6).tolist())))
    return out
