"""The last step of a rigorous computation is printing its result.
Dividing two integers with / makes a double, and digits beyond the
17th are then those of the double, not of the ball."""

import sys

from flint import arb, ctx

sys.path.insert(0, ".")
from cert.balls import exact, show


def show_float(x, digits):
    """show as it was in our first version."""
    mid, rad = exact(x.mid()), exact(x.rad())
    q = 10 ** digits
    lo = (mid - rad) * q // 1
    hi = -(-(mid + rad) * q // 1)
    return f"[{lo / q:.{digits}f}, {hi / q:.{digits}f}]"


ctx.prec = 200
root = arb(2).sqrt()
for digits in (12, 20):
    print(f"{digits} digits, lo / q:  {show_float(root, digits)}")
    print(f"{digits} digits, exact:   {show(root, digits)}")
