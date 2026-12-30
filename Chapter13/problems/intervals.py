"""Interval arithmetic on whole columns. Every operation rounds
its result outward by one unit in the last place, which is enough
because IEEE arithmetic rounds +, -, *, / and sqrt correctly; exp
and log are widened by four units."""

import numpy as np

from cg.expr import parse

DOWN, UP = -np.inf, np.inf


def widen(a, b, ulps=1):
    for _ in range(ulps):
        a, b = np.nextafter(a, DOWN), np.nextafter(b, UP)
    return a, b


def mul(x, y):
    p = [x[i] * y[j] for i in (0, 1) for j in (0, 1)]
    return widen(np.minimum.reduce(p), np.maximum.reduce(p))


def power(x, k):
    a, b = x
    if float(k).is_integer() and k >= 1:
        out = x
        for _ in range(int(k) - 1):
            out = mul(out, x)
        if int(k) % 2 == 0:  # an even power is not negative
            out = (np.where((a < 0) & (b > 0), 0.0, out[0]),
                   out[1])
        return out
    ok = a > 0  # x^k = exp(k log x) for x > 0 only
    with np.errstate(all="ignore"):
        lo, hi = widen(np.log(np.where(ok, a, np.nan)),
                       np.log(np.where(ok, b, np.nan)), 4)
        lo, hi = (k * lo, k * hi) if k > 0 else (k * hi, k * lo)
        return widen(np.exp(lo), np.exp(hi), 4)


def ev(t, env):
    """Interval [lower, upper] of the expression tree t."""
    if isinstance(t, float):
        return widen(np.float64(t), np.float64(t))  # 0.3 is inexact
    if isinstance(t, str):
        return env[t]
    op = t[0]
    if op == "neg":
        a, b = ev(t[1], env)
        return -b, -a
    if op == "sqrt":
        a, b = ev(t[1], env)
        with np.errstate(all="ignore"):
            return widen(np.sqrt(np.where(a < 0, np.nan, a)),
                         np.sqrt(b))
    x = ev(t[1], env)
    if op == "^":
        if not isinstance(t[2], float):  # leave x^n to exact
            nan = np.full_like(np.asarray(x[0], float), np.nan)
            return nan, nan
        return power(x, t[2])
    y = ev(t[2], env)
    if op == "+":
        return widen(x[0] + y[0], x[1] + y[1])
    if op == "-":
        return widen(x[0] - y[1], x[1] - y[0])
    if op == "*":
        return mul(x, y)
    zero = (y[0] <= 0) & (y[1] >= 0)  # never divide by an interval
    with np.errstate(all="ignore"):  # that contains zero
        q = mul(x, widen(1 / y[1], 1 / y[0]))
    return (np.where(zero, np.nan, q[0]),
            np.where(zero, np.nan, q[1]))


def gap_interval(c, cols, lam):
    """Interval of rhs - lhs (sense '<=') or lhs - rhs ('>='), for
    every row: negative exactly where the claim fails. nan marks a
    row that the arithmetic cannot decide."""
    env = {x: (v, v) for x, v in cols.items()}
    env["lambda1"] = (lam[:, 0], lam[:, 1])
    lhs, rhs = ev(parse(c.lhs), env), ev(parse(c.rhs), env)
    if c.sense == ">=":
        a, b = lhs[0] - rhs[1], lhs[1] - rhs[0]
    else:
        a, b = rhs[0] - lhs[1], rhs[1] - lhs[0]
    a, b = widen(a, b)
    return (np.nan_to_num(a, nan=-np.inf),
            np.nan_to_num(b, nan=np.inf))
