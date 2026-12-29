"""Quick tests of the arithmetic, against PARI and by hand."""

import unittest

import numpy as np

from arith.fields import (PRIMES, class_group, coefficients,
                          fundamental, pari, ramified)
from arith.genus import forbidden, odd_by_genus, odd_class_number
from arith.labels import certified, forms
from arith.theory import bst_constant


class Fields(unittest.TestCase):
    def test_fundamental(self):
        for lo, hi, sign in ((2, 3000, 1), (2, 3000, -1),
                             (10**6, 10**6 + 2000, 1)):
            ref = [sign * n for n in range(lo, hi)
                   if pari.isfundamental(sign * n)]
            self.assertEqual(list(fundamental(lo, hi, sign)), ref)

    def test_coefficients(self):
        D = np.concatenate([fundamental(2, 2000),
                            fundamental(2, 2000, -1)])
        ref = [[1 + int(pari.kronecker(int(d), p)) for p in PRIMES]
               for d in D]
        self.assertTrue((coefficients(D) == ref).all())

    def test_known_fields(self):
        self.assertEqual(class_group(229)[:2], (3, 1))
        self.assertEqual(class_group(-23)[:2], (3, 1))
        self.assertEqual(class_group(-4)[0], 1)
        golden = (1 + 5**0.5) / 2
        self.assertAlmostEqual(class_group(5)[2], np.log(golden))

    def test_genus(self):
        for D in fundamental(2, 20000):
            p = ramified(D)
            odd = odd_class_number(int(D), p)
            self.assertEqual(odd, class_group(D)[0] % 2 == 1, D)
            q = (p + [0, 0])[:2]
            self.assertEqual(odd, bool(odd_by_genus(len(p), *q)), D)

    def test_forbidden(self):
        small = [2, 3, 5, 7, 11, 13]
        self.assertTrue(forbidden([0, 0, 1, 0, 0, 0], small, 1005))
        self.assertFalse(forbidden([0, 0, 1, 0, 0, 0], small, 5))
        self.assertFalse(forbidden([0, 1, 0, 0, 0, 0], small, 3057))
        self.assertTrue(forbidden([1, 1, 0, 0, 0, 0], small, 12228))
        self.assertFalse(forbidden([1, 1, 0, 0, 0, 0], small, 24))
        self.assertTrue(forbidden([0, 1, 0, 1, 1, 0], small))

    def test_labels(self):
        self.assertTrue(certified(229) and certified(10**6 + 13))
        for D in (-3 * 4, -23, -47, -71, -9748, -999979):
            if pari.isfundamental(D) and D < -4:
                self.assertEqual(forms(D), class_group(D)[0])

    def test_theorem(self):
        self.assertAlmostEqual(bst_constant(10**5), 0.6565, 3)


class Curves(unittest.TestCase):
    def test_window(self):
        from arith.curves import window
        d = window(256)
        semi = d["semi"]
        self.assertTrue((d["local"][semi] == d["w"][semi]).all())
        self.assertTrue((d["w"] == (-1) ** d["rank"]).all())
        self.assertEqual(d["count"], len(d["N"]))


if __name__ == "__main__":
    unittest.main()
