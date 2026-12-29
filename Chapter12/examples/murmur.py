"""Murmurations: the mean of w a_p over all classes with
M < N <= 2M, as a function of x = p/M."""

import sys

import numpy as np

from common import load

EDGES = np.linspace(0, 2, 21)


def curve(M):
    """Mean of w a_p in 20 bins of x = p/M, and standard errors."""
    d = load(f"curves-{M}")
    mean = d["signed"] / d["count"]
    var = d["square"] / d["count"] - mean**2
    k = np.digitize(d["primes"] / M, EDGES) - 1
    bins = [k == i for i in range(len(EDGES) - 1)]
    m = np.array([mean[b].mean() for b in bins])
    se = np.array([np.sqrt(var[b].sum() / d["count"]) / b.sum()
                   for b in bins])
    return m, se


def compare(m, ref):
    """Correlation, scale factor, and largest deviation."""
    corr = np.corrcoef(m, ref)[0, 1]
    return corr, (m @ ref) / (ref @ ref), np.abs(m - ref).max()


if __name__ == "__main__":
    ranges = [int(a) for a in sys.argv[1:]] or [2048, 4096, 8192]
    curves = [curve(M) for M in ranges]
    ref = curves[ranges.index(8192)][0]
    wide = len(ranges) <= 3          # with standard errors
    print("  x  " + "".join(
        f"{'M = 2^%d' % (M.bit_length() - 1):>11}" + " " * 5 * wide
        if wide else f"{'2^%d' % (M.bit_length() - 1):>8}"
        for M in ranges))
    for i in range(len(EDGES) - 1):
        x = (EDGES[i] + EDGES[i + 1]) / 2
        print(f"{x:5.2f}" + "".join(
            f"{m[i]:8.2f}" + f" +-{s[i]:5.2f}" * wide
            for m, s in curves))
    for M, (m, _) in zip(ranges, curves):
        if M == 8192:
            continue
        corr, scale, dev = compare(m, ref)
        print(f"2^{M.bit_length() - 1} against 2^13: correlation "
              f"{corr:.3f}, scale {scale:.3f}, deviation {dev:.2f}")
