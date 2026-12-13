"""Make a witness small and comparable: a spanning tree of a graph
counterexample is again a counterexample, and a canonical string
identifies a tree up to isomorphism."""

import networkx as nx


def spanning_tree(G):
    """Deleting edges cannot raise lambda_1 or mu, so a spanning
    tree of a counterexample is a counterexample with fewer
    edges."""
    return nx.bfs_tree(G, next(iter(G))).to_undirected()


def _encode(T, v, parent):
    """AHU code of the subtree at v: children's codes, sorted."""
    kids = sorted(_encode(T, w, v) for w in T[v] if w != parent)
    return "(" + "".join(kids) + ")"


def canonical(T):
    """Equal strings if and only if the trees are isomorphic."""
    return min(_encode(T, c, None) for c in nx.center(T))
