"""Ball arithmetic does not know that two occurrences of x are the
same number. The same function, written two ways, on the ball
[0.875, 1.125]: both results are correct, but one is much wider."""

import sys

from flint import arb

sys.path.insert(0, ".")
from cert.balls import show

x = arb(1, 0.125)
print(f"x                    {show(x, 6)}")
print(f"x*x - 2*x            {show(x * x - 2 * x, 6)}")
print(f"(x - 1)*(x - 1) - 1  {show((x - 1) * (x - 1) - 1, 6)}")
print(f"x - x                {show(x - x, 6)}")
