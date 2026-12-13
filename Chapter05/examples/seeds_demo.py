"""Seeds per worker versus seeds per shard: 8 shards of 2,500
random starts in [2^100, 2^101), run by 1 or by 4 workers."""

import sys

sys.path.insert(0, ".")
from collections import Counter

from basins.kernels import Kernel
from basins.sample import draw, sample_shard, shard_rng

SEED, J, SHARDS, SIZE = 2026, 100, 8, 2_500
kernel = Kernel(3, -1, (1, 5, 17), size=1 << 20,
                limit_bits=400)
names = {code: m for m, code in kernel.codes.items()}


def per_worker(workers):
    """One random stream per worker: a common mistake."""
    total = Counter()
    for w in range(workers):
        rng = shard_rng(SEED, w)
        for shard in range(w, SHARDS, workers):
            for _ in range(SIZE):
                total[kernel.exact_label(draw(rng, J))] += 1
    return total


def per_shard(workers):
    total = Counter()
    for w in range(workers):
        for shard in range(w, SHARDS, workers):
            total += sample_shard(kernel, J, SIZE, SEED, shard)
    return total


for scheme in (per_worker, per_shard):
    for workers in (1, 4):
        counts = scheme(workers)
        row = "  ".join(f"{names[c]:>2}: {counts[c]:>5}"
                        for c in sorted(names))
        print(f"{scheme.__name__:<10} {workers} worker(s)  {row}")
