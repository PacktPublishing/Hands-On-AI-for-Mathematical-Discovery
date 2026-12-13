"""Throughput of every version of the census, on starts near 2^30,
after checking that all versions agree. Writes JSON with --json.

    python examples/bench.py [--json runs/bench.json]
"""

import argparse
import json
import os
import subprocess
import sys
import time

sys.path.insert(0, ".")
import numpy as np
from numba import njit

from basins.kernels import Kernel
from basins.reference import count_basins
from expkit.provenance import environment

Q, C, CYCLES, LO = 3, -1, (1, 5, 17), 1 << 30
CHECK = (LO, LO + (1 << 16))  # every version must agree here


def as_list(counts, kernel):
    return [int(counts[kernel.codes[m]]) for m in CYCLES]


def timed(fn, lo, size, min_seconds=2.0):
    """Run fn on growing ranges until one takes min_seconds."""
    while True:
        t0 = time.perf_counter()
        fn(lo, lo + size)
        seconds = time.perf_counter() - t0
        if seconds >= min_seconds or size >= 1 << 36:
            return size, seconds
        size *= 4


def measure(variant):
    """Agreement counts, rate, and compile time of one variant."""
    if variant == "reference":
        def run(lo, hi):
            counts = count_basins(Q, C, CYCLES, lo, hi)
            return [counts[m] for m in CYCLES]
        build = 0.0
    else:
        target = "serial" if variant == "python" else variant
        t0 = time.perf_counter()
        kernel = Kernel(Q, C, CYCLES)
        kernel.count(1, 2, target)  # compiles, on first use
        build = time.perf_counter() - t0

        def run(lo, hi):
            return as_list(kernel.count(lo, hi, target)[0], kernel)
    check = run(*CHECK)
    size, seconds = timed(run, LO, 1 << 10)
    return {"variant": variant, "check": check, "starts": size,
            "seconds": seconds, "rate": size / seconds,
            "setup_seconds": build}


@njit(cache=True)
def mean_jumps(lo, hi, mult, add, size, k):
    total = 0
    for n in range(lo, hi):
        x = n
        while x > size:
            b = x & ((1 << k) - 1)
            x = mult[b] * (x >> k) + add[b]
            total += 1
    return total / (hi - lo)


def k_sweep(span=1 << 24):
    """Fewer iterations are not always less time: measure."""
    rows = []
    for k in (1, 2, 4, 8, 12, 16, 20, 24):
        kernel = Kernel(Q, C, CYCLES, k=k)
        kernel.count(LO, LO + 1024)  # compile and warm up
        t0 = time.perf_counter()
        kernel.count(LO, LO + span)
        ns = (time.perf_counter() - t0) / span * 1e9
        jumps = mean_jumps(LO, LO + span, kernel.mult, kernel.add,
                           kernel.size, k)
        rows.append({"k": k, "table_bytes": 16 << k,
                     "jumps": jumps, "ns_per_start": ns})
    return rows


def size(nbytes):
    for unit in ("B", "KB", "MB", "GB"):
        if nbytes < 1024:
            return f"{nbytes} {unit}"
        nbytes //= 1024


def available():
    yield "reference"
    yield "python"
    yield "serial"
    yield "parallel"
    try:
        from numba import cuda
        if cuda.is_available():
            yield "gpu"
    except Exception:  # no CUDA driver or runtime
        pass


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--variant")
    p.add_argument("--json")
    a = p.parse_args()
    if a.variant:  # one variant, in a fresh process
        print(json.dumps(measure(a.variant)))
        return
    results = []
    for variant in available():
        env = os.environ | ({"NUMBA_DISABLE_JIT": "1"}
                            if variant == "python" else {})
        out = subprocess.run(
            [sys.executable, __file__, "--variant", variant],
            env=env, capture_output=True, text=True, check=True)
        results.append(json.loads(out.stdout))
    agree = len({tuple(r["check"]) for r in results}) == 1
    print(f"{'version':<10} {'starts':>9} {'seconds':>8} "
          f"{'starts/s':>10} {'60 s reach':>11} {'setup s':>8}")
    for r in results:
        power = int(np.log2(r["starts"]))
        print(f"{r['variant']:<10} 2^{power:<7} "
              f"{r['seconds']:>8.2f} {r['rate']:>10.2e} "
              f"{60 * r['rate']:>11.1e} {r['setup_seconds']:>8.2f}")
    print(f"all versions agree on [2^30, 2^30 + 2^16): {agree}")
    sweep = k_sweep()
    print(f"\n{'k':>3} {'tables':>9} {'jumps/start':>12} "
          f"{'ns/start':>9}")
    for r in sweep:
        print(f"{r['k']:>3} {size(r['table_bytes']):>9} "
              f"{r['jumps']:>12.1f} {r['ns_per_start']:>9.1f}")
    if a.json:
        with open(a.json, "w") as f:
            json.dump({"environment": environment(), "agree": agree,
                       "variants": results, "k_sweep": sweep}, f,
                      indent=1)


if __name__ == "__main__":
    main()
