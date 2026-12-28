"""Two different graphs with 28 nodes whose surfaces no method of
this kind can tell apart."""

import time

from common import HERE
from graph.ribbon import cusps, loops, normal_form, wiring

LAST = 32
a, b = map(wiring, (HERE / "data/sunada_pair.txt").read_text()
           .split("\n\n"))
print("cusps", cusps(a))
print("     ", cusps(b))
t = time.perf_counter()
one, two = loops(a, LAST), loops(b, LAST)
print(f"loops of trace 3 to {LAST}, counted in "
      f"{time.perf_counter() - t:.0f} s:")
print(" ", *one)
print(" ", *two)
print("same graph:", normal_form(a) == normal_form(b))
print("mirror images:", normal_form(a, mirror=True)
      == normal_form(b))
