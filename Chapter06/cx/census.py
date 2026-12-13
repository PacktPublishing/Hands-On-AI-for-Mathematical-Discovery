"""The census of all trees on n vertices as a resumable experiment.

    python -m cx.census configs/trees.json --n 24 --merge
"""

import argparse
from dataclasses import dataclass, field

import networkx as nx
import numpy as np

from expkit.config import EXECUTION, as_dict, digest, key, load
from expkit.runner import merge, run
from expkit.store import read_valid, write_once

from .exact import decide
from .kernel import census, matching_and_degree
from .trees import first_tree, parents


@dataclass(frozen=True)
class TreeConfig:
    SEMANTICS = "trees/1"
    n: int = 18  # what: the only field that determines the result
    shard: int = field(default=1 << 27, metadata=EXECUTION)
    cap: int = field(default=1024, metadata=EXECUTION)

    start = 0  # WROM indices of the trees: [0, number of trees)

    @property
    def end(self):
        return nx.number_of_nonisomorphic_trees(self.n)

    def validate(self):
        if not 3 <= self.n <= 40:
            raise ValueError("need 3 <= n <= 40")


def exact_verdict(L):
    n = len(L)
    par = np.empty(n, np.int64)
    parents(L, par)
    mu, _ = matching_and_degree(par, np.empty(n, np.bool_),
                                np.empty(n, np.int64))
    return decide(list(par), mu)


def make_compute(config):
    """compute(lo, hi) for consecutive shards continues the walk
    instead of starting again from the first tree."""
    walk = {"L": first_tree(config.n), "i": 0}

    def compute(lo, hi):
        if walk["i"] < 0 or walk["i"] > lo:  # cannot go back
            walk["L"], walk["i"] = first_tree(config.n), 0
        decided, found, m, walk["i"] = census(
            walk["L"], walk["i"], lo, hi, config.cap)
        if m > config.cap:
            raise RuntimeError(f"over {config.cap} exact cases")
        verdicts = {"counterexample": [], "holds with equality": []}
        for L in found:  # every tree the bound leaves open
            v = exact_verdict(L)
            if v != "holds":
                verdicts[v].append(L.tolist())
        return {"trees": decided + m, "bound": decided, "exact": m,
                **verdicts}

    return compute


def combine(config, records):
    total = {name: sum(r["result"][name] for r in records)
             for name in ("trees", "bound", "exact")}
    lists = {name: sorted(L for r in records
                          for L in r["result"][name])
             for name in ("counterexample", "holds with equality")}
    if total["trees"] != config.end:
        raise RuntimeError("the walk did not cover every tree")
    result = {"key": key(config), "n": config.n,
              "trees": total["trees"], **lists}
    return {"result": result, "result_sha256": digest(result),
            "config": as_dict(config), "work": total,
            "seconds": round(sum(r["seconds"] for r in records), 3)}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("config")
    p.add_argument("--out", default="runs")
    for name in ("n", "shard"):
        p.add_argument(f"--{name}", type=int)
    p.add_argument("--task", type=int, default=0)
    p.add_argument("--tasks", type=int, default=1)
    p.add_argument("--merge", action="store_true")
    a = p.parse_args(argv)
    given = {n: getattr(a, n) for n in ("n", "shard")
             if getattr(a, n) is not None}
    config = load(TreeConfig, a.config, **given)
    computed, reused = run(config, make_compute(config), a.out,
                           a.task, a.tasks)
    print(f"n = {config.n}, key {key(config)[:12]}: "
          f"{computed} shards computed, {reused} reused")
    if a.merge:
        record = combine(config, merge(config, a.out))
        path = f"{a.out}/{key(config)}/result.json"
        old = read_valid(path)
        if old is None:
            write_once(path, record)
        elif old["result_sha256"] != record["result_sha256"]:
            raise RuntimeError(f"{path} holds a different result")
        r = record["result"]
        print(f"{r['trees']:,} trees; counterexamples: "
              f"{len(r['counterexample'])}; equality cases: "
              f"{len(r['holds with equality'])}")
        print(f"result {record['result_sha256'][:12]}")


if __name__ == "__main__":
    main()
