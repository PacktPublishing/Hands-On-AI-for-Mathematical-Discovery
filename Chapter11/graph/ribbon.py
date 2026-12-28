"""Ribbon graphs: 42 sockets, three at each of 14 nodes in cyclic
order, joined in pairs by 21 wires; wire[s] is the other end. Every
node becomes an ideal triangle, every wire a seam between two."""

from collections import Counter


def wiring(text):
    """Read pairs such as 0-29 1-6 2-4."""
    pairs = [tuple(map(int, p.split("-"))) for p in text.split()]
    wire = dict(pairs + [(t, s) for s, t in pairs])
    return [wire[s] for s in range(len(wire))]


def left(s):
    return s - 2 if s % 3 == 2 else s + 1


def right(s):
    return s + 2 if s % 3 == 0 else s - 1


def cusps(wire):
    """Lengths of the tours that turn left at every node."""
    lengths, seen = [], set()
    for s in range(len(wire)):
        length = 0
        while s not in seen:
            seen.add(s)
            s, length = wire[left(s)], length + 1
        if length:
            lengths.append(length)
    return sorted(lengths, reverse=True)


def loops(wire, last):
    """How many closed geodesics have trace m = 3, ..., last? A turn
    to the left multiplies by (1 1; 0 1), one to the right by
    (1 0; 1 1), and the trace never decreases on the way."""
    count = Counter()

    def walk(path, a, b, c, d):
        s = wire[path[-1]]
        for t, m in ((left(s), (a, a + b, c, c + d)),
                     (right(s), (a + b, b, c + d, d))):
            if m[0] + m[3] > last:
                continue
            if t == path[0] and m[0] + m[3] > 2:
                turned = [path[i:] + path[:i]
                          for i in range(1, len(path))]
                if all(path < p for p in turned):  # once, one lap
                    count[m[0] + m[3]] += 1
            # a walk that only turns one way circles a cusp
            if t >= path[0] and len(path) < last - 1:
                walk(path + (t,), *m)

    for s in range(len(wire)):
        walk((s,), 1, 0, 0, 1)
    return [count[m] // 2 for m in range(3, last + 1)]


def renumber(wire, start, turn=left):
    """The same graph with its sockets numbered by a walk."""
    order, place = [], {}

    def visit(s):
        for _ in range(3):
            place[s] = len(order)
            order.append(s)
            s = turn(s)
    visit(start)
    for s in order:  # the list grows while we read it
        if wire[s] not in place:
            visit(wire[s])
    return tuple(place[wire[s]] for s in order)


def normal_form(wire, mirror=False):
    """Equal for two graphs if and only if they are the same."""
    turn = right if mirror else left
    return min(renumber(wire, s, turn) for s in range(len(wire)))
