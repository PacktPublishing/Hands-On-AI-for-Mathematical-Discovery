"""The data of the three figures, as coordinates for TikZ."""

import numpy as np

from common import AXES, HERE, load
from edge import edge
from graph.echo import echogram
from graph.ribbon import loops
from graph_data import KNOWN
from hearing.bodies import geometry, weyl


def path(name, x, y):
    print(name, " ".join(f"({a:.3f},{b:.3f})" for a, b in zip(x, y)))


width = np.linspace(1.001, 1.68, 40)
path("shapes", width, [edge(b) for b in width])

full = load("reference")
for name, levels in (("complete", full),
                     ("missing", np.delete(full, 699))):
    n = np.arange(1, len(levels) + 1) - 0.5
    d = n - weyl(levels, *geometry(AXES))
    m = len(d) // 50
    path(name, np.arange(m) * 50 + 25,
         d[:m * 50].reshape(m, 50).mean(axis=1))

spectra = np.load(HERE / "data/surfaces.npz")
t = np.arange(1.75, 5.86, 0.0125)
path("echogram", t, echogram(
    spectra["target"], spectra["known"], loops(KNOWN, 21), t))
