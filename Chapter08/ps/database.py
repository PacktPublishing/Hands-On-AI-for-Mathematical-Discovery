"""The program database of FunSearch, in small: several islands that
evolve separately. Within an island, programs with the same values
on all sizes form one cluster, represented by its shortest program.
Every so often, the weaker half of the islands is wiped and
restarted from the best program of a stronger one."""

import math


class Island:
    def __init__(self):
        self.clusters = {}  # values signature -> (score, code)

    def add(self, signature, score, code):
        old = self.clusters.get(signature)
        if old is None or len(code) < len(old[1]):
            self.clusters[signature] = (score, code)

    def best(self):
        return max(self.clusters.values(), key=lambda c: c[0])

    def sample(self, rng, k, temperature):
        """Up to k distinct clusters, better scores more likely
        (softmax over score / temperature), returned worst first."""
        pool = list(self.clusters.values())
        top = max(s for s, _ in pool)
        chosen = []
        for _ in range(min(k, len(pool))):
            weights = [math.exp((s - top) / temperature)
                       for s, _ in pool]
            i = rng.choices(range(len(pool)), weights)[0]
            chosen.append(pool.pop(i))
        return sorted(chosen, key=lambda c: c[0])


class Database:
    def __init__(self, islands, rng, temperature=0.02,
                 reset_every=400):
        self.islands = [Island() for _ in range(islands)]
        self.rng = rng
        self.temperature = temperature
        self.reset_every = reset_every
        self.resets = 0

    def seed(self, signature, score, code):
        for island in self.islands:
            island.add(signature, score, code)

    def prompt(self, k=2):
        """An island, chosen at random, and k of its programs."""
        i = self.rng.randrange(len(self.islands))
        island = self.islands[i]
        progs = island.sample(self.rng, k, self.temperature)
        return i, progs

    def register(self, i, signature, score, code):
        self.islands[i].add(signature, score, code)

    def maybe_reset(self, done):
        """After every reset_every samples, restart the weaker half
        of the islands from the best programs of the others."""
        rounds = done // self.reset_every
        if len(self.islands) < 2 or rounds <= self.resets:
            return
        self.resets = rounds
        order = sorted(range(len(self.islands)),
                       key=lambda i: self.islands[i].best()[0])
        half = len(order) // 2
        for i in order[:half]:
            donor = self.islands[self.rng.choice(order[half:])]
            score, code = donor.best()
            sig = next(s for s, c in donor.clusters.items()
                       if c == (score, code))
            self.islands[i] = Island()
            self.islands[i].add(sig, score, code)

    def best(self):
        return max((isl.best() for isl in self.islands),
                   key=lambda c: c[0])
