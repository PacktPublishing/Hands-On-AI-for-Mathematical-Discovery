import sys
import unittest
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from graph.ribbon import cusps, loops, wiring  # noqa: E402
from hearing import bodies, count, fem, galerkin  # noqa: E402
from hearing import inverse  # noqa: E402


class Hearing(unittest.TestCase):
    def test_ball(self):
        levels = galerkin.spectrum((1, 1, 1), 24)[:190]
        np.testing.assert_allclose(levels, bodies.ball(190), 1e-9)

    def test_order_of_the_axes(self):
        a = galerkin.lowest((1, 1.3, 1.7), 30)[0]
        b = galerkin.lowest((1.7, 1, 1.3), 30)[0]
        np.testing.assert_allclose(a, b, 1e-8)

    def test_basis_is_orthonormal(self):
        for f in galerkin.radial(20)[0]:
            np.testing.assert_allclose(f @ f.T, np.eye(len(f)),
                                       atol=1e-12)

    def test_slopes(self):
        p, h = np.log([1, 1.5, 2.3]), 1e-5
        slope = inverse.ear(np.exp(p))[1]
        for i, e in enumerate(np.eye(3) * h):
            d = (inverse.ear(np.exp(p + e))[0]
                 - inverse.ear(np.exp(p - e))[0]) / (2 * h)
            np.testing.assert_allclose(d, slope[:, i], atol=1e-7)

    def test_half_ball_and_box(self):
        self.assertEqual(len(bodies.half_ball(60)), 60)
        lam = bodies.box(1000, 1, 1.3, 1.7)
        v, a = 2.21, 2 * (1.3 + 1.7 + 2.21)
        mean = (lam**1.5 * v / (6 * np.pi**2)
                - lam * a / (16 * np.pi))[-1]
        self.assertLess(abs(mean - 1000), 40)

    def test_inertia_counts(self):
        K, M, _ = fem.pencil((1, 1, 1), 2)
        lam = np.linalg.eigvals(np.linalg.solve(
            M.toarray(), K.toarray())).real
        for s in (20, 60, 150):
            self.assertEqual(count.below(K, M, s), (lam < s).sum())

    def test_loops_by_hand(self):
        wire = wiring(
            (HERE / "data/target_wiring.txt").read_text())
        self.assertEqual(cusps(wire), [24, 14, 4])
        self.assertEqual(loops(wire, 7), [2, 0, 3, 1, 3])

    def test_certificate(self):
        from flint import fmpq

        from hearing.certificate import candidate, enclose
        ball = fmpq(1), fmpq(1), fmpq(1)
        lam, r = enclose(
            candidate(ball, (0, 0, 0), 9.87, 12), ball)
        lam = int(lam.p) / int(lam.q)
        self.assertLess(r, 1e-5)
        self.assertLess(abs(lam - np.pi**2), r)


if __name__ == "__main__":
    unittest.main()
