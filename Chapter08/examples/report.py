"""Summarize recorded runs: what happened to the samples, how the
best score grew, how many distinct programs each run found, and
whether its best program holds up on sizes it never saw, checked by
the strict evaluator and by an independent second computation. Each
summary is printed and saved as report.txt in the run's folder."""

import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, ".")
from ps import sandbox
from ps.evaluate import HELD_OUT, SIZES, evaluate, independent_value
from ps.search import signature
from ps.trees import is_tree, lambda1, matching_number


def report(folder):
    log = (folder / "samples.jsonl").read_text()
    recs = [json.loads(line) for line in log.splitlines()]
    cfg = json.loads((folder / "config.json").read_text())
    kind = "strict" if cfg["strict"] else "weak"
    rounds = {r["start"]: r["time"] for r in recs}
    yield f"== {folder.name}: {cfg['islands']} island(s), {kind}"
    yield (f"  {len(recs)} samples, "
           f"{sum(r['tokens'] for r in recs):,} completion tokens, "
           f"{sum(rounds.values()) / 60:.0f} min")
    status = Counter(r["status"].split(":")[0] for r in recs)
    for s, c in status.most_common():
        yield f"  {c:>5}  {s}"
    best, curve = 0.0, []
    for r in recs:
        best = max(best, r.get("score") or 0.0)
        if r["sample"] in (100, 250, 500, 1000, 2000, len(recs)):
            curve.append(f"{r['sample']}: {best:.4f}")
    yield "  best score after"
    yield "    " + ", ".join(curve)
    ok = [r for r in recs if r.get("score") is not None]
    sigs = {signature({int(n): v for n, v in r["values"].items()})
            for r in ok}
    yield f"  {len(sigs)} distinct programs (by their values)"
    above = [r["sample"] for r in ok if r["score"] > 1]
    if above:
        yield f"  {len(above)} scores above 1, impossible for trees"
        yield f"  the first at sample {above[0]}"
    if not ok:
        return
    top = max(ok, key=lambda r: r["score"])
    (folder / "best.py").write_text(top["code"] + "\n")
    out, error, _ = sandbox.run(top["code"], SIZES + HELD_OUT)
    if error:
        yield f"  best program: score {top['score']:.4f}; {error}"
        return
    yield f"  best program: score {top['score']:.4f}"
    for label, sizes in (("scored", SIZES), ("held-out", HELD_OUT)):
        r = evaluate(out, sizes)
        score = "" if r.score is None else f" {r.score:.4f}"
        yield f"    {label} sizes, strict: {r.status}{score}"
    n = HELD_OUT[-1]
    if is_tree(out[n], n):
        yield (f"    n = {n}: lambda1 + mu = "
               f"{lambda1(out[n]) + matching_number(out[n]):.6f}")
        yield (f"    {'independently:':<25}"
               f"{independent_value(out[n]):.6f}")


for folder in map(Path, sys.argv[1:]):
    lines = list(report(folder))
    (folder / "report.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
