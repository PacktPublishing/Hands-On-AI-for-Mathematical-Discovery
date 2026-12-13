"""Derived quantities: shares per dyadic window and their mean.

Floating point enters only here, after the exact counts are fixed.

    python -m basins.report runs/<key>/result.json
"""

import json
import sys
from math import fsum


def window_shares(result, start, end):
    """Share of every basin in each complete window [2^j, 2^(j+1))
    inside [start, end)."""
    shares = {}
    for j, counts in sorted(result["windows"].items(),
                            key=lambda item: int(item[0])):
        j = int(j)
        if (1 << j) >= start and (2 << j) <= end:
            n = sum(counts.values())
            shares[j] = {m: c / n for m, c in counts.items()}
    return shares


def mean_share(shares, name, j_min=10):
    """Mean share over the complete windows with j >= j_min, an
    estimate of the logarithmic density of the basin."""
    values = [s[name] for j, s in shares.items() if j >= j_min]
    return fsum(values) / len(values)


def main(path, j_min=10):
    with open(path) as f:
        record = json.load(f)
    config = record["config"]
    shares = window_shares(record["result"], config["start"],
                           config["end"])
    names = [str(m) for m in config["cycles"]]
    print("   j  " + "".join(f"{m:>10}" for m in names))
    for j, s in shares.items():
        if j >= j_min:
            print(f"{j:>4}  "
                  + "".join(f"{s[m]:>10.6f}" for m in names))
    print("mean  " + "".join(f"{mean_share(shares, m):>10.6f}"
                             for m in names))


if __name__ == "__main__":
    main(sys.argv[1])
