"""A conjecture as a record: the claim, where it came from, the data
it was guessed from, and what has happened to it since."""

import json
from dataclasses import asdict, dataclass, field

import numpy as np

from .expr import evaluate, parse
from .table import columns, tree_at

TOL = 1e-9


@dataclass
class Conjecture:
    lhs: str                 # "lambda1^2"
    sense: str               # "<=" or ">="
    rhs: str                 # "(n + 2*mu - 3)/mu"
    source: str              # "miner", "gp seed 4", a model name
    data: str                # "all trees, 3 <= n <= 16"
    touch: int = 0           # objects in the data with equality
    status: str = "open"
    witness: list = field(default_factory=list)  # first failure

    def statement(self):
        return f"{self.lhs} {self.sense} {self.rhs}"


def gaps(c, cols):
    """rhs - lhs for '>=' and lhs - rhs for '<=': negative exactly
    where the conjecture fails."""
    lhs = evaluate(parse(c.lhs), cols)
    rhs = evaluate(parse(c.rhs), cols)
    return lhs - rhs if c.sense == ">=" else rhs - lhs


def test(c, table, label):
    """Check c on every row of table and record the outcome; label
    names the data, as in 'all trees, 17 <= n <= 20'."""
    g = gaps(c, columns(table))
    bad = np.flatnonzero(~(g >= -TOL))  # nan counts as a failure
    if len(bad) == 0:
        c.status = f"holds on {label}"
    else:
        row = int(bad[0])
        c.status = (f"fails at n = {int(table[row, 0])} "
                    f"({len(bad):,} objects)")
        c.witness = tree_at(table, row)
    return c


def save(records, path):
    with open(path, "w") as f:
        for c in records:
            f.write(json.dumps(asdict(c)) + "\n")
