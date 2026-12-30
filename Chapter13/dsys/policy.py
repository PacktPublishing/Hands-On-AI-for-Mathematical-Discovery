"""Budgets, stopping rules and the level of autonomy, read from a
JSON file so that a run records exactly what it was allowed."""

import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class Policy:
    census: tuple = (3, 16)  # every tree with these sizes
    search: tuple = (17, 24)  # heuristic search beyond them
    support: int = 10  # the critic's quick look: n <= support
    rounds: int = 1  # rounds of the generator
    patience: int = 2  # stop after rounds without a new survivor
    tokens: int = 200_000  # stop when the generator used more
    formal: bool = True  # try Lean on certified refutations
    autonomy: int = 2  # 1, 2 or 3; 0 and 4 are not offered

    def __post_init__(self):
        if self.autonomy not in (1, 2, 3):
            raise ValueError("autonomy must be 1, 2 or 3")

    @classmethod
    def load(cls, path):
        data = json.loads(Path(path).read_text())
        return cls(**{k: tuple(v) if isinstance(v, list) else v
                      for k, v in data.items()})

    def row(self):
        return asdict(self)

    def needs_human(self, level, template=None, approved=()):
        """Level 1: a person admits everything from validated up.
        Level 2: a person approves every formal statement. Level 3:
        a person approves each statement template once."""
        if self.autonomy == 1:
            return level >= 3
        if level < 5:
            return False
        return self.autonomy == 2 or template not in approved
