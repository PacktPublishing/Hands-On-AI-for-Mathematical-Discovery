"""One sum in different orders: 1/n over the n < 2^22 in the
basin of 1, the numerator of a logarithmic-density estimate."""

import sys

sys.path.insert(0, ".")
import math
import random

from basins.kernels import Kernel

N = 1 << 22
kernel = Kernel(3, -1, (1, 5, 17), size=N - 1)
basin = [n for n in range(1, N) if kernel.lab[n] == kernel.codes[1]]


def add(values):
    total = 0.0
    for v in values:
        total += v
    return total


def shards(count):
    return [basin[i::count] for i in range(count)]


ONE = 1 << 80  # fixed point: integers add in any order


def fixed(part):
    return sum(ONE // n for n in part)


order = list(range(8))
random.Random(3).shuffle(order)
sums = {
    "in order": add(1 / n for n in basin),
    "reversed": add(1 / n for n in reversed(basin)),
    "8 shards": add(add(1 / n for n in s) for s in shards(8)),
    "64 shards": add(add(1 / n for n in s) for s in shards(64)),
    "fsum": math.fsum(1 / n for n in basin),
    "fixed point, 8 shards": sum(map(fixed, shards(8))) / ONE,
    "fixed point, shuffled": sum(fixed(shards(8)[i])
                                 for i in order) / ONE,
}
for name, s in sums.items():
    print(f"{name:<22} {s!r:<18}  {s.hex()}")
