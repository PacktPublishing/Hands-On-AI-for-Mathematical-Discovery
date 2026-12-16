"""Genetic programming for bounds: evolve expressions f in a few
invariants such that target >= f holds on every row, with equality
on as many rows as possible. The fitness is the Dalmatian test of
cg.miner turned into a number."""

import random

import numpy as np

from .expr import evaluate, size
from .record import TOL

OPS = ("+", "-", "*", "/")


def random_tree(rng, leaves, depth):
    if depth == 0 or rng.random() < 0.3:
        return rng.choice(leaves)
    return (rng.choice(OPS), random_tree(rng, leaves, depth - 1),
            random_tree(rng, leaves, depth - 1))


def subtrees(tree, path=()):
    yield path, tree
    if isinstance(tree, tuple):
        for i, child in enumerate(tree[1:], 1):
            yield from subtrees(child, path + (i,))


def replace(tree, path, new):
    if not path:
        return new
    i = path[0]
    child = replace(tree[i], path[1:], new)
    return tree[:i] + (child,) + tree[i + 1:]


def fitness(tree, cols, target):
    """Compared as tuples: a valid bound beats every invalid one;
    then more equalities, a smaller mean gap, a smaller tree."""
    with np.errstate(all="ignore"):
        gap = target - evaluate(tree, cols)
    bad = int(np.sum(~(gap >= -TOL)))  # nan and inf count as bad
    if bad:
        return (0, -bad, 0.0, -size(tree))
    return (1, int(np.sum(gap <= TOL)), -float(gap.mean()),
            -size(tree))


def evolve(cols, target, leaves, seed, pop=300, gens=60,
           max_size=15):
    rng = random.Random(seed)

    def rank(trees):
        scored = [(fitness(t, cols, target), t) for t in trees]
        return sorted(scored, key=lambda p: p[0], reverse=True)

    def pick():  # tournament of five
        return max(rng.sample(scored, 5), key=lambda p: p[0])[1]

    scored = rank(random_tree(rng, leaves, 3) for _ in range(pop))
    for _ in range(gens):
        children = [t for _, t in scored[:2]]  # elitism
        while len(children) < pop:
            a = pick()
            if rng.random() < 0.7:  # crossover
                b = pick()
                path, _ = rng.choice(list(subtrees(a)))
                _, part = rng.choice(list(subtrees(b)))
            else:  # mutation
                path, _ = rng.choice(list(subtrees(a)))
                part = random_tree(rng, leaves, 2)
            child = replace(a, path, part)
            if size(child) <= max_size:
                children.append(child)
        scored = rank(children)
    return scored[0]
