"""How often the cross-entropy loop finds a counterexample: twenty
seeds for each n, run in parallel processes."""

import os
import statistics
import sys
from multiprocessing import Pool

sys.path.insert(0, ".")
from cx.search import cem

SEEDS, SIZES = range(1, 21), range(18, 23)


def one(args):
    n, seed = args
    step, _, s = cem(n, seed)
    return n, step, float(s)


if __name__ == "__main__":
    jobs = [(n, s) for n in SIZES for s in SEEDS]
    with Pool(len(os.sched_getaffinity(0))) as pool:
        results = pool.map(one, jobs)
    print(" n  found  steps to success     others stopped at")
    for n in SIZES:
        mine = [r for r in results if r[0] == n]
        steps = sorted(r[1] for r in mine if r[1] is not None)
        stuck = sorted({round(r[2], 4) for r in mine
                        if r[1] is None})
        span = (f"{steps[0]}-{steps[-1]}, median "
                f"{statistics.median_low(steps)}") if steps else "-"
        print(f"{n:>2}  {len(steps):>2}/20  {span:<20} {stuck}")
