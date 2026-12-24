import json
import random
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, "tests")
import networkx as nx
import numpy as np

from mock_llm import complete
from ps import sandbox
from ps.database import Database
from ps.evaluate import SIZES, evaluate, independent_value, weak_check
from ps.prompt import build, extract, rename
from ps.search import Config, run
from ps.trees import is_tree, lambda1, matching_number


def random_tree(n, rng):
    return [-1] + [rng.randrange(v) for v in range(1, n)]


class TestCh8(unittest.TestCase):
    def test_tree_numbers(self):
        rng = random.Random(1)
        for n in (2, 5, 40, 70, 300):
            p = random_tree(n, rng)
            G = nx.Graph((v, p[v]) for v in range(1, n))
            lam = np.linalg.eigvalsh(nx.to_numpy_array(G))[-1]
            mu = len(nx.max_weight_matching(G, maxcardinality=True))
            self.assertAlmostEqual(lambda1(p), lam, places=9)
            self.assertEqual(matching_number(p), mu)
            self.assertAlmostEqual(independent_value(p), lam + mu,
                                   places=9)

    def test_checks(self):
        self.assertTrue(is_tree([-1, 0, 1], 3))
        for bad in ([-1, 0], [-1, 2, 0], [-1, -1, 0], [0, 0, 1],
                    [-1, 0.0, 1], [-1, True, 1]):
            self.assertFalse(is_tree(bad, 3))
        self.assertTrue(weak_check([-1, -1, -1], 3))  # the bug

    def test_sandbox(self):
        ok, error, _ = sandbox.run(
            "def construct(n):\n    return [-1] + [0] * (n - 1)",
            (5,))
        self.assertIsNone(error)
        self.assertEqual(ok[5], [-1, 0, 0, 0, 0])
        for code in ("import os\ndef construct(n): pass",
                     "def construct(n): return open('f')",
                     "def construct(n): return ().__class__",
                     "def f(n): return []"):
            self.assertTrue(sandbox.run(code, (5,))[1]
                            .startswith("rejected"))
        _, error, _ = sandbox.run(
            "def construct(n):\n    while True: pass", (5,),
            seconds=1)
        self.assertTrue(error in ("timeout", "error: killed"))

    def test_evaluate(self):
        forest = {n: [-1, 0] + [-1] * (n - 2) for n in SIZES}
        self.assertEqual(evaluate(forest).status,
                         "not a tree on 200 vertices")
        self.assertGreater(evaluate(forest, strict=False).score, 1)
        empty = {n: [-1] * n for n in SIZES}  # crashed the first run
        self.assertEqual(evaluate(empty, strict=False).status,
                         "lambda_1 + mu = 0")

    def test_prompt(self):
        code = "def construct(n):\n    return construct(n - 1)"
        self.assertIn("construct_v0(n - 1)",
                      rename(code, "construct", "construct_v0"))
        text = build([(0.5, code), (0.6, code)])
        self.assertIn("Write construct_v2", text)
        reply = "x\n```python\ndef construct_v2(n):\n    return []\n```"
        self.assertEqual(extract(reply, 2),
                         "def construct(n):\n    return []")
        self.assertIsNone(extract("no code", 2))

    def test_database(self):
        db = Database(4, random.Random(0), reset_every=10)
        db.seed("a", 0.1, "s")
        db.register(0, "b", 0.9, "best")
        i, progs = db.prompt()
        self.assertEqual([s for s, _ in progs],
                         sorted(s for s, _ in progs))
        db.maybe_reset(10)
        self.assertEqual(db.best(), (0.9, "best"))

    def test_search_and_resume(self):
        seed = Path("programs/star.py").read_text()
        with tempfile.TemporaryDirectory() as d:
            cfg = Config(samples=16, batch=8, seconds=1)
            run(cfg, complete, seed, d)
            path = Path(d) / "samples.jsonl"
            path.write_text(path.read_text()[:-20])  # cut off
            cfg.samples = 24
            db = run(cfg, complete, seed, d)
            log = (Path(d) / "samples.jsonl").read_text()
            recs = [json.loads(line) for line in log.splitlines()]
        self.assertEqual(len(recs), 24)
        self.assertGreater(db.best()[0], 0.58)


if __name__ == "__main__":
    unittest.main()
