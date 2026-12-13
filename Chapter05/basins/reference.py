"""Reference: follow every orbit until it meets a known cycle."""

from collections import Counter

from .maps import cycle_through, step

ESCAPED, UNLABELED = "escaped", "unlabeled"


def cycle_index(q, c, cycles):
    """Map each member of the given cycles to the cycle's smallest
    member, which names the cycle."""
    index = {}
    for m in cycles:
        for x in cycle_through(q, c, m):
            index[x] = m
    return index


def basin(q, c, n, index, max_steps=10**6, limit=2**120):
    """The cycle that the orbit of n enters, named by its smallest
    member; ESCAPED or UNLABELED if there is none."""
    x = n
    for _ in range(max_steps):
        if x in index:
            return index[x]
        if x <= 0:
            return ESCAPED
        if x > limit:
            break
        x = step(q, c, x)
    return UNLABELED


def count_basins(q, c, cycles, start, end):
    """How many n in [start, end) fall into each basin."""
    index = cycle_index(q, c, cycles)
    return Counter(basin(q, c, n, index) for n in range(start, end))
