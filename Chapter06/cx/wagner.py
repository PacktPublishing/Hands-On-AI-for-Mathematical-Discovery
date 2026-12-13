"""The conjecture of Aouchiche and Hansen as an executable
predicate:

    lambda_1(G) + mu(G) >= sqrt(n - 1) + 1

for every connected graph G on n >= 3 vertices, where lambda_1 is
the largest eigenvalue of the adjacency matrix and mu is the size
of a maximum matching."""

import math

import networkx as nx
import numpy as np

TOL = 1e-9  # scores closer to zero than this are undecided


def in_domain(G):
    return G.number_of_nodes() >= 3 and nx.is_connected(G)


def lambda1(G):
    return np.linalg.eigvalsh(nx.to_numpy_array(G))[-1]


def matching_number(G):
    return len(nx.max_weight_matching(G, maxcardinality=True))


def score(G):
    """Negative if and only if G is a counterexample."""
    n = G.number_of_nodes()
    return lambda1(G) + matching_number(G) - math.sqrt(n - 1) - 1


def verdict(G, tol=TOL):
    """'counterexample', 'holds', or 'undecided' (too close to call
    in floating point)."""
    if not in_domain(G):
        raise ValueError("outside the domain of the conjecture")
    s = score(G)
    if s < -tol:
        return "counterexample"
    return "holds" if s > tol else "undecided"
