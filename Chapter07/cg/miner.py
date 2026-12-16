"""Inequalities between invariants, mined in the style of Graffiti:
propose every bound T <= f or T >= f from a small grammar, keep
those true on every row and sharp on at least one, and accept one
only if it is sharper than all accepted bounds on at least one
object (Fajtlowicz's Dalmatian heuristic)."""

import itertools

import numpy as np

from .invariants import NAMES
from .record import TOL, Conjecture


def expressions(table, target):
    """Right-hand sides: one or two other invariants, combined and
    then scaled and shifted by small constants."""
    cols = {x: table[:, i] for i, x in enumerate(NAMES)
            if x != target}
    base = dict(cols)
    for x, v in cols.items():
        base[f"sqrt({x})"] = np.sqrt(v)
    for (x, u), (y, v) in itertools.permutations(cols.items(), 2):
        base[f"{x} - {y}"] = u - v
        base[f"{x}/{y}"] = u / v
        if x < y:
            base[f"{x} + {y}"] = u + v
            base[f"{x}*{y}"] = u * v
    for name, v in base.items():
        for c in (1, 2, 0.5):
            for s in (0, 1, -1):
                label = name if c == 1 else f"{c:g}*({name})"
                label += {0: "", 1: " + 1", -1: " - 1"}[s]
                yield label, c * v + s


def mine(table, target, sense, data):
    """Accepted bounds `target sense f`, sense '<=' or '>=', as
    records with their touch numbers; data describes the table."""
    t = table[:, NAMES.index(target)]
    sign = 1 if sense == "<=" else -1
    true = []
    for label, f in expressions(table, target):
        gap = sign * (f - t)  # >= 0 where the bound holds
        touch = int(np.sum(gap <= TOL))
        if touch and np.all(gap >= -TOL):  # sharp somewhere, true
            true.append((-touch, len(label), label, sign * f))
    true.sort(key=lambda c: c[:2])  # most touches, then shortest
    best = np.full(len(t), np.inf)
    accepted = []
    for touch, _, label, g in true:
        if np.any(g < best - TOL):  # sharper somewhere: keep it
            accepted.append(Conjecture(target, sense, label,
                                       "miner", data, -touch))
            best = np.minimum(best, g)
    return accepted
