"""Evaluators: turn the outputs of a program into a score. The
search sees only the score, so every check that is missing here is a
check the search is free to break."""

from dataclasses import dataclass, field

import networkx as nx
import numpy as np

from .trees import is_tree, lambda1, lower_bound, matching_number

SIZES = (200, 1000, 5000)       # the sizes the search is scored on
HELD_OUT = (150, 777, 2048, 4000)  # sizes it never sees


@dataclass
class Result:
    status: str                  # "ok" or the reason for rejection
    values: dict = field(default_factory=dict)  # n -> lambda_1 + mu
    score: float | None = None   # mean of lower_bound / value


def weak_check(p, n):
    """The first version of the check, with an off-by-one: it allows
    p[v] = -1 for every v, so a forest passes as a tree."""
    return (len(p) == n and p[0] == -1
            and all(type(x) is int and -1 <= x < v
                    for v, x in enumerate(p)))


def evaluate(outputs, sizes=SIZES, strict=True):
    """outputs maps n to the parent list the program returned. The
    strict evaluator checks that every output is a tree on n
    vertices and that no ratio exceeds 1, which the lower bound
    rules out."""
    values = {}
    for n in sizes:
        p = outputs.get(n)
        ok = is_tree(p, n) if strict else weak_check(p, n)
        if not ok:
            return Result(f"not a tree on {n} vertices", values)
        values[n] = lambda1(p) + matching_number(p)
    if min(values.values()) <= 0:  # no edges: no finite score
        return Result("lambda_1 + mu = 0", values)
    ratios = [lower_bound(n) / v for n, v in values.items()]
    if strict and max(ratios) > 1 + 1e-9:
        return Result("ratio above 1: impossible", values)
    return Result("ok", values, sum(ratios) / len(ratios))


def independent_value(p):
    """lambda_1 + mu computed a second way, for re-checking winners:
    NetworkX decides that p is a tree, a dense eigensolver gives
    lambda_1, and Hopcroft-Karp gives the matching number."""
    G = nx.Graph((v, p[v]) for v in range(1, len(p)))
    G.add_nodes_from(range(len(p)))
    if not nx.is_tree(G):
        return None
    lam = np.linalg.eigvalsh(nx.to_numpy_array(G))[-1]
    depth = nx.single_source_shortest_path_length(G, 0)
    top = {v for v, d in depth.items() if d % 2 == 0}
    match = nx.bipartite.hopcroft_karp_matching(G, top)
    return float(lam) + len(match) // 2
