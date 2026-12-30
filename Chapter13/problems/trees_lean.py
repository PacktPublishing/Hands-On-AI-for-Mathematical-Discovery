"""Lean statements and proofs for refuted claims about lambda_1,
mu and n, on top of the library of Chapter 10. The statement comes
from a template that a person approves once; the proof comes from
the certificate of Chapter 9: a vector for lambda_1 <= P/Q, a
cover and a matching for mu, and rational bounds on square roots."""

import hashlib
import inspect
from fractions import Fraction
from math import isqrt

from cg.expr import parse

FORMAL = {"n": "(n : ℝ)", "lambda1": "lambdaOne (treeOn n p)",
          "mu": "(matchingNumber (treeOn n p) : ℝ)"}
SHAPES = {"lambda1": "{l}", "lambda1^2": "{l} ^ 2",
          "lambda1 + mu": "{l} + {m}"}


def lean(t, env):
    """The expression tree t as a Lean term over ℝ."""
    if isinstance(t, float):
        q = Fraction(repr(t))
        return (f"({q.numerator} : ℝ)" if q.denominator == 1
                else f"(({q.numerator} : ℝ) / {q.denominator})")
    if isinstance(t, str):
        if t not in env:
            raise KeyError(t)
        return env[t]
    if t[0] == "neg":
        return f"(-{lean(t[1], env)})"
    if t[0] == "sqrt":
        return f"√({lean(t[1], env)})"
    if t[0] == "^":
        k = t[2]
        if not (isinstance(k, float) and k.is_integer() and k > 0):
            raise KeyError("a power that is not a natural number")
        return f"{lean(t[1], env)} ^ {int(k)}"
    return f"({lean(t[1], env)} {t[0]} {lean(t[2], env)})"


def statement(c):
    """The claim for every tree with n >= 3 vertices, given by a
    parent function p with p i < i, as a Lean proposition."""
    return ("∀ (n : ℕ) (p : ℕ → ℕ), 3 ≤ n →\n"
            "    (∀ i < n, 0 < i → p i < i) →\n"
            f"    {lean(parse(c.rhs), FORMAL)} ≤\n"
            f"      {lean(parse(c.lhs), FORMAL)}")


def template():
    """SHA-256 of the code that writes statements: approving the
    template approves exactly this code."""
    src = inspect.getsource(lean) + inspect.getsource(statement)
    return hashlib.sha256((src + repr(FORMAL)).encode()).hexdigest()


def roots(t, env):
    """The arguments of every sqrt in t, as numbers."""
    if isinstance(t, tuple):
        found = [r for a in t[1:] for r in roots(a, env)]
        if t[0] == "sqrt":
            found.append(value(t[1], env))
        return found
    return []


def value(t, env):
    if isinstance(t, float):
        return Fraction(repr(t))
    if isinstance(t, str):
        return env[t]
    a = value(t[1], env)
    if t[0] == "neg":
        return -a
    if t[0] == "sqrt":
        raise ValueError("nested square roots")
    b = value(t[2], env)
    if t[0] == "^":
        return a ** int(b)
    return {"+": a + b, "-": a - b, "*": a * b, "/": a / b}[t[0]]


def bounds(q, digits=6):
    """Rationals lo <= sqrt(q) <= hi, as Lean facts."""
    s = 10 ** digits
    lo = Fraction(isqrt(int(q * s * s)), s)
    hi = lo + Fraction(1, s)

    def num(f):
        return (f"({f.numerator} : ℝ)" if f.denominator == 1
                else f"({f.numerator} / {f.denominator} : ℝ)")
    r = num(q)
    return [(f"{num(lo)} ≤ √{r}",
             "(Real.le_sqrt (by norm_num) (by norm_num)).2"
             " (by norm_num)"),
            (f"√{r} ≤ {num(hi)}",
             "Real.sqrt_le_iff.2 ⟨by norm_num, by norm_num⟩")]


def finset(vs):
    return "{" + ", ".join(map(str, sorted(vs))) + "}"


def formalize(c, cert, cid):
    """{'statement', 'source', 'template'} or {'unsupported'}."""
    if c.sense != ">=" or c.lhs.replace(" ", "") not in {
            s.replace(" ", "") for s in SHAPES}:
        return {"unsupported": f"shape {c.lhs} {c.sense}"}
    try:
        stmt = statement(c)
    except KeyError as e:
        return {"unsupported": f"no formal definition of {e}"}
    par = cert["parents"]
    n, x = len(par), [float.fromhex(t) for t in cert["vector"]]
    xs = [max(1, round(v * 10 ** 6 / max(x))) for v in x]
    ratio = max(Fraction(sum(xs[w] for w in range(n)
                             if par[w] == v or par[v] == w), xs[v])
                for v in range(n))
    P, Q = ratio.numerator, ratio.denominator
    M = [v for v, _ in cert["matching"]]
    m = len(M)
    env = {"n": Fraction(n), "mu": Fraction(m)}
    facts = [f for q in roots(parse(c.rhs), env) for f in bounds(q)]
    num = {"n": f"((({n} : ℕ)) : ℝ)", "mu": f"((({m} : ℕ)) : ℝ)"}
    rhs = lean(parse(c.rhs), num)
    shape = next(v for s, v in SHAPES.items()
                 if s.replace(" ", "") == c.lhs.replace(" ", ""))
    top = shape.format(l=f"(({P} : ℝ) / {Q})", m=f"({m} : ℝ)")
    mono = {"{l}": "h2", "{l} ^ 2": "pow_le_pow_left₀ h3 h2 2",
            "{l} + {m}": "by push_cast; linarith"}[shape]
    lhs_inst = shape.format(l=f"lambdaOne (treeOn {n} par)",
                            m=f"((({m} : ℕ)) : ℝ)")
    src = SOURCE.format(
        cid=cid, claim=f"{c.lhs} {c.sense} {c.rhs}", stmt=stmt,
        n=n, par=[0] + par[1:], x=xs, P=P, Q=Q, m=m,
        cover=finset(cert["cover"]), M=finset(M),
        facts="\n".join(f"    have s{i} : {a} := {b}"
                        for i, (a, b) in enumerate(facts)),
        rhs=rhs, top=top, mono=mono, lhs=lhs_inst,
        rw="  rw [mu_eq] at h1\n" if "mu" in c.lhs + c.rhs else "")
    return {"statement": stmt, "source": src,
            "template": template()}


SOURCE = """import Discovery.Eigenvalue
import Discovery.Matching
import Discovery.Tree

/-! Claim {cid}: {claim} -/

namespace {cid}

def Claim : Prop :=
  {stmt}

def par (v : ℕ) : ℕ := {par}.getD v 0
def x (v : ℕ) : ℕ := {x}.getD v 1

theorem row : ∀ v : Fin {n},
    {Q} * ∑ w ∈ (treeOn {n} par).neighborFinset v, x w
      ≤ {P} * x v := by decide +kernel

theorem lam : lambdaOne (treeOn {n} par) ≤ ({P} : ℝ) / {Q} := by
  refine lambdaOne_le _ (fun v : Fin {n} => (x v : ℝ)) _ ?_ ?_
  · have pos : ∀ v : Fin {n}, 0 < x v := by decide +kernel
    exact fun v => by exact_mod_cast pos v
  · intro v
    have h : ({Q} : ℝ) * ∑ w ∈ (treeOn {n} par).neighborFinset v,
        (x w : ℝ) ≤ {P} * x v := by exact_mod_cast row v
    rw [div_mul_eq_mul_div, le_div_iff₀ (by norm_num)]
    linarith

theorem mu_eq : matchingNumber (treeOn {n} par) = {m} := by
  apply le_antisymm
  · exact matchingNumber_le {cover} (by decide +kernel)
  · have h := card_le_matchingNumber (G := treeOn {n} par)
      (fun v => Fin.ofNat {n} (par v)) {M}
      (by decide +kernel) (by decide +kernel)
    have c : ({M} : Finset (Fin {n})).card = {m} := by decide
    rwa [c] at h

theorem refuted : ¬ Claim := by
  intro h
  have h1 := h {n} par (by norm_num) (by decide +kernel)
{rw}  have h2 := lam
  have h3 := lambdaOne_nonneg (treeOn {n} par)
  have h4 : {lhs} ≤ {top} := {mono}
  have key : {top} < {rhs} := by
{facts}
    norm_num at *
    all_goals nlinarith
  norm_num at h1 h4 key
  linarith

end {cid}

#print axioms {cid}.refuted
"""
