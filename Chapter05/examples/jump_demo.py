"""The jump table for k = 3, and a check of the identity
T^k(2^k a + b) = mult[b] a + add[b] on large random integers."""

import random
import sys

sys.path.insert(0, ".")
from basins.maps import jump, jump_table, step

q, c, k = 3, -1, 3
mult, add = jump_table(q, c, k)
print("b   bits  mult[b]  add[b]")
for b in range(2**k):
    print(f"{b}   {b:03b}  {mult[b]:>7}  {add[b]:>6}")

rng = random.Random(1)
for k in (3, 16):
    mult, add = jump_table(q, c, k)
    for _ in range(10_000):
        x = rng.randrange(1, 2**200)
        y = x
        for _ in range(k):
            y = step(q, c, y)
        assert jump(mult, add, k, x) == y
    print(f"k = {k:>2}: identity holds for 10,000 random x < 2^200")
