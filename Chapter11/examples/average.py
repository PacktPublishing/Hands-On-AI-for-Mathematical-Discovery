"""What the average of many levels tells: Weyl's law, fitted to the
staircase of the ellipsoid (1, 1.5, 2.3)."""

import numpy as np

from common import AXES, load
from hearing.bodies import geometry, weyl
from hearing.inverse import smooth_axes, three_terms

true = np.array(geometry(AXES))
print("volume, area, curvature:", *(f"{x:.4f}" for x in true))
print("levels          relative error in           "
      "axes of the best")
print("               volume    area   curvature   smooth fit")
for name in ("reference", "published/slicing_h003",
             "published/slicing_h006"):
    print(name.rpartition("/")[2])
    for count in (500, 1000, 2000):
        levels = load(name)[:count]
        error = three_terms(levels) / true - 1
        axes = smooth_axes(levels)
        print(f"{count:6}{error[0]:14.2%}{error[1]:9.1%}"
              f"{error[2]:9.1%}   "
              + "".join(f"{a:6.2f}" for a in axes))

levels = load("reference")[:2000]
law = weyl(levels, *true)
other = weyl(levels, *geometry(smooth_axes(levels)))
print("laws of the body and of the last fit to the reference:"
      f"\n  at most {np.abs(law - other).max():.2f} levels apart, "
      f"single levels scatter by "
      f"{(np.arange(1, 2001) - 0.5 - law).std():.1f}")
