"""The checker for a counterexample certificate. It recomputes the
integer invariants with its own code, accepts mu, alpha and gamma
only with a matching certificate, and encloses lambda_1 in a ball
(Chapter 9). Imports: python-flint, the checkers of Chapter 9, and
the grammar of Chapter 7 that defines what a claim means."""

from collections import deque
from fractions import Fraction

from cert.check import check_matching, collatz_wielandt
from cg.expr import parse
from flint import arb


def neighbours(par):
    adj = [[] for _ in par]
    for v in range(1, len(par)):
        adj[v].append(par[v])
        adj[par[v]].append(v)
    return adj


def far(adj, s):
    dist = [-1] * len(adj)
    dist[s], queue = 0, deque([s])
    while queue:
        u = queue.popleft()
        for w in adj[u]:
            if dist[w] < 0:
                dist[w] = dist[u] + 1
                queue.append(w)
    return max(range(len(adj)), key=dist.__getitem__), max(dist)


def integers(par):
    """n, leaves, Delta, diam and wiener, without Chapter 7."""
    n, adj = len(par), neighbours(par)
    size = [1] * n  # subtree sizes; parents come before children
    for v in range(n - 1, 0, -1):
        size[par[v]] += size[v]
    deg = [len(a) for a in adj]
    end, _ = far(adj, 0)  # the far end of a longest path
    return {"n": n, "leaves": deg.count(1), "Delta": max(deg),
            "diam": far(adj, end)[1],
            "wiener": sum(size[v] * (n - size[v])
                          for v in range(1, n))}


def alpha(par, independent, mu):
    """An independent set I with |I| + mu = n: alpha <= n - mu,
    because each edge of a maximum matching holds at most one
    vertex of I, so alpha = |I|."""
    s = set(independent)
    if any(v in s and par[v] in s for v in range(1, len(par))):
        raise ValueError("the set is not independent")
    if len(s) + mu != len(par):
        raise ValueError("independent set too small")
    return len(s)


def gamma(par, dominating, packing):
    """A dominating set D and a packing P (closed neighbourhoods
    pairwise disjoint) of the same size: every closed
    neighbourhood of P needs its own vertex of D, so gamma = |D|."""
    adj = neighbours(par)
    closed = [set(a) | {v} for v, a in enumerate(adj)]
    d = set(dominating)
    if any(not closed[v] & d for v in range(len(par))):
        raise ValueError("the set does not dominate")
    hit = [w for v in packing for w in closed[v]]
    if len(hit) != len(set(hit)):
        raise ValueError("the packing overlaps")
    if len(d) != len(set(packing)):
        raise ValueError("dominating set and packing differ")
    return len(d)


def ev(t, env):
    if isinstance(t, float):
        q = Fraction(repr(t))  # "0.3" means 3/10
        return arb(q.numerator) / q.denominator
    if isinstance(t, str):
        return env[t]
    if t[0] == "neg":
        return -ev(t[1], env)
    if t[0] == "sqrt":
        return ev(t[1], env).sqrt()
    a, b = ev(t[1], env), ev(t[2], env)
    if t[0] == "^":
        k = t[2]
        return a ** int(k) if k.is_integer() else a ** b
    return {"+": a + b, "-": a - b, "*": a * b, "/": a / b}[t[0]]


def check(claim, cert):
    """'fails', 'holds' or 'undecided' on the tree of the
    certificate, and the values; ValueError if it is invalid."""
    par = cert["parents"]
    if par[0] != -1 or any(not 0 <= par[v] < v
                           for v in range(1, len(par))):
        raise ValueError("not a parent list of a tree")
    x = [float.fromhex(t) for t in cert["vector"]]
    lo, hi = collatz_wielandt(par, x)
    mu = check_matching(par, [tuple(e) for e in cert["matching"]],
                        cert["cover"])
    values = integers(par) | {
        "mu": mu, "alpha": alpha(par, cert["independent"], mu),
        "gamma": gamma(par, cert["dominating"], cert["packing"])}
    env = {k: arb(v) for k, v in values.items()}
    env["lambda1"] = lo.union(hi)
    lhs = ev(parse(claim["lhs"]), env)
    rhs = ev(parse(claim["rhs"]), env)
    gap = lhs - rhs if claim["sense"] == ">=" else rhs - lhs
    verdict = ("fails" if gap < 0 else "holds" if gap > 0
               else "undecided")
    return verdict, values | {"lambda1": str(env["lambda1"]),
                              "gap": str(gap)}
