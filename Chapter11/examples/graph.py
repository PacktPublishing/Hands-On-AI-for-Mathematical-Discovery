"""Hear the wiring of a graph from 70,057 eigenvalues."""

import time

import numpy as np

from common import HERE
from graph.echo import count_loops, length
from graph.ribbon import cusps, loops, normal_form, wiring
from graph.search import Search
from graph_data import KNOWN

spectra = np.load(HERE / "data/surfaces.npz")
heard = count_loops(spectra["target"], spectra["known"],
                    loops(KNOWN, 21))
t = time.perf_counter()
suspects = Search(cusps(KNOWN)).graphs()
print(f"{len(suspects)} graphs with cusps {cusps(KNOWN)}, "
      f"found in {time.perf_counter() - t:.0f} s")
print("trace  length   height   loops   graphs left")
for m, height in heard.items():
    suspects = [g for g in suspects
                if loops(g, m)[-1] == round(height)]
    print(f"{m:5}{length(m):8.4f}{height:9.3f}{round(height):8}"
          f"{len(suspects):14}")

a, b = suspects
print("mirror images of each other:",
      normal_form(a, mirror=True) == normal_form(b))
truth = wiring((HERE / "data/target_wiring.txt").read_text())
print("the graph behind the spectrum is one of them:",
      normal_form(truth) in (normal_form(a), normal_form(b)))
