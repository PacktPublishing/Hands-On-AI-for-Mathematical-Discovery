"""Evidence with a verdict, a level, and a scope. Chapter 4 put a
refutation at level -1 of the same scale; here a refutation has a
strength of its own, and every record says what it covers."""

from dataclasses import asdict, dataclass
from enum import IntEnum


class Level(IntEnum):  # the levels of Chapter 4
    PROPOSED = 0
    SUPPORTED = 1  # consistent with the data it came from
    SURVIVED_SEARCH = 2  # no counterexample in a stated search
    VALIDATED = 3  # checked in floating point
    CERTIFIED = 4  # exact or certified computation
    FORMALLY_VERIFIED = 5  # machine-checked, statement approved


@dataclass(frozen=True)
class Evidence:
    verdict: str  # "holds" or "fails"
    level: Level
    scope: dict  # {"n": [3, 16], "all": True}, {"tree": [...]}
    by: str  # the component that produced it
    checked_by: str = ""  # the component that checked it
    artifact: str = ""  # SHA-256 of the stored artifact

    def row(self):
        return asdict(self) | {"level": int(self.level)}


def status(evidence):
    """The verdict a list of evidence supports: a refutation at
    level 4 or more wins; otherwise the strongest support."""
    fails = [e for e in evidence if e.verdict == "fails"
             and e.level >= Level.CERTIFIED]
    if fails:
        return "refuted", max(e.level for e in fails)
    holds = [e for e in evidence if e.verdict == "holds"]
    if holds:
        return "holds", max(e.level for e in holds)
    return "open", Level.PROPOSED
