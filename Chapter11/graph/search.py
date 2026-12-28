"""All connected ribbon graphs with given cusps."""

from .ribbon import renumber


class Search:
    """The tours around the cusps are known; the wires are missing.
    Socket s follows ahead[s] on its tour. If two corners of a
    triangle are known, the third wire is forced."""

    def __init__(self, cusps):
        self.ahead, self.back = [], []
        self.cusp, self.first = [], []
        for k in sorted(cusps):
            o = len(self.ahead)
            self.first.append(o)
            self.ahead += [o + (i + 1) % k for i in range(k)]
            self.back += [o + (i - 1) % k for i in range(k)]
            self.cusp += [len(self.first) - 1] * k
        self.wire, self.trail = [-1] * len(self.ahead), []
        self.shortest = min(cusps)

    def join(self, p, q):
        wire = self.wire
        if wire[p] == q:
            return True
        if p == q or wire[p] >= 0 or wire[q] >= 0:
            return False
        wire[p], wire[q] = q, p
        self.trail.append(p)
        return self.close(self.back[p]) and self.close(self.back[q])

    def close(self, x):
        """Follow the triangle at x while its wires are known."""
        wire, ahead = self.wire, self.ahead
        y = wire[ahead[x]]
        if y == x:
            return False
        z = wire[ahead[y]]
        if z >= 0:
            return z != x and self.join(ahead[z], x)
        return (wire[x] < 0
                or self.join(ahead[y], self.back[wire[x]]))

    def solutions(self, reached=frozenset([0])):
        wire, cusp = self.wire, self.cusp
        p = next((s for s, w in enumerate(wire)
                  if w < 0 and cusp[s] in reached), None)
        if p is None:
            if len(self.trail) * 2 == len(wire):
                yield list(wire)
            return
        for q in range(len(wire)):
            new = cusp[q] not in reached
            if q == p or wire[q] >= 0 or (
                    new and q != self.first[cusp[q]]):
                continue
            mark = len(self.trail)
            if self.join(p, q):
                yield from self.solutions(reached | {cusp[q]})
            while len(self.trail) > mark:
                s = self.trail.pop()
                wire[wire[s]], wire[s] = -1, -1

    def graphs(self):
        """Every graph once, in the numbering of ribbon.py."""
        found = set()
        for wire in self.solutions():
            def turn(s):
                return wire[self.ahead[s]]
            found.add(min(renumber(wire, s, turn)
                          for s in range(self.shortest)))
        return found
