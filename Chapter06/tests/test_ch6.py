import shutil
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction

sys.path.insert(0, ".")
import networkx as nx
import numpy as np

from cx.census import TreeConfig, combine, make_compute
from cx.exact import Surd, decide, eigen_counts
from cx.kernel import matching_and_degree
from cx.minimize import canonical, spanning_tree
from cx.recheck import recheck
from cx.schur import is_schur_coloring, schur_cnf, schur_z3, solve
from cx.search import cem
from cx.trees import edges, parents, trees
from cx.wagner import score
from expkit.runner import merge, run


def tree_arrays(L):
    n = len(L)
    par = np.empty(n, np.int64)
    parents(L, par)
    mu, delta = matching_and_degree(par, np.empty(n, np.bool_),
                                    np.empty(n, np.int64))
    return par, mu


class Trees(unittest.TestCase):
    def test_counts_match_networkx(self):
        for n in range(1, 17):
            self.assertEqual(sum(1 for _ in trees(n)),
                             nx.number_of_nonisomorphic_trees(n))

    def test_no_tree_twice(self):
        forms = [canonical(nx.Graph(edges(L))) for L in trees(12)]
        self.assertEqual(len(forms), len(set(forms)))

    def test_matching_and_eigenvalues_agree_with_networkx(self):
        rng = np.random.default_rng(1)
        for L in list(trees(11))[::7]:
            G = nx.Graph(edges(L))
            par, mu = tree_arrays(L)
            ref = len(nx.max_weight_matching(G,
                                             maxcardinality=True))
            self.assertEqual(mu, ref)
            lam = np.linalg.eigvalsh(nx.to_numpy_array(G))
            x = Fraction(rng.uniform(-4, 4)).limit_denominator(1000)
            above, at, below = eigen_counts(list(par), Surd(x))
            self.assertEqual(above, int((lam > x + 1e-9).sum()))
            self.assertEqual(below, int((lam < x - 1e-9).sum()))


class Exact(unittest.TestCase):
    def test_exact_agrees_with_floats_away_from_zero(self):
        for L in trees(12):
            s = score(nx.Graph(edges(L)))
            par, mu = tree_arrays(L)
            v = decide(list(par), mu)
            if abs(s) > 1e-6:
                self.assertEqual(v, "holds")
            else:
                self.assertEqual(v, "holds with equality")

    def test_smallest_counterexample_and_recheck(self):
        c = TreeConfig(n=18)
        found = make_compute(c)(0, c.end)["counterexample"]
        self.assertEqual(len(found), 1)
        r = recheck(nx.Graph(edges(found[0])))
        self.assertTrue(r["counterexample"])
        self.assertEqual(r["charpoly"],
                         "x**18 - 17*x**16 + 71*x**14")

    def test_spanning_tree_keeps_a_counterexample(self):
        G = nx.Graph(edges([0, 1, 2, 2, 2, 2, 2, 2, 2, 2,
                            1, 2, 2, 2, 2, 2, 2, 2]))
        self.assertLess(score(spanning_tree(G)), 0)


class Census(unittest.TestCase):
    def test_sharded_census_equals_single_run(self):
        out = tempfile.mkdtemp()
        try:
            hashes = []
            for tasks, name in ((1, "a"), (3, "b")):
                c = TreeConfig(n=19, shard=50_000)
                for t in range(tasks):
                    run(c, make_compute(c), f"{out}/{name}", t,
                        tasks)
                hashes.append(combine(c, merge(c, f"{out}/{name}")))
            self.assertEqual(hashes[0]["result_sha256"],
                             hashes[1]["result_sha256"])
            found = hashes[0]["result"]["counterexample"]
            self.assertEqual(len(found), 2)
        finally:
            shutil.rmtree(out)


class Search(unittest.TestCase):
    def test_cross_entropy_finds_a_census_tree(self):
        step, par, s = cem(19, seed=1)
        self.assertIsNotNone(step)
        self.assertLess(s, 0)


class Schur(unittest.TestCase):
    def test_z3_and_sat(self):
        self.assertTrue(is_schur_coloring(schur_z3(13, 3)))
        self.assertIsNone(schur_z3(14, 3))
        c = solve(schur_cnf(44, 4), 44, 4)
        self.assertTrue(is_schur_coloring(c))

    @unittest.skipUnless(shutil.which("drat-trim"),
                         "needs drat-trim")
    def test_unsat_proof_is_checked(self):
        d = tempfile.mkdtemp()
        try:
            F = schur_cnf(14, 3)
            self.assertIsNone(solve(F, 14, 3, f"{d}/p.drat"))
            F.to_file(f"{d}/f.cnf")
            cmd = ["drat-trim", f"{d}/f.cnf", f"{d}/p.drat"]
            out = subprocess.run(cmd, capture_output=True,
                                 text=True).stdout
            self.assertIn("s VERIFIED", out)
        finally:
            shutil.rmtree(d)


if __name__ == "__main__":
    unittest.main()
