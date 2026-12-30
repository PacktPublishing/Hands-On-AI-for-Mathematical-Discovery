"""Inequalities between invariants of trees, the problem of
Chapters 6 to 10, as a problem module. Everything mathematical is
borrowed: trees from Chapter 6, invariants, parser and records from
Chapter 7, certificates from Chapter 9."""

from pathlib import Path

from dsys import book

book.use()

import numpy as np  # noqa: E402
from cert.certificates import (  # noqa: E402
    matching_certificate, perron_vector)
from cert.check import collatz_wielandt  # noqa: E402
from cg.expr import parse  # noqa: E402
from cg.invariants import NAMES, invariants  # noqa: E402
from cg.record import TOL, Conjecture, gaps  # noqa: E402
from cx.trees import parents, trees  # noqa: E402

from problems.intervals import gap_interval  # noqa: E402

COUNTS = {3: 1, 4: 2, 5: 3, 6: 6, 7: 11, 8: 23, 9: 47, 10: 106,
          11: 235, 12: 551, 13: 1301, 14: 3159, 15: 7741,
          16: 19320, 17: 48629, 18: 123867, 19: 317955,
          20: 823065}  # free trees, OEIS A000055


def claim(text, source="", data=""):
    """A claim 'lhs >= rhs' or 'lhs <= rhs' as a record of
    Chapter 7; ValueError if it is not in the grammar."""
    for sense in (">=", "<="):
        if text.count(sense) == 1:
            lhs, rhs = (s.strip() for s in text.split(sense))
            parse(lhs), parse(rhs)  # raises ParseError
            return Conjecture(lhs, sense, rhs, source, data)
    raise ValueError(f"not an inequality: {text!r}")


def outward(x, side):
    return np.nextafter(x, side * np.inf)


class Table:
    """Every tree with lo..hi vertices: parent lists, the invariants
    of Chapter 7, and lambda_1 enclosed by the Collatz-Wielandt
    bounds of Chapter 9."""

    def __init__(self, lo, hi, folder="data"):
        path = Path(folder) / f"table-{lo}-{hi}.npz"
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            np.savez(path.with_suffix(".part.npz"),
                     **self._build(lo, hi))
            path.with_suffix(".part.npz").replace(path)
        d = np.load(path)
        self.rows, self.par = d["rows"], d["par"]
        self.lam = d["lam"]  # [lower, upper] of lambda_1

    @staticmethod
    def _build(lo, hi):
        rows, pars, lams = [], [], []
        for n in range(lo, hi + 1):
            par = np.empty(n, np.int64)
            for L in trees(n):
                parents(L, par)
                p = par.tolist()
                rows.append(invariants(p))
                _, x = perron_vector(p)
                a, b = collatz_wielandt(p, x)
                lams.append((outward(float(a), -1),
                             outward(float(b), 1)))
                pars.append(p + [-2] * (hi - n))
        return {"rows": np.array(rows, float),
                "par": np.array(pars, np.int64),
                "lam": np.array(lams)}

    def cols(self, mask=slice(None)):
        return {x: self.rows[mask, i] for i, x in enumerate(NAMES)}

    def tree(self, i):
        return [int(v) for v in self.par[i] if v != -2]


def first_failure(c, table, lo, hi):
    """The row of the worst violation at the smallest n in lo..hi
    that has one, or None; and the number of rows checked."""
    ns = table.rows[:, 0]
    mask = (ns >= lo) & (ns <= hi)
    idx = np.flatnonzero(mask)
    g = gaps(c, table.cols(mask))
    bad = np.flatnonzero(~(g >= -TOL))  # nan counts as failure
    if len(bad) == 0:
        return None, len(idx)
    n0 = ns[idx[bad[0]]]
    same = bad[ns[idx[bad]] == n0]
    return int(idx[same[np.argmin(g[same])]]), len(idx)


def coverage(table, lo, hi):
    """Trees per n in the table against the counts of A000055."""
    ns = table.rows[:, 0].astype(int)
    seen = {n: int(np.sum(ns == n)) for n in range(lo, hi + 1)}
    return seen, all(seen[n] == COUNTS[n] for n in seen)


def decide_rows(c, table, lo, hi):
    """Every row in lo..hi as +1 (holds), -1 (fails) or 0 (the
    interval contains zero), from interval arithmetic."""
    ns = table.rows[:, 0]
    mask = (ns >= lo) & (ns <= hi)
    a, b = gap_interval(c, table.cols(mask), table.lam[mask])
    sign = np.where(a > 0, 1, np.where(b < 0, -1, 0))
    return np.flatnonzero(mask), sign


def certificate(c, par):
    """Producer of a counterexample certificate: Perron vector and
    matching with cover (Chapter 9), a largest independent set,
    and a dominating set with a packing of the same size, all by
    passes from the leaves up (parents come before children)."""
    n = len(par)
    _, x = perron_vector(par)
    matching, cover = matching_certificate(par)
    taken = [False] * n
    for v in range(n - 1, -1, -1):
        kids = [w for w in range(v + 1, n) if par[w] == v]
        taken[v] = not any(taken[w] for w in kids)
    dom, pack, covered = set(), [], [False] * n
    for v in range(n - 1, -1, -1):
        if not covered[v]:
            u = par[v] if v else 0
            dom.add(u)
            pack.append(v)
            for w in [u, par[u] if u else u] + [
                    w for w in range(n) if par[w] == u]:
                covered[w] = True
    return {"claim": {"lhs": c.lhs, "sense": c.sense,
                      "rhs": c.rhs},
            "parents": par, "vector": [float(t).hex() for t in x],
            "matching": matching, "cover": cover,
            "independent": [v for v in range(n) if taken[v]],
            "dominating": sorted(dom), "packing": pack}


def canonical(par):
    """A string that is the same for isomorphic trees: the AHU code
    of the tree rooted at its centre (the smaller code of the two
    rootings if there are two centres)."""
    from problems.trees_check import far, neighbours
    adj = neighbours(par)
    a, _ = far(adj, 0)
    b, d = far(adj, a)
    path, prev = [b], {}
    stack, seen = [a], {a}
    while stack:  # parents along BFS from a, to walk back from b
        u = stack.pop()
        for w in adj[u]:
            if w not in seen:
                seen.add(w)
                prev[w] = u
                stack.append(w)
    while path[-1] != a:
        path.append(prev[path[-1]])
    centres = {path[d // 2], path[(d + 1) // 2]}

    def code(v, p):
        return "(" + "".join(sorted(code(w, v) for w in adj[v]
                                    if w != p)) + ")"
    return min(code(r, -1) for r in centres)


def from_code(code):
    """The parent list of a tree from its canonical code, with the
    vertices in the order in which the code visits them."""
    par, stack = [], []
    for ch in code:
        if ch == "(":
            par.append(stack[-1] if stack else -1)
            stack.append(len(par) - 1)
        else:
            stack.pop()
    return par


def stars_on_path(stars, links):
    """Stars whose centres lie on a path, joined through `links`
    extra vertices each; stars[i] leaves at centre i. Brooms,
    double brooms, caterpillars and the chains of Chapter 7 are
    special cases."""
    par, centres = [-1], [0]
    for _ in stars[1:]:
        for _ in range(links + 1):
            par.append(len(par) - 1)
        centres.append(len(par) - 1)
    for c, k in zip(centres, stars):
        par += [c] * k
    return par


def spider(legs):
    par = [-1]
    for length in legs:
        par.append(0)
        for _ in range(length - 1):
            par.append(len(par) - 1)
    return par


def families(n):
    """A few hundred structured trees on n vertices: the shapes
    that were extremal in Chapters 6 to 8."""
    out = []
    for links in range(4):
        rest = n - 2 - links  # two stars: double brooms, brooms
        out += [stars_on_path([a, rest - a], links)
                for a in range(rest // 2, rest + 1)]
        rest = n - 3 - 2 * links  # three stars
        out += [stars_on_path([a, rest - a - b, b], links)
                for a in range(rest + 1) for b in range(a + 1)
                if a + b <= rest]
    for k in range(4, n // 2):  # caterpillars, leaves spread evenly
        q, r = divmod(n - k, k)
        out.append(stars_on_path(
            [q + (i < r) for i in range(k)], 0))
    for twos in range((n - 1) // 2 + 1):  # spiders, legs 1 and 2
        out.append(spider([2] * twos + [1] * (n - 1 - 2 * twos)))
    return out


class Search:
    """Heuristic search beyond the census: structured families, and
    a beam that grows the trees closest to failing by one leaf at
    a time. Invariants come from Chapter 7, memoized by shape."""

    def __init__(self, table, beam=8):
        self.table, self.beam, self.memo = table, beam, {}

    def rows(self, pars):
        """Invariants of each tree, computed once per shape and on
        the shape's own labelling: lambda_1 in floating point
        depends on the order of the vertices, and a value that
        depended on which copy came first would be hidden state."""
        out = []
        for p in pars:
            key = canonical(p)
            if key not in self.memo:
                self.memo[key] = invariants(from_code(key))
            out.append(self.memo[key])
        return np.array(out, float)

    def gaps(self, c, pars):
        rows = self.rows(pars)
        return gaps(c, {x: rows[:, i] for i, x in enumerate(NAMES)})

    def run(self, c, lo, hi):
        """A tree with lo..hi vertices on which c fails, and the
        number of candidates looked at; the tree is None if no
        candidate fails. The count does not depend on the memo, so
        a resumed run records the same number."""
        seen = 0
        ns = self.table.rows[:, 0]
        idx = np.flatnonzero(ns == lo - 1)
        g = gaps(c, self.table.cols(idx))
        beam = [self.table.tree(i)
                for i in idx[np.argsort(g)[:self.beam]]]
        for n in range(lo, hi + 1):
            kids = {canonical(q): q for p in beam
                    for q in (p + [u] for u in range(len(p)))}
            pars = families(n) + list(kids.values())
            seen += len(pars)
            g = self.gaps(c, pars)
            bad = np.flatnonzero(~(g >= -TOL))
            if len(bad):
                return pars[bad[np.argmin(g[bad])]], seen
            beam = [pars[i] for i in np.argsort(g)[:self.beam]]
        return None, seen


class Problem:
    """What the orchestrator needs to know about trees."""

    name = "trees"
    library = {  # results of the book, by the key of their claim
        "lambda1 >= sqrt(Delta)":
            "Chapter 10, Discovery/Eigenvalue.lean, sqrt_degree_le",
        "lambda1 + mu >= sqrt(n - 1) + 1":
            "Chapter 10, Discovery/Refutation.lean, not_conjecture"}

    def __init__(self, hi, folder="data"):
        self.table = Table(3, hi, folder)
        self.searcher = Search(self.table)

    def parse(self, text, source=""):
        return claim(text, source)

    def text(self, c):
        return f"{c.lhs} {c.sense} {c.rhs}"

    def key(self, c):
        """Claims with the same key fail on the same trees."""
        import sympy as sp
        from cg.expr import to_sympy
        lhs, rhs = to_sympy(parse(c.lhs)), to_sympy(parse(c.rhs))
        gap = lhs - rhs if c.sense == ">=" else rhs - lhs
        return str(sp.simplify(gap))

    def census(self, c, lo, hi):
        """A witness or None, the rows checked, and the claim the
        result is about, so that it cannot be mistaken for the
        result of another claim."""
        row, rows = first_failure(c, self.table, lo, hi)
        witness = None if row is None else self.table.tree(row)
        return witness, rows, self.text(c)

    def certify_census(self, c, lo, hi):
        """Decide every tree with lo..hi vertices: intervals first,
        exact algebra where they cannot decide."""
        from problems.exact import gap_sign
        seen, complete = coverage(self.table, lo, hi)
        idx, sign = decide_rows(c, self.table, lo, hi)
        exact, undecided, fails = 0, [], []
        for i in idx[sign == 0]:
            vals = dict(zip(NAMES, self.table.rows[i]))
            try:
                s = gap_sign(c, vals, self.table.tree(i))
            except Exception:  # too close to zero, or 1/0: unknown
                undecided.append(int(i))
                continue
            exact += 1
            if s < 0:
                fails.append(int(i))
        fails += [int(i) for i in idx[sign < 0]]
        return {"claim": self.text(c),
                "trees": seen, "complete": complete,
                "by_intervals": int(np.sum(sign != 0)),
                "exactly": exact, "undecided": len(undecided),
                "fails": len(fails),
                "first_fail": self.table.tree(min(fails))
                if fails else None}

    def search(self, c, lo, hi):
        return (*self.searcher.run(c, lo, hi), self.text(c))

    def certificate(self, c, witness):
        return certificate(c, witness)

    def check(self, cert):
        from problems.trees_check import check
        return check(cert["claim"], cert)

    def size(self, witness):
        return len(witness)

    def prompt_scope(self, raw):
        """The largest n in the data of a prompt, or None."""
        rows = [line.split(",") for line in
                raw.get("prompt", "").splitlines()]
        ns = [int(r[0]) for r in rows
              if len(r) == 3 and r[0].strip().isdigit()]
        return max(ns) if ns else None


FEEDBACK = """

Bounds that were tested already, with the outcome:
{lines}
Propose up to 10 new lower bounds that differ from all of these.
Answer with one JSON object in the format above and nothing else."""


def llm_prompt(table, feedback, top=16, reach=24):
    """The prompt of Chapter 7 for trees with 3 <= n <= top, and
    what the system has learned about earlier bounds."""
    from cg.llm import prompt
    from cg.table import pair_minima
    m = pair_minima(table.rows[table.rows[:, 0] <= top])
    text = prompt(list(zip(m["n"].astype(int), m["mu"].astype(int),
                           m["lambda1"] ** 2)))
    lines = []
    for claim_text, verdict, level, n in feedback:
        f = claim_text.split(">=", 1)[1].strip()
        lines.append(f"{f} -- " + (
            f"fails on a tree with n = {n}" if verdict == "refuted"
            else f"holds for every tree with n <= {top}; no "
            f"counterexample found up to n = {reach}"
            if verdict == "holds" else "not decided"))
    return text + FEEDBACK.format(lines="\n".join(lines)) \
        if lines else text
