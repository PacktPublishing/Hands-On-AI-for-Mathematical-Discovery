"""Compute the class groups of all quadratic fields in a range and
save them. Usage:

    python -m arith.build real 10000000 cache/real.npz [workers]
    python -m arith.build imaginary 1000000 cache/imaginary.npz
"""

import sys
import time
from multiprocessing import Pool

import numpy as np

from arith.fields import class_group, fundamental, pari, ramified

STEP = 100_000
COLUMNS = "D h rank3 R n p1 p2 p3".split()


def rows(task):
    """The columns for all fields with lo <= |D| < hi."""
    lo, hi, sign = task
    out = []
    for D in fundamental(lo, hi, sign):
        h, rank3, R = class_group(D)
        primes = ramified(D)
        first = (primes + [0, 0, 0])[:3]
        out.append((int(D), h, rank3, R, len(primes), *first))
    columns = np.array(out, float).reshape(-1, len(COLUMNS)).T
    return {k: c if k == "R" else c.astype(np.int64)
            for k, c in zip(COLUMNS, columns)}


def build(kind, top, workers=2):
    """All fields with |D| < top, as a dict of arrays."""
    sign = 1 if kind == "real" else -1
    tasks = [(lo, min(lo + STEP, top), sign)
             for lo in range(1, top, STEP)]
    with Pool(workers) as pool:
        parts = list(pool.imap(rows, tasks))
    return {k: np.concatenate([p[k] for p in parts])
            for k in COLUMNS}


if __name__ == "__main__":
    kind, top, path = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    workers = int(sys.argv[4]) if len(sys.argv) > 4 else 2
    t = time.time()
    data = build(kind, top, workers)
    np.savez_compressed(path, pari=str(pari.version()), **data)
    print(f"{len(data['D'])} {kind} fields with |D| < {top} "
          f"in {time.time() - t:.0f} s, PARI {pari.version()}")
