"""Tests of the discovery system. Lean is not needed."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "examples"))

from common import MODEL, system  # noqa: E402

from cg.llm import bounds  # noqa: E402
from dsys.evidence import Evidence, Level, status  # noqa: E402
from dsys.gates import admit  # noqa: E402
from dsys.generate import (BoundReader, Recorded,  # noqa: E402
                           Replay, load_raws)
from dsys.ledger import Ledger, Store  # noqa: E402
from dsys.policy import Policy  # noqa: E402
from problems.exact import gap_sign  # noqa: E402
from problems.trees import (Table, canonical, certificate,  # noqa
                            claim)
from problems.trees_check import check  # noqa: E402

SMALL = [("lambda1^2 >= n - 2*mu + 1", "test"),
         ("leaves <= alpha", "test"), ("leaves <= alpha", "test"),
         ("lambda1 + mu >= sqrt(n - 1) + 1", "test"),
         ("max(n, mu) >= 1", "test")]


class TestLedger(unittest.TestCase):
    def test_chain_and_cut_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            led = Ledger(tmp)
            led.record("a", "x", None, {"s": 1}, v=1)
            led.record("b", "y", None, {"s": 2}, v=2)
            last = led.prev
            with open(led.path, "a") as f:
                f.write('{"seq": 2, "step"')  # a crash mid-line
            again = Ledger(tmp)
            self.assertEqual(len(again.entries), 2)
            self.assertEqual(again.prev, last)

    def test_tampering_is_found(self):
        with tempfile.TemporaryDirectory() as tmp:
            led = Ledger(tmp)
            led.record("a", "x", v=1)
            led.record("b", "y", v=2)
            text = led.path.read_text().replace('"v": 1', '"v": 7')
            led.path.write_text(text)
            with self.assertRaises(ValueError):
                Ledger(tmp)

    def test_store_writes_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            s = Store(tmp)
            h = s.put({"a": 1})
            self.assertEqual(s.put({"a": 1}), h)
            self.assertEqual(s.get(h), {"a": 1})


class TestGates(unittest.TestCase):
    def test_contracts(self):
        ok = Evidence("fails", Level.CERTIFIED,
                      {"witness": [-1, 0, 0], "n": 3},
                      "verify.producer", "verify.checker", "h")
        self.assertTrue(admit(ok, "model")[0])
        same = Evidence("fails", Level.CERTIFIED, ok.scope,
                        "verify", "verify", "h")
        self.assertFalse(admit(same, "model")[0])
        own = Evidence("holds", Level.SUPPORTED,
                       {"n": [3, 10], "all": True}, "model")
        self.assertFalse(admit(own, "model")[0])
        part = Evidence("holds", Level.CERTIFIED,
                        {"n": [3, 16], "all": False}, "a", "b", "h")
        self.assertFalse(admit(part, "model")[0])
        lean = Evidence("fails", Level.FORMALLY_VERIFIED,
                        ok.scope, "formal.lean", "", "h")
        self.assertFalse(admit(lean, "model")[0])

    def test_status(self):
        e = [Evidence("holds", Level.CERTIFIED, {"n": [3, 9]},
                      "a", "b", "h"),
             Evidence("fails", Level.VALIDATED, {"witness": []}, "c")]
        self.assertEqual(status(e), ("holds", Level.CERTIFIED))

    def test_autonomy(self):
        self.assertTrue(Policy(autonomy=1).needs_human(3))
        self.assertFalse(Policy(autonomy=2).needs_human(4))
        self.assertTrue(Policy(autonomy=2).needs_human(5, "t", {"t"}))
        self.assertFalse(Policy(autonomy=3).needs_human(5, "t", {"t"}))
        with self.assertRaises(ValueError):
            Policy(autonomy=4)


class TestTrees(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.table = Table(3, 9, cls.tmp.name)

    def test_coverage_and_shapes(self):
        ns = self.table.rows[:, 0]
        self.assertEqual(int((ns == 9).sum()), 47)
        codes = {canonical(self.table.tree(i))
                 for i in range(len(ns)) if ns[i] == 9}
        self.assertEqual(len(codes), 47)

    def test_certificates_are_checked(self):
        c = claim("lambda1^2 >= n - 2*mu + 1")
        for i in range(len(self.table.rows)):
            verdict, vals = check(
                {"lhs": c.lhs, "sense": c.sense, "rhs": c.rhs},
                certificate(c, self.table.tree(i)))
            self.assertEqual(vals["mu"], self.table.rows[i, 4])
            self.assertEqual(vals["gamma"], self.table.rows[i, 6])

    def test_forged_certificate_fails(self):
        c = claim("leaves <= alpha")
        cert = certificate(c, self.table.tree(10))
        cert["cover"] = cert["cover"][:-1]
        with self.assertRaises(ValueError):
            check({"lhs": c.lhs, "sense": c.sense, "rhs": c.rhs},
                  cert)

    def test_exact_tie(self):
        star = [-1, 0, 0, 0, 0]
        vals = {"n": 5, "leaves": 4, "Delta": 4, "diam": 2, "mu": 1,
                "alpha": 4, "gamma": 1, "wiener": 16}
        c = claim("lambda1 + mu >= sqrt(n - 1) + 1")
        self.assertEqual(gap_sign(c, vals, star), 0)


class TestSystem(unittest.TestCase):
    def run_small(self, root, generator=None):
        Path(root).mkdir(parents=True, exist_ok=True)
        cfg = Path(root) / "small.json"
        cfg.write_text(json.dumps({"census": [3, 9],
                                   "search": [10, 11], "support": 6,
                                   "formal": False}))
        o = system(root, config=str(cfg), formal=False,
                   generator=generator or Recorded(SMALL),
                   data=Path(root) / "data")
        return o, o.run()

    def test_small_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            o, rows = self.run_small(tmp)
            verdicts = {r["claim"]: r["verdict"] for r in rows}
            self.assertEqual(len(rows), 3)  # a copy, a parse error
            self.assertEqual(verdicts[SMALL[0][0]], "refuted")
            self.assertEqual(verdicts[SMALL[1][0]], "holds")

    def test_resume_and_replay_agree(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, _ = self.run_small(Path(tmp) / "a")
            led = Path(tmp) / "a" / "ledger.jsonl"
            lines = led.read_text().splitlines(keepends=True)
            b = Path(tmp) / "b"
            b.mkdir()
            (b / "ledger.jsonl").write_text("".join(lines[:5]))
            import shutil
            shutil.copytree(Path(tmp) / "a" / "artifacts",
                            b / "artifacts")
            o, _ = self.run_small(b)
            self.assertEqual(o.ledger.prev, a.ledger.prev)
            gen = Replay(load_raws(a.store, a.ledger.entries),
                         BoundReader(bounds, MODEL))
            c, _ = self.run_small(Path(tmp) / "c", gen)
            self.assertEqual(c.ledger.prev, a.ledger.prev)

    def test_reader_alert(self):
        reader = BoundReader(lambda r: bounds(r)[:1], MODEL)
        props, alerts = reader.read(
            {"reply": '{"bounds": [{"f": "2"}, {"f": "n"}]}'})
        self.assertEqual(len(props), 1)
        self.assertEqual(len(alerts), 1)


if __name__ == "__main__":
    unittest.main()
