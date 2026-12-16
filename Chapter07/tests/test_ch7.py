import gzip
import itertools
import math
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, ".")
import networkx as nx
import numpy as np

from cg.chains import broom_counterexamples, lambda1, order
from cg.expr import ParseError, evaluate, parse
from cg.invariants import invariants
from cg.oeis import load, search
from cg.record import Conjecture, test
from cg.regress import relation
from cg.table import columns, tree_at, tree_table
from cx.trees import edges, parents, trees


def brute(par):
    """Invariants by brute force with NetworkX."""
    n = len(par)
    G = nx.Graph((par[v], v) for v in range(1, n))
    sets = [set(s) for k in range(n + 1)
            for s in itertools.combinations(G, k)]
    alpha = max(len(s) for s in sets
                if not any(G.has_edge(u, w) for u, w in
                           itertools.combinations(s, 2)))
    gamma = min(len(s) for s in sets
                if all(v in s or set(G[v]) & s for v in G))
    deg = [d for _, d in G.degree()]
    return (n, deg.count(1), max(deg), nx.diameter(G),
            len(nx.max_weight_matching(G, maxcardinality=True)),
            alpha, gamma, np.linalg.eigvalsh(nx.to_numpy_array(G))[-1],
            nx.wiener_index(G))


class TestCh7(unittest.TestCase):
    def test_invariants(self):
        for n in range(3, 10):
            par = np.empty(n, np.int64)
            for L in trees(n):
                parents(L, par)
                mine, ref = invariants(par.tolist()), brute(par.tolist())
                self.assertEqual(mine[:7], ref[:7])
                self.assertAlmostEqual(mine[7], ref[7], places=9)
                self.assertEqual(mine[8], ref[8])

    def test_parser(self):
        cols = {"n": np.array([5.0]), "mu": np.array([2.0])}
        tree = parse("sqrt(n - 1) + 2^2 * mu / (1 + 1)",
                     names=("n", "mu"))
        self.assertAlmostEqual(evaluate(tree, cols)[0], 6.0)
        for bad in ("__import__('os')", "n.real", "eval(n)", "1e5",
                    "lambda1", "n +", "sqrt n"):
            with self.assertRaises(ParseError):
                parse(bad, names=("n", "mu"))

    def test_record(self):
        table = tree_table(10)
        c = test(Conjecture("diam", ">=", "sqrt(mu) + 2", "test", ""),
                 table, "trees, n <= 10")
        self.assertTrue(c.status.startswith("fails at n = "))
        n = int(c.status.split()[4])
        G = nx.Graph(edges(c.witness))
        self.assertEqual(G.number_of_nodes(), n)
        mu = len(nx.max_weight_matching(G, maxcardinality=True))
        self.assertLess(nx.diameter(G), math.sqrt(mu) + 2)
        first = int(np.searchsorted(table[:, 0], 10))
        self.assertEqual(tree_at(table, first),
                         [0, 1, 2, 3, 4, 5, 1, 2, 3, 4])  # the path
        self.assertEqual(tree_at(table, len(table) - 1),
                         [0] + [1] * 9)  # the star

    def test_chains(self):
        for leaves in ([8, 7], [3, 1, 4], [5, 2, 6, 1], [9]):
            G, v, centers = nx.Graph(), 0, []
            for a in leaves:
                centers.append(v)
                G.add_edges_from((centers[-1], v + 1 + i)
                                 for i in range(a))
                v += a + 1
            for c, d in zip(centers, centers[1:]):
                G.add_edges_from([(c, v), (d, v)])
                v += 1
            self.assertEqual(G.number_of_nodes(), order(leaves))
            ref = np.linalg.eigvalsh(nx.to_numpy_array(G))[-1]
            self.assertAlmostEqual(lambda1(leaves), ref, places=9)

    def test_brooms(self):
        for n in range(5, 61):
            found = []
            for b in range(1, (n - 3) // 2 + 1):
                a = n - 3 - b
                lam = lambda1([a, b])
                if lam + 2 < math.sqrt(n - 1) + 1 - 1e-9:
                    found.append((a, b))
            self.assertEqual(found, broom_counterexamples(n))

    def test_relation(self):
        pts = [(x, y, x * x - 3 * y) for x in range(1, 6)
               for y in range(1, 6)]
        mons = {"x2": lambda x, y, z: x * x, "y": lambda x, y, z: y,
                "z": lambda x, y, z: z, "1": lambda x, y, z: 1.0}
        coeffs, s = relation(pts, mons)
        c = [coeffs[m] for m in mons]
        self.assertIn(c, ([1, -3, -1, 0], [-1, 3, 1, 0]))

    def test_oeis(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "stripped.gz"
            with gzip.open(path, "wt") as f:
                f.write("# test file\nA000055 ,1,1,1,1,2,3,6,11,23,47,\n"
                        "A000045 ,0,1,1,2,3,5,8,13,21,\n")
            seqs = load(path)
            self.assertEqual(search(seqs, [1, 2, 3, 6, 11]), ["A000055"])
            self.assertEqual(search(seqs, [2, 3, 5]), ["A000045"])
            self.assertEqual(search(seqs, [1, 1, 2, 3]),
                             ["A000055", "A000045"])
            self.assertEqual(search(seqs, [3, 6, 1]), [])


if __name__ == "__main__":
    unittest.main()
