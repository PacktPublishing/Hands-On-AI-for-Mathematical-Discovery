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
    T = nx.Graph(edges(L))
    inner = sorted((d for _, d in T.degree() if d > 1),
                   reverse=True)
    if len(inner) == 3 and inner[2] == 2:
        return f"D({inner[0] - 1},{inner[1] - 1})"
    return f"inner degrees {inner}"


run = Path(sys.argv[1] if len(sys.argv) > 1 else "runs")
records = sorted((json.loads(p.read_text())
                  for p in run.glob("*/result.json")),
                 key=lambda rec: rec["result"]["n"])
print(" n           trees           bound  exact  found  equal")
for rec in records:
    r, w = rec["result"], rec["work"]
    print(f"{r['n']:>2} {r['trees']:>15,} {w['bound']:>15,} "
          f"{w['exact']:>6} {len(r['counterexample']):>6} "
          f"{len(r['holds with equality']):>6}")
print()
for rec in records:
    r = rec["result"]
    found = ", ".join(shape(L) for L in r["counterexample"])
    print(textwrap.fill(f"{r['n']:>2}: {found or '-'}", 66,
                        subsequent_indent="    "))
