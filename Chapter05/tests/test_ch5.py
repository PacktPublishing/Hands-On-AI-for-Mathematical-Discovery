"""Tests for Chapter 5. Run from the Chapter05 folder:

    python -m unittest discover -s tests
"""

import json
import os
import random
import subprocess
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from basins.config import BasinConfig
from basins.experiment import combine, make_compute
from basins.kernels import ESCAPED, UNLABELED, Kernel
from basins.maps import jump, jump_table, step
from basins.reference import count_basins
from basins.sample import sample_shard
from expkit.config import key
from expkit.runner import merge, plan, run, shard_path
from expkit.store import read_valid, write_once

MAPS = {  # c: smallest members of the known positive cycles
    -1: (1, 5, 17),
    1: (1,),
    5: (1, 5, 19, 23, 187, 347),
    -5: (5, 25, 85),
}


def as_counter(kernel, counts):
    names = {code: m for m, code in kernel.codes.items()}
    names |= {ESCAPED: "escaped", UNLABELED: "unlabeled"}
    return {names[i]: int(n) for i, n in enumerate(counts) if n}


class Mathematics(unittest.TestCase):
    def test_jump_table_identity(self):
        rng = random.Random(0)
        for c in MAPS:
            for k in (1, 5, 16):
                mult, add = jump_table(3, c, k)
                for _ in range(300):
                    x = rng.randrange(-2**100, 2**100)
                    y = x
                    for _ in range(k):
                        y = step(3, c, y)
                    self.assertEqual(jump(mult, add, k, x), y)

    def test_kernel_matches_reference(self):
        for c, cycles in MAPS.items():
            kernel = Kernel(3, c, cycles, size=1 << 12, k=8)
            for target in ("serial", "parallel"):
                counts, _ = kernel.count(1, 20_000, target)
                self.assertEqual(
                    as_counter(kernel, counts),
                    dict(count_basins(3, c, cycles, 1, 20_000)))

    def test_published_counts(self):
        """basin.c of the paper: 32697317, 32470805, 34831877."""
        kernel = Kernel(3, -1, (1, 5, 17))
        counts, _ = kernel.count(1, 10**8, "parallel")
        self.assertEqual(as_counter(kernel, counts),
                         {1: 32697317, 5: 32470805, 17: 34831877})

    def test_overflow_is_redone_exactly(self):
        kernel = Kernel(3, -1, (1, 5, 17))
        counts, redone = kernel.count(2672464025, 2672464026)
        self.assertEqual(as_counter(kernel, counts), {1: 1})
        self.assertEqual(redone, 1)

    def test_python_mode_and_gpu_simulator_agree(self):
        code = ("import sys; sys.path.insert(0, '.');"
                "from basins.kernels import Kernel;"
                "k = Kernel(3, -1, (1, 5, 17), size=1 << 12);"
                "c = k.count(1, 3000, '%s')[0];"
                "print([int(n) for n in c[1:4]])")
        kernel = Kernel(3, -1, (1, 5, 17), size=1 << 12)
        expected = [int(n) for n in kernel.count(1, 3000)[0][1:4]]
        runs = [("serial", {"NUMBA_DISABLE_JIT": "1"})]
        try:
            import numba.cuda  # noqa: F401
            runs.append(("gpu", {"NUMBA_ENABLE_CUDASIM": "1"}))
        except Exception:  # numba-cuda not installed
            pass
        for target, env in runs:
            out = subprocess.run(
                [sys.executable, "-c", code % target], cwd=ROOT,
                env=os.environ | env, capture_output=True, text=True,
                check=True)
            self.assertEqual(json.loads(out.stdout), expected)

    def test_samples_do_not_depend_on_workers(self):
        kernel = Kernel(3, -1, (1, 5, 17), size=1 << 12,
                        limit_bits=300)
        one = sum((sample_shard(kernel, 90, 50, 7, s)
                   for s in range(4)), start=sample_shard(
                       kernel, 90, 0, 7, 0))
        two = sample_shard(kernel, 90, 50, 7, 2) + sample_shard(
            kernel, 90, 50, 7, 0) + sample_shard(
                kernel, 90, 50, 7, 3) + sample_shard(
                    kernel, 90, 50, 7, 1)
        self.assertEqual(one, two)


class Experiments(unittest.TestCase):
    def setUp(self):
        self.out = tempfile.mkdtemp()
        self.config = BasinConfig(end=3_000_000, shard=1 << 18,
                                  table=1 << 14)

    def result(self, config, out):
        run(config, make_compute(config), out)
        return combine(config, merge(config, out))

    def test_key_ignores_execution_fields(self):
        c = self.config
        self.assertEqual(key(c), key(replace(c, target="parallel",
                                             k=12, shard=99)))
        self.assertNotEqual(key(c), key(replace(c, end=10**7)))
        self.assertNotEqual(key(c), key(replace(c, max_steps=10)))

    def test_plan_tiles_range_in_windows(self):
        shards = plan(5, 100_000, 1000)
        self.assertEqual(shards[0][0], 5)
        self.assertEqual(shards[-1][1], 100_000)
        for (a, b), (c, _) in zip(shards, shards[1:]):
            self.assertEqual(b, c)
        for a, b in shards:
            self.assertEqual(a.bit_length(), (b - 1).bit_length())

    def test_interrupted_run_gives_same_result(self):
        full = self.result(self.config, self.out)
        other = tempfile.mkdtemp()
        c = replace(self.config, target="parallel", k=12,
                    shard=1 << 17)
        run(c, make_compute(c), other, stop_after=2)
        with self.assertRaises(FileNotFoundError):
            merge(c, other)
        self.assertEqual(self.result(c, other)["result_sha256"],
                         full["result_sha256"])

    def test_damaged_shard_is_recomputed(self):
        full = self.result(self.config, self.out)
        lo, hi = plan(self.config.start, self.config.end,
                      self.config.shard)[-1]
        path = shard_path(Path(self.out) / key(self.config), lo, hi)
        path.write_text(path.read_text()[:-20])  # truncated
        self.assertIsNone(read_valid(path))
        again = self.result(self.config, self.out)
        self.assertEqual(again["result_sha256"],
                         full["result_sha256"])
        self.assertTrue(path.with_suffix(".damaged").exists())

    def test_write_once(self):
        path = Path(self.out) / "r.json"
        write_once(path, {"a": 1})
        with self.assertRaises(FileExistsError):
            write_once(path, {"a": 2})
        self.assertEqual(read_valid(path), {"a": 1})
        path.write_text(path.read_text().replace('"a":1', '"a":3'))
        self.assertIsNone(read_valid(path))


if __name__ == "__main__":
    unittest.main()
