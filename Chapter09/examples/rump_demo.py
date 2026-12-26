"""Rump's expression at x = 77617, y = 33096 in binary floating
point with 24, 53, and 113 bits, in exact rational arithmetic, and
in ball arithmetic."""

import sys
from fractions import Fraction

import mpmath
from flint import ctx

sys.path.insert(0, ".")
from cert.balls import decide_sign, rump, rump_arb, show

for bits in (24, 53, 113):
    mpmath.mp.prec = bits
    f = mpmath.mpf
    value = rump(f(77617), f(33096), f("333.75"), f("5.5"))
    print(f"floating point, {bits:>3} bits: "
          f"{mpmath.nstr(value, 10)}")
exact = rump(Fraction(77617), Fraction(33096),
             Fraction(1335, 4), Fraction(11, 2))
print(f"exact rational: {exact} = {float(exact):.10f}")
big = exact - Fraction(77617, 2 * 33096)  # all but x / (2y)
print(f"exact, without the last term x/(2y): {big}")
ctx.prec = 53
print(f"ball, 53 bits: {rump_arb()}")
sign, bits, ball = decide_sign(rump_arb)
print(f"sign {sign}, decided at {bits} bits: {show(ball, 10)}")
