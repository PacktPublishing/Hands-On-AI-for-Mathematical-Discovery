"""Ball arithmetic with python-flint. An arb is a midpoint and a
radius, and every operation returns a ball that contains the exact
result. Comparisons are certain: x < y is True only if it holds for
every point of both balls."""

from fractions import Fraction

from flint import arb, ctx


def exact(x):
    """The rational value of an exact ball, such as a midpoint or a
    radius."""
    man, exp = x.man_exp()
    return Fraction(int(man)) * Fraction(2) ** int(exp)


def show(x, digits=12):
    """A ball as [lower, upper], rounded outward to the digits."""
    mid, rad = exact(x.mid()), exact(x.rad())
    q = 10 ** digits
    lo = (mid - rad) * q // 1  # floor
    hi = -(-(mid + rad) * q // 1)  # ceiling
    lo, hi = Fraction(lo, q), Fraction(hi, q)  # not lo / q: a float
    return f"[{lo:.{digits}f}, {hi:.{digits}f}]"


def decide_sign(f, prec=53, max_prec=4096):
    """Evaluate f() at doubling precision until the ball excludes
    zero. Returns (sign, bits, ball); the sign is None if even
    max_prec bits cannot decide. The global precision is restored,
    whatever happens."""
    old = ctx.prec
    try:
        while True:
            ctx.prec = prec
            ball = f()
            if ball > 0:
                return 1, prec, ball
            if ball < 0:
                return -1, prec, ball
            if prec >= max_prec:
                return None, prec, ball
            prec = min(2 * prec, max_prec)
    finally:
        ctx.prec = old


def rump(x, y, a, b):
    """Rump's expression in the form of Loh and Walster; a and b
    are the constants 333.75 and 5.5 in the number type of x, y."""
    return ((a - x**2) * y**6
            + x**2 * (11 * x**2 * y**2 - 121 * y**4 - 2)
            + b * y**8 + x / (2 * y))


def rump_arb():
    return rump(arb(77617), arb(33096), arb("333.75"), arb("5.5"))
