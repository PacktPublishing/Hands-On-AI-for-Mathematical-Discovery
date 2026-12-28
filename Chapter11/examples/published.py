"""The published spectra of the ellipsoid (1, 1.5, 2.3), computed on
a cluster, against the reference."""

import numpy as np

from common import TOP, load

reference = load("reference")
places = 1, 10, 100, 1000, 2000
print("error at level  "
      + "".join(f"{n:8}" for n in places) + "  levels")
for name in ("arpack_h006", "slicing_h006", "slicing_h003",
             "bessel_galerkin"):
    levels = load(f"published/{name}")
    error = levels[:2000] / reference[:2000] - 1
    print(f"{name:16}"
          + "".join(f"{error[n - 1]:8.0e}" for n in places)
          + f"{(levels < TOP).sum():8}")


def ratio(first, last):
    """How much smaller is the error with half the mesh width?"""
    part = slice(first - 1, last)
    coarse, fine = (load(f"published/slicing_{h}")[part]
                    / reference[part] - 1 for h in ("h006", "h003"))
    return np.median(coarse / fine)


print("error at h = 0.06 over error at h = 0.03, median:")
for first, last in ((1, 20), (81, 120), (901, 1100), (1801, 2000)):
    print(f"  levels {first} to {last}: {ratio(first, last):.1f}")
