"""The Riemann hypothesis up to height 100: isolate the zeros on
the critical line with interval Newton, and compare with the number
of all zeros in the critical strip."""

import sys
import time

from flint import acb, acb_series, arb

sys.path.insert(0, ".")
from cert.balls import show
from cert.newton import isolate, refine


def hardy_z(t):
    """Hardy's function Z(t) = exp(i theta(t)) zeta(1/2 + i t) and
    its derivative. Z is real, and |Z(t)| = |zeta(1/2 + i t)|. The
    power series in t carry the derivative along."""
    i = acb(0, 1)
    zeta = acb_series([acb(arb(1) / 2, t), i], prec=2).zeta()
    lgam = acb_series([acb(arb(1) / 4, t / 2), i / 2],
                      prec=2).lgamma()
    log_pi = arb.pi().log()
    theta = lgam[0].imag - t * log_pi / 2
    slope = lgam[1].imag - log_pi / 2
    turn = (i * theta).exp()
    return ((turn * zeta[0]).real,
            (turn * (zeta[1] + i * slope * zeta[0])).real)


if __name__ == "__main__":
    T = 100
    t0 = time.perf_counter()
    balls, undecided, pieces = isolate(hardy_z, 0, T, 1e-3)
    t1 = time.perf_counter()
    print(f"zeros of Z in [0, {T}]: {len(balls)} proven, "
          f"{len(undecided)} undecided")
    print(f"  {pieces} pieces, {t1 - t0:.1f} s")
    for N in sorted(balls, key=lambda N: float(N.mid()))[:3]:
        print(f"  {show(refine(hardy_z, N, 100)[-1], 20)}")
    print(f"zeros of zeta in the strip up to height {T}: "
          f"{arb(T).zeta_nzeros().unique_fmpz()}")
