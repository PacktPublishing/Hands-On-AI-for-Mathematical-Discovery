"""The surface whose wiring we know."""

import common  # noqa: F401
from graph.ribbon import wiring

KNOWN = wiring("""
0-16 1-18 2-22 3-13 4-41 5-7 6-36
8-27 9-17 10-29 11-40 12-25 14-28 15-32
19-31 20-38 21-24 23-34 26-30 33-37 35-39""")
