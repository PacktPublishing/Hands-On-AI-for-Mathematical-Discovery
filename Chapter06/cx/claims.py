"""What a search component returns (Chapter 4): a counterexample, a
completed report, or a failure. Nothing else counts as evidence."""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Claim:
    name: str
    statement: str
    domain: str


@dataclass(frozen=True)
class Counterexample:
    claim: str
    witness: dict  # enough to rebuild the object exactly
    checks: tuple  # independent checks it has passed


@dataclass(frozen=True)
class Report:
    """A finished search that found no counterexample."""
    claim: str
    space: str  # what was covered, stated precisely
    objects: int  # how many objects were decided
    undecided: int = 0  # resolved by exact arithmetic, see text
    notes: tuple = field(default_factory=tuple)


@dataclass(frozen=True)
class Failure:
    claim: str
    reason: str  # timeout, limit, crash: no evidence either way


AOUCHICHE_HANSEN = Claim(
    name="aouchiche-hansen-2010",
    statement="lambda_1(G) + mu(G) >= sqrt(n - 1) + 1",
    domain="connected graphs on n >= 3 vertices")
