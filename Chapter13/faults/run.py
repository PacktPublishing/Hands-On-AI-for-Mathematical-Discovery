"""Run the benchmark once per fault and record what noticed it.
Usage: python -m faults.run RUNS_FOLDER [F1 F2 ...]"""

import collections
import json
import sys
from contextlib import nullcontext
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]
                       / "examples"))

from common import (MODEL, Benchmark, bounds,  # noqa: E402
                    system)
from bench.claims import REPLIES  # noqa: E402
from bench.evaluate import score  # noqa: E402
from dsys.generate import BoundReader, Model  # noqa: E402
from faults.catalog import FAULTS  # noqa: E402
from problems.trees import llm_prompt  # noqa: E402

HERE = Path(__file__).resolve().parents[1]


class Rows:  # all trees up to n = 20, from the cache of Chapter 7
    def __init__(self):
        import numpy as np
        from dsys.book import ROOT
        d = ROOT / "Chapter07" / "data"
        self.rows = np.vstack([np.load(d / "trees-3-16.npy"),
                               np.load(d / "trees-17-20.npy")])


def model_generator(top, table):
    """The first reply of Chapter 7 again, behind a prompt with
    data up to n = top."""
    reply = json.loads(open(REPLIES).readline())["reply"]
    return Model(lambda messages, seed: (reply, 0),
                 lambda fb: llm_prompt(table, fb, top),
                 BoundReader(bounds, MODEL))


def strict_bounds(reply):
    return [f for f in bounds(reply) if " " not in f]


def run(name, root):
    """The orchestrator of one run, clean (name None) or faulty."""
    fault = FAULTS.get(name, (None, None, None))[2]
    with (fault() if fault else nullcontext()):
        if name in ("F8", "F8-clean"):
            o = system(root, formal=False)
            top = 20 if name == "F8" else 16
            table = Rows() if top == 20 else o.p.table
            o.gen = model_generator(top, table)
        elif name == "F9":
            o = system(root, generator=Benchmark(
                BoundReader(strict_bounds, MODEL)))
        else:
            o = system(root)
        o.run()
    return o


def summary(o, labels):
    cards = collections.Counter(k["kind"] for k in o.cards)
    refused = collections.Counter(
        r["why"] for e in o.ledger.entries
        for r in e["out"].get("refused", []))
    table = {r["claim"]: (r["verdict"], r["level"])
             for r in o.table()}
    s = score(o, labels["labels"], labels["checked_to"])
    withdrawn = sum(len(k["withdrawn"]) for k in o.claims.values())
    return {"claims": len(table), "cards": dict(cards),
            "withdrawn": withdrawn,
            "refused": dict(refused),
            "disputed": sum(v == "disputed"
                            for v, _ in table.values()),
            "contradicted": s["contradicted"],
            "refuted_in_reach": s["refuted_of_those"],
            "table": table}


def main(folder, names):
    labels = json.loads((HERE / "bench" / "labels.json").read_text())
    out = {}
    for name in ["clean", "F8-clean"] + names:
        o = run(name, Path(folder) / name)
        out[name] = summary(o, labels)
        print(name, {k: v for k, v in out[name].items()
                     if k != "table"}, flush=True)
    (Path(folder) / "faults.json").write_text(
        json.dumps(out, indent=1, sort_keys=True))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:] or list(FAULTS))
