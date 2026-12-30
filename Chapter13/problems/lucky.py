"""Euler's lucky numbers as a second problem module: primes p for
which n^2 + n + p is prime for every n = 0, ..., p - 2. A claim
names the set of all lucky numbers, as in "lucky = {2, 3, 5}".
The orchestrator, the gates, the ledger and the people are the same
as for trees; only this file is new."""

import re

from sympy import isprime, primepi, primerange


def lucky(p):
    """None if p is lucky, else the first n with n^2 + n + p
    composite and its smallest factor."""
    for n in range(p - 1):
        v = n * n + n + p
        if not isprime(v):
            d = next(d for d in range(2, v) if v % d == 0)
            return n, d
    return None


class Problem:
    name = "lucky"
    library = {}

    def parse(self, text, source=""):
        m = re.fullmatch(r"\s*lucky\s*=\s*\{([\d,\s]*)\}\s*", text)
        if not m:
            raise ValueError(f"not a claim about lucky numbers: "
                             f"{text!r}")
        return frozenset(int(x) for x in m.group(1).split(",")
                         if x.strip())

    def text(self, s):
        return "lucky = {" + ", ".join(map(str, sorted(s))) + "}"

    def key(self, s):
        return self.text(s)

    def size(self, w):
        return w["p"]

    def prompt_scope(self, raw):
        return None

    def first(self, s, lo, hi):
        """A prime in lo..hi where s is wrong, and how many primes
        were looked at."""
        count = 0
        for p in primerange(lo, hi + 1):
            count += 1
            hit = lucky(p)
            if (hit is None) != (p in s):
                if hit is None:
                    return {"p": p, "lucky": True}, count
                return {"p": p, "lucky": False, "n": hit[0],
                        "factor": hit[1]}, count
        return None, count

    def census(self, s, lo, hi):
        w, count = self.first(s, lo, hi)
        return w, count, self.text(s)

    def search(self, s, lo, hi):
        w, count = self.first(s, lo, hi)
        return w, count, self.text(s)

    def certify_census(self, s, lo, hi):
        """A factor for every prime that is not lucky, checked by
        division; trial division for the lucky ones; and the number
        of primes against the prime-counting function."""
        rows, fails = [], []
        for p in primerange(lo, hi + 1):
            hit = lucky(p)
            rows.append((p, hit))
            if (hit is None) != (p in s):
                fails.append(p)
        ok = all(check_row(p, hit) for p, hit in rows)
        expected = int(primepi(hi) - primepi(lo - 1))
        bad = self.first(s, min(fails), min(fails))[0] \
            if fails else None
        return {"claim": self.text(s), "primes": len(rows),
                "complete": ok and len(rows) == expected,
                "fails": len(fails), "undecided": 0,
                "first_fail": bad}

    def certificate(self, s, w):
        return {"claim": self.text(s), **w}

    def check(self, cert):
        """The checker: division for a factor, trial division for
        primality; it shares no code with the producer."""
        s = self.parse(cert["claim"])
        p = cert["p"]
        if not is_prime(p):
            raise ValueError(f"{p} is not prime")
        if cert["lucky"]:
            if p in s:
                return "holds", {}
            ok = all(is_prime(n * n + n + p) for n in range(p - 1))
            return ("fails" if ok else "holds"), {"p": p}
        n, d = cert["n"], cert["factor"]
        v = n * n + n + p
        if n > p - 2 or not 1 < d < v or v % d:
            raise ValueError("not a factor")
        return ("fails" if p in s else "holds"), {
            "p": p, "n": n, "value": v, "factor": d}


def is_prime(v):
    if v < 2:
        return False
    d = 2
    while d * d <= v:
        if v % d == 0:
            return False
        d += 1
    return True


def check_row(p, hit):
    if hit is None:
        return all(is_prime(n * n + n + p) for n in range(p - 1))
    n, d = hit
    v = n * n + n + p
    return 1 < d < v and v % d == 0


STATEMENT = """∀ p : ℕ, p.Prime →
    ((∀ n ≤ p - 2, (n ^ 2 + n + p).Prime) ↔
      p ∈ ({set} : Finset ℕ))"""

LEAN = """import Mathlib.Data.Nat.Prime.Basic
import Mathlib.Data.Finset.Insert
import Mathlib.Tactic.IntervalCases

/-! Claim {cid}: {claim} -/

namespace {cid}

def Claim : Prop :=
  {stmt}

theorem small_prime (v : ℕ) (h : 2 ≤ v ∧ ∀ m < v, m ∣ v → m = 1) :
    v.Prime := Nat.prime_def_lt.2 h

theorem refuted : ¬ Claim := by
  intro h
{proof}

end {cid}

#print axioms {cid}.refuted
"""

PRIME = "small_prime _ ⟨by norm_num, by decide +kernel⟩"


def formalize(s, cert, cid):
    """A Lean refutation: a factor, or a lucky prime the set
    misses. Approving STATEMENT is a new decision for a person."""
    import hashlib
    p = cert["p"]
    members = "{" + ", ".join(map(str, sorted(s))) + "}"
    stmt = STATEMENT.format(set=members)
    if cert["lucky"]:
        proof = (f"  have hp := (h {p} ({PRIME})).1 (by\n"
                 "    intro n hn\n"
                 f"    interval_cases n <;> exact {PRIME})\n"
                 "  simp at hp")
    else:
        n, d = cert["n"], cert["factor"]
        q = (n * n + n + p) // d
        proof = (f"  have hp := (h {p} ({PRIME})).2 (by simp)\n"
                 f"  have := hp {n} (by norm_num)\n"
                 "  exact Nat.not_prime_mul\n"
                 f"    (by norm_num : ({d} : ℕ) ≠ 1)\n"
                 f"    (by norm_num : ({q} : ℕ) ≠ 1)\n"
                 "    (by norm_num at this ⊢; exact this)")
    return {"statement": stmt,
            "source": LEAN.format(cid=cid, claim=f"lucky = "
                                  f"{members}", stmt=stmt,
                                  proof=proof),
            "template": hashlib.sha256(STATEMENT.encode())
            .hexdigest()}
