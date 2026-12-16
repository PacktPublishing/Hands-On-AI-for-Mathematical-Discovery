"""Integer sequences from the census of Chapter 6: look them up in a
local copy of the OEIS, and explain the counts of double-broom
counterexamples with the closed form from cg.chains."""

import sys
import textwrap
from collections import Counter
from pathlib import Path

sys.path.insert(0, ".")
from cg.chains import broom_counterexamples
from cg.envelope import census, shape
from cg.table import cached_table

counts = Counter(cached_table(16)[:, 0].astype(int))
results = census()
trees = [counts[n] for n in range(3, 17)]
trees += [results[n][0] for n in range(17, 21)]
total = [len(results[n][1]) for n in range(18, 31)]
brooms = [sum(shape(L).count(",") == 1 and shape(L)[0] == "D"
              for L in results[n][1]) for n in range(18, 31)]
formula = [len(broom_counterexamples(n)) for n in range(18, 61)]
for label, terms in (("trees, n = 3..20", trees),
                     ("counterexamples, n = 18..30", total),
                     ("of them D(a,b)", brooms),
                     ("formula for D(a,b), n = 18..60", formula)):
    print(textwrap.fill(f"{label}: {terms}", 66,
                        subsequent_indent="    "))

if Path("data/stripped.gz").exists():
    from cg.oeis import load, load_names, lookup
    seqs, names = load(), load_names()
    print(f"\nOEIS: {len(seqs):,} sequences")
    for label, terms in (("trees", trees),
                         ("counterexamples", total),
                         ("D(a,b) counterexamples", formula)):
        print(label)
        lookup(seqs, terms, names)
