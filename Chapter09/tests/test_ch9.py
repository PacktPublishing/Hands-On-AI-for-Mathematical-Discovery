import random
import sys
import unittest

import networkx as nx
import numpy as np
from flint import arb, ctx, fmpz_poly

sys.path.insert(0, ".")
from cert.balls import decide_sign, rump_arb, show
from cert.newton import (distinct_zeros, isolate, refine,
                         with_slope)
from cert.certificates import (certify, matching_certificate,
                               perron_vector)
from cert.check import check_matching, collatz_wielandt
from cert.quotient import is_equitable, leaf_partition


def random_tree(n, rng):
    return [-1] + [rng.randrange(v) for v in range(1, n)]


def graph(par):
    return nx.Graph([(v, par[v]) for v in range(1, len(par))])


class TestCh9(unittest.TestCase):
    def test_collatz_wielandt_encloses_lambda1(self):
        rng = random.Random(0)
        for n in (3, 10, 80, 300):
            par = random_tree(n, rng)
            lam = np.linalg.eigvalsh(nx.to_numpy_array(graph(par)))
            lo, hi = collatz_wielandt(par, perron_vector(par)[1])
            self.assertTrue(lo <= arb(lam[-1]) <= hi)
            self.assertLess(float(hi - lo), 1e-9)

    def test_collatz_wielandt_needs_positive_vector(self):
        with self.assertRaises(ValueError):
            collatz_wielandt([-1, 0, 0], [1.0, 0.0, 1.0])

    def test_matching_certificate(self):
        rng = random.Random(1)
        for n in (2, 7, 50, 400):
            par = random_tree(n, rng)
            m, c = matching_certificate(par)
            mu = len(nx.max_weight_matching(graph(par),
                                            maxcardinality=True))
            self.assertEqual(check_matching(par, m, c), mu)
            if c:
                with self.assertRaises(ValueError):
                    check_matching(par, m, c[1:])
        with self.assertRaises(ValueError):  # two edges at 0
            check_matching([-1, 0, 0], [(1, 0), (2, 0)], [0, 0])

    def test_certify_matches_dense(self):
        par = random_tree(120, random.Random(2))
        G = graph(par)
        value = (np.linalg.eigvalsh(nx.to_numpy_array(G))[-1]
                 + len(nx.max_weight_matching(G, True)))
        self.assertTrue(certify(par).contains(arb(value)))
        with self.assertRaises(ValueError):
            certify([-1, 0, 5, 1])

    def test_decide_sign(self):
        ctx.prec = 53
        sign, bits, _ = decide_sign(rump_arb)
        self.assertEqual((sign, bits), (-1, 212))
        self.assertEqual(ctx.prec, 53)
        sign, bits, _ = decide_sign(lambda: arb(1) / 3 * 3 - 1,
                                    max_prec=256)
        self.assertEqual((sign, bits), (None, 256))
        with self.assertRaises(ZeroDivisionError):
            decide_sign(lambda: 1 / 0)
        self.assertEqual(ctx.prec, 53)

    def test_show_rounds_outward(self):
        self.assertEqual(show(arb(1) / 3, 3), "[0.333, 0.334]")
        self.assertEqual(show(-arb(1) / 3, 3), "[-0.334, -0.333]")
        ctx.prec = 200  # more digits than a double has
        self.assertEqual(show(arb(2).sqrt(), 30),
                         "[1.414213562373095048801688724209, "
                         "1.414213562373095048801688724210]")
        ctx.prec = 53

    def test_newton_finds_all_simple_zeros(self):
        p = fmpz_poly([-2, 0, 1]) * fmpz_poly([-3, 1])
        f = with_slope(p)
        balls, undecided, _ = isolate(f, -10, 11, 1e-6)
        self.assertEqual((len(balls), undecided), (3, []))
        for N, z in zip(sorted(balls, key=lambda N: float(N.mid())),
                        (-arb(2).sqrt(), arb(2).sqrt(), arb(3))):
            self.assertTrue(N.contains(z))
        self.assertEqual(isolate(f, 4, 9, 1e-6)[:2], ([], []))

    def test_newton_never_claims_a_double_zero(self):
        p = fmpz_poly([-1, 1]) ** 2 * fmpz_poly([1, 1])
        balls, undecided, _ = isolate(with_slope(p), -3, 4, 1e-6)
        self.assertEqual(len(balls), 1)  # the simple zero at -1
        self.assertTrue(any(X.contains(1) for X in undecided))
        self.assertEqual(distinct_zeros(p), fmpz_poly([-1, 0, 1]))

    def test_refine(self):
        f = with_slope(fmpz_poly([-2, 0, 1]))
        X = isolate(f, 1, 2, 1e-6)[0][0]
        Y = refine(f, X, 300)[-1]
        ctx.prec = 400
        self.assertTrue(Y.contains(arb(2).sqrt()))
        ctx.prec = 53
        self.assertLess(float(Y.rad()), 1e-85)

    def test_hardy_z(self):
        sys.path.insert(0, "examples")
        from zeta_zeros import hardy_z
        balls, undecided, _ = isolate(hardy_z, 0, 30, 1e-3)
        self.assertEqual((len(balls), undecided), (3, []))
        count = arb(30).zeta_nzeros().unique_fmpz()
        self.assertEqual(int(count), 3)

    def test_leaf_partition(self):
        rng = random.Random(3)
        for n in (5, 60, 250):
            par = random_tree(n, rng)
            cells, Q = leaf_partition(par)
            self.assertTrue(is_equitable(par, cells, Q))
            big = np.linalg.eigvals(np.array(Q, float)).real.max()
            lam = np.linalg.eigvalsh(nx.to_numpy_array(graph(par)))
            self.assertAlmostEqual(big, lam[-1], places=9)
            cells[0], cells[-1] = cells[-1], cells[0]
            if len(cells) > 1 and Q[0] != Q[-1]:
                self.assertFalse(is_equitable(par, cells, Q))

    def test_certificate_file(self):
        import tempfile
        from cert.store import check_file, save
        par = random_tree(200, random.Random(4))
        _, x = perron_vector(par)
        m, c = matching_certificate(par)
        with tempfile.TemporaryDirectory() as d:
            path = f"{d}/c.json"
            save(path, par, x, m, c)
            lo, hi, mu = check_file(path)
            self.assertEqual(mu, len(m))
            ref = collatz_wielandt(par, x)
            self.assertTrue(lo == ref[0] and hi == ref[1])
            save(path, par, x, m, c[1:])
            with self.assertRaises(ValueError):
                check_file(path)


if __name__ == "__main__":
    unittest.main()
