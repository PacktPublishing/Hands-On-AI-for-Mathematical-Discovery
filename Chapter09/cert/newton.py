"""Interval Newton: prove that a ball contains exactly one zero of a
function, or none. Here f maps a ball X to a pair of balls that
contain f(x) and f'(x) for every x in X."""

from flint import arb, ctx


def newton_step(f, X):
    """N(X) = m - f(m) / f'(X). Every zero of f in X lies in N(X).
    If N(X) misses X, X has no zero; if N(X) lies in X, X has
    exactly one. The slope f'(X) must not contain 0."""
    m = X.mid()
    return m - f(m)[0] / f(X)[1]


def isolate(f, a, b, tol):
    """All zeros of f in [a, b]. Returns (proven, undecided, count
    of pieces). Each proven ball contains exactly one zero; every
    zero in [a, b] lies in a proven or in an undecided ball."""
    proven, undecided, pieces = [], [], 0
    todo = [(float(a), float(b))]
    while todo:
        lo, hi = todo.pop()
        pieces += 1
        X = arb(lo).union(arb(hi))
        value, slope = f(X)
        if not value.contains(0):
            continue  # no zero here
        if not slope.contains(0):
            N = newton_step(f, X)
            if not N.overlaps(X):
                continue  # no zero here
            if X.contains(N):
                if not any(Y.contains(N) for Y, _ in proven):
                    proven.append((X, N))
                continue  # exactly one zero, now on the list
        if hi - lo < tol:
            undecided.append(X)
            continue
        m = (lo + hi) / 2
        todo += [(m, hi), (lo, m)]
    balls = [N for _, N in proven]
    for i, N in enumerate(balls):  # disjoint balls, distinct zeros
        if any(N.overlaps(M) for M in balls[:i]):
            raise ValueError("overlapping balls: use a smaller tol")
    return balls, undecided, pieces


def refine(f, X, bits):
    """Shrink a proven ball at the given precision, step by step,
    until it stops shrinking. Returns all balls on the way."""
    old, steps = ctx.prec, [X]
    try:
        ctx.prec = bits
        while True:
            N = newton_step(f, steps[-1])
            if not 2 * N.rad() < steps[-1].rad():
                return steps
            steps.append(N)
    finally:
        ctx.prec = old


def with_slope(p):
    """A FLINT polynomial and its derivative, as f above."""
    dp = p.derivative()
    return lambda x: (p(x), dp(x))


def distinct_zeros(p):
    """The polynomial with the same zeros as p, each of them simple:
    p divided by the greatest common divisor of p and p'. Exact
    integer arithmetic."""
    return p // p.gcd(p.derivative())
