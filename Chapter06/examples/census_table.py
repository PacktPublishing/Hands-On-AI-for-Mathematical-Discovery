"""One line per merged census in a run directory, and the shape of
every counterexample: D(a,b) is a double broom, two stars with a
and b leaves whose centers share a neighbor."""

import json
import sys
import textwrap
from pathlib import Path

sys.path.insert(0, ".")
import networkx as nx

from cx.trees import edges


def shape(L):
    """D(a,b,...): stars with a, b, ... leaves in a row, each center
    joined to the next through one vertex; S(a,b): two stars whose
    centers are adjacent."""
    T = nx.Graph(edges(L))
    inner = T.subgraph(v for v in T if T.degree(v) > 1)
    leaves = {v: T.degree(v) - inner.degree(v) for v in inner}
    ends = [v for v in inner if inner.degree(v) <= 1]
    if max(d for _, d in inner.degree()) <= 2 and len(ends) == 2:
        path = nx.shortest_path(inner, *ends)
        seq = [leaves[v] for v in path]
        seq = max(seq, seq[::-1])
        if len(seq) == 2 and min(seq) > 0:
            return f"S({seq[0]},{seq[1]})"
        if all(s == 0 for s in seq[1::2]) and all(seq[0::2]):
            return "D(" + ",".join(map(str, seq[0::2])) + ")"
    return f"inner degrees {sorted(dict(inner.degree()).values())}"


run = Path(sys.argv[1] if len(sys.argv) > 1 else "runs")
records = sorted((json.loads(p.read_text())
                  for p in run.glob("*/result.json")),
                 key=lambda rec: rec["result"]["n"])
print(" n           trees           bound  exact  found  equal"
      "   cpu s")
for rec in records:
    r, w = rec["result"], rec["work"]
    print(f"{r['n']:>2} {r['trees']:>15,} {w['bound']:>15,} "
          f"{w['exact']:>6} {len(r['counterexample']):>6} "
          f"{len(r['holds with equality']):>6} "
          f"{rec['seconds']:>7,.0f}")
print()
for rec in records:
    r = rec["result"]
    found = ", ".join(shape(L) for L in r["counterexample"])
    print(textwrap.fill(f"{r['n']:>2}: {found or '-'}", 66,
                        subsequent_indent="    "))
