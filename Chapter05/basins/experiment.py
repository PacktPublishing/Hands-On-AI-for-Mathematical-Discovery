"""Basin census as a reproducible, resumable experiment.

    python -m basins.experiment configs/3x-1.json --merge
"""

import argparse
from functools import cache

from expkit.config import as_dict, digest, key, load
from expkit.runner import merge, run
from expkit.store import read_valid, write_once

from .config import BasinConfig
from .kernels import ESCAPED, UNLABELED, Kernel


def make_compute(config):
    """compute(lo, hi): the basin counts of one shard."""

    @cache
    def kernel():  # built once per process, on first use
        return Kernel(config.q, config.c, config.cycles,
                      config.table, config.k, config.max_steps,
                      config.limit_bits)

    def compute(lo, hi):
        k = kernel()
        names = {code: str(m) for m, code in k.codes.items()}
        names |= {ESCAPED: "escaped", UNLABELED: "unlabeled"}
        counts, exact = k.count(lo, hi, config.target)
        return {"counts": {name: int(counts[code])
                           for code, name in names.items()},
                "exact": exact}

    return compute


def combine(config, records):
    """Totals and counts per dyadic window, from the shard records.
    Only integers enter the result and its hash."""
    total, windows = {}, {}
    for r in records:
        w = windows.setdefault(str(r["lo"].bit_length() - 1), {})
        for name, n in r["result"]["counts"].items():
            total[name] = total.get(name, 0) + n
            w[name] = w.get(name, 0) + n
    result = {"key": key(config), "total": total,
              "windows": windows}
    exact = sum(r["result"]["exact"] for r in records)
    seconds = sum(r["seconds"] for r in records)
    return {"result": result, "result_sha256": digest(result),
            "config": as_dict(config),
            "precision": {"exact_redone": exact, "k": config.k},
            "seconds": round(seconds, 3)}


def save(record, out):
    """Write the merged result once; a second merge must agree."""
    path = f"{out}/{record['result']['key']}/result.json"
    old = read_valid(path)
    if old is None:
        write_once(path, record)
    elif old["result_sha256"] != record["result_sha256"]:
        raise RuntimeError(f"{path} holds a different result")
    return path


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("config")
    p.add_argument("--out", default="runs")
    for name in ("end", "k", "table", "shard"):
        p.add_argument(f"--{name}", type=int)
    p.add_argument("--target")
    p.add_argument("--task", type=int, default=0)
    p.add_argument("--tasks", type=int, default=1)
    p.add_argument("--stop-after", type=int)
    p.add_argument("--merge", action="store_true")
    a = p.parse_args(argv)
    given = {n: getattr(a, n) for n in
             ("end", "k", "table", "shard", "target")}
    given = {n: v for n, v in given.items() if v is not None}
    config = load(BasinConfig, a.config, **given)
    computed, reused = run(config, make_compute(config), a.out,
                           a.task, a.tasks, a.stop_after)
    print(f"key {key(config)[:12]}: {computed} shards computed, "
          f"{reused} reused")
    if a.merge:
        record = combine(config, merge(config, a.out))
        save(record, a.out)
        total = record["result"]["total"]
        print(f"result {record['result_sha256'][:12]}, "
              f"{record['precision']['exact_redone']} starts "
              f"redone exactly, saved in {a.out}")
        n = config.end - config.start
        for name in [*map(str, config.cycles), "escaped",
                     "unlabeled"]:
            print(f"  {name:>9} {total[name]:>12} "
                  f"{total[name] / n:.6f}")


if __name__ == "__main__":
    main()
