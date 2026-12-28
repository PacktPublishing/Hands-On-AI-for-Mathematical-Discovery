"""Echoes of closed geodesics in the spectrum of a surface."""

import numpy as np


def length(m):
    """The length of a closed geodesic with trace m."""
    return 2 * np.arccosh(m / 2)


def cosines(levels, times, blur):
    r = np.sqrt((levels - 0.25).astype(complex))
    window = np.exp(-(blur * r)**2 / 2)
    return np.array([(window * np.cos(r * t)).real.sum()
                     for t in times])


def bells(loops, times, blur):
    """The echogram of a graph with a known number of loops for the
    traces 3, 4, ...; every lap q of a loop arrives, too."""
    total = np.zeros_like(times)
    for m, count in enumerate(loops, start=3):
        for q in range(1, 8):
            u = q * length(m)
            total += (count * np.exp(-((times - u) / blur)**2 / 2)
                      * length(m) / np.sinh(u / 2)
                      * np.sinh(times / 2) / times)
    return total


def echogram(target, known, loops, times, blur=0.035):
    """The spectrum of the target minus that of a surface with the
    same cusps and known loops, whose echoes are added again."""
    scale = np.sqrt(8 * np.pi) * blur * np.sinh(times / 2) / times
    return (scale * (cosines(target, times, blur)
                     - cosines(known, times, blur))
            + bells(loops, times, blur))


def count_loops(target, known, loops, last=18, blur=0.035):
    """The heights at the possible times, without repeated laps."""
    m = np.arange(3, last + 1)
    height = dict(zip(m.tolist(), echogram(
        target, known, loops, length(m), blur)))
    for m in height:
        count = round(height[m])
        before, trace, lap = m, m * m - 2, 2
        while trace <= last:
            height[trace] -= count / lap
            before, trace = trace, m * trace - before
            lap += 1
    return height
