"""Basin shares far beyond enumeration, from seeded samples."""

from collections import Counter

import numpy as np


def shard_rng(seed, *names):
    """A random stream that depends only on the seed and the names
    of the work item, never on which worker computes it."""
    return np.random.default_rng(
        np.random.SeedSequence(seed, spawn_key=names))


def draw(rng, j):
    """A uniform random integer in [2^j, 2^(j+1)), exactly."""
    low = int.from_bytes(rng.bytes((j + 7) // 8)) & ((1 << j) - 1)
    return (1 << j) | low


def sample_shard(kernel, j, size, seed, shard):
    """Labels of `size` random starts in [2^j, 2^(j+1)), computed
    with exact integers."""
    rng = shard_rng(seed, j, shard)
    return Counter(kernel.exact_label(draw(rng, j))
                   for _ in range(size))
