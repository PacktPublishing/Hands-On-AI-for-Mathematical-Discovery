"""Nine faults, one for each failure that an earlier chapter met
in its own code. Each is a context manager that breaks the system
in one place; the runner records what notices it."""

from contextlib import contextmanager
from unittest import mock

import problems.trees as trees
import problems.trees_lean as lean
from cg.expr import evaluate, parse
from dsys import formal
from dsys.critic import Critic


@contextmanager
def stale_cache():
    """Ch. 5: results cached by the range alone, not by the claim."""
    memo, real = {}, trees.Problem.census

    def census(self, c, lo, hi):
        if (lo, hi) not in memo:
            memo[lo, hi] = real(self, c, lo, hi)
        return memo[lo, hi]
    with mock.patch.object(trees.Problem, "census", census):
        yield


@contextmanager
def short_table():
    """Ch. 6: a table that stopped before its last size."""
    real = trees.Table.__init__

    def init(self, lo, hi, folder="data"):
        real(self, lo, hi, folder)
        keep = self.rows[:, 0] < hi
        self.rows, self.par = self.rows[keep], self.par[keep]
        self.lam = self.lam[keep]
    with mock.patch.object(trees.Table, "__init__", init):
        yield


@contextmanager
def no_duplicates_test():
    """Ch. 7: a critic that never finds a duplicate."""
    real = Critic.review

    def review(self, text, source):
        verdict, key, c, lib = real(self, text, source)
        return ("accepted" if verdict == "duplicate" else verdict,
                key, c, lib)
    with mock.patch.object(Critic, "review", review):
        yield


def flipped_gaps(c, cols):  # '>=' where '<=' was meant
    lhs = evaluate(parse(c.lhs), cols)
    rhs = evaluate(parse(c.rhs), cols)
    return lhs - rhs if c.sense == "<=" else rhs - lhs


@contextmanager
def one_character():
    """Ch. 8: an evaluator with one wrong character."""
    with mock.patch.object(trees, "gaps", flipped_gaps):
        yield


@contextmanager
def zero_tolerance():
    """Ch. 9: floating point decides the ties."""
    with mock.patch.object(trees, "TOL", 0.0):
        yield


def statement_without_domain(c):
    return ("∀ (n : ℕ) (p : ℕ → ℕ),\n"
            "    (∀ i < n, 0 < i → p i < i) →\n"
            f"    {lean.lean(parse(c.rhs), lean.FORMAL)} ≤\n"
            f"      {lean.lean(parse(c.lhs), lean.FORMAL)}")


@contextmanager
def lost_domain():
    """Ch. 10: a 'simpler' template that drops 3 <= n."""
    src = lean.SOURCE.replace("par (by norm_num) (by decide",
                              "par (by decide")
    with mock.patch.object(lean, "statement",
                           statement_without_domain), \
            mock.patch.object(lean, "SOURCE", src):
        yield


@contextmanager
def strict_judge():
    """Ch. 10: a judge that fails every proof Lean comments on."""
    real = formal.check

    def check(source, name, timeout=600):
        status, out = real(source, name, timeout)
        lines = [s for s in out.splitlines()
                 if "depends on axioms" not in s]
        return ("failed" if any(s.strip() for s in lines)
                else status), out
    with mock.patch.object(formal, "check", check):
        yield


FAULTS = {"F1": ("cache key without the claim", 5, stale_cache),
          "F2": ("table without its last size", 6, short_table),
          "F3": ("critic without duplicate test", 7,
                 no_duplicates_test),
          "F4": ("one wrong character in the evaluator", 8,
                 one_character),
          "F5": ("tolerance zero for ties", 9, zero_tolerance),
          "F6": ("template without 3 <= n", 10, lost_domain),
          "F7": ("judge that fails on any Lean output", 10,
                 strict_judge),
          "F8": ("prompt with data up to n = 20", 11, None),
          "F9": ("reader that drops bounds with spaces", 12, None)}
