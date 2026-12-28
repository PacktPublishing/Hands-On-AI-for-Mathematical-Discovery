"""The edge of the region where the determinant for the levels 1, 2,
and 4 is negative."""

import common  # noqa: F401
from hearing.galerkin import lowest
from hearing.inverse import orientation

WHICH = (1, 2, 4)


def determinant(b, q):
    return orientation((1, b, b * q), WHICH, 26)


def edge(b, low=1.001, high=2.5, steps=12):
    """The ratio c/b where the sign changes, by bisection."""
    if determinant(b, low) > 0:
        return 1.0
    for _ in range(steps):
        q = (low + high) / 2
        if determinant(b, q) < 0:
            low = q
        else:
            high = q
    return low


if __name__ == "__main__":
    print("  b/a     c/b    level 4   level 5   "
          "determinant on both sides")
    for b in (1.05, 1.2, 1.3, 1.5, 1.6):
        q = edge(b, steps=30)
        levels = lowest((1, b, b * q), 5, 26)[0]
        print(f"{b:5.2f}{q:9.5f}{levels[3]:10.5f}{levels[4]:10.5f}"
              f"{determinant(b, q - 1e-4):14.3f}"
              f"{determinant(b, q + 1e-4):+9.3f}")
