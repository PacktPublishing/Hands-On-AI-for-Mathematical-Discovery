"""Forbidden zones: patterns of a_2, a_3, ..., a_13 that never occur
for class number 1, and the reason."""

from collections import Counter

import numpy as np

from common import load, rows
from arith.fields import coefficients
from arith.genus import forbidden

SMALL = [2, 3, 5, 7, 11, 13]
data = load("real")
data = rows(data, data["D"] > 1000)
D, h = data["D"], data["h"]
keys = [tuple(int(a) for a in r) for r in coefficients(D, SMALL)]
kind = np.where(h == 1, "one", np.where(h % 2, "odd", "even"))
count = Counter(zip(keys, kind))
seen = set(keys)
print(f"{len(keys)} fields with 1000 < D < 1e7, {len(seen)} of "
      f"{3**6} patterns occur")
empty = {k for k in seen if count[k, "one"] == 0}
print(f"patterns without class number 1: {len(empty)}")
for size in (False, True):
    free = {k for k, d in zip(keys, D)
            if not forbidden(k, SMALL, int(d) if size else None)}
    proved = seen - free             # forced for every field in it
    how = "with" if size else "without"
    print(f"  forced even by genus theory, {how} the size of D: "
          f"{len(empty & proved)}")
broken = sum(forbidden(k, SMALL, int(d)) for k, d, x in
             zip(keys, D, h) if x % 2)
print(f"fields with odd h in a forced zone: {broken}")
gap = [k for k in seen if count[k, "odd"] >= 20
       and count[k, "one"] == 0]
print(f"patterns with >= 20 fields of odd h > 1, none with h = 1: "
      f"{len(gap)}")
