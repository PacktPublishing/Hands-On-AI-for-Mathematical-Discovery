"""One labeling function for Python, the CPU JIT, and the GPU.

Set NUMBA_DISABLE_JIT=1 to run the same code as plain Python."""

import numpy as np
from numba import njit, prange

from .maps import cycle_through, jump_table

UNLABELED, EXACT, ESCAPED = 0, 254, 255
CAP = 64  # starts per block that may need exact arithmetic


@njit(cache=True)
def label_of(n, lab, mult, add, size, k, guard, max_jumps):
    """Label of the orbit of n: a cycle code from lab, ESCAPED,
    UNLABELED, or EXACT where int64 arithmetic could overflow."""
    mask = (1 << k) - 1
    x = n
    for _ in range(max_jumps):
        x = mult[x & mask] * (x >> k) + add[x & mask]
        if x <= 0:
            return ESCAPED
        if x <= size and (x < n or lab[x] != 0):
            return lab[x]
        if x > guard:
            return EXACT
    return UNLABELED


@njit(cache=True)
def fill_labels(lab, n, mult, add, size, k, guard, max_jumps):
    """Label n, n+1, ..., size from smaller ones; stop at the first
    start that needs exact arithmetic and return it."""
    while n <= size:
        if lab[n] == 0:
            label = label_of(n, lab, mult, add, size, k, guard,
                             max_jumps)
            if label == EXACT:
                return n
            lab[n] = label
        n += 1
    return n


def count_blocks(lo, hi, lab, mult, add, size, k, guard, max_jumps,
                 block):
    """Label counts for n in [lo, hi), block by block. Returns the
    counts and, per block, the starts marked EXACT."""
    nb = (hi - lo + block - 1) // block
    counts = np.zeros((nb, 256), np.int64)
    exact = np.zeros((nb, CAP), np.int64)
    found = np.zeros(nb, np.int64)
    for i in prange(nb):
        a = lo + i * block
        for n in range(a, min(a + block, hi)):
            if n <= size:
                label = lab[n]
            else:
                label = label_of(n, lab, mult, add, size, k, guard,
                                 max_jumps)
            if label == EXACT:
                if found[i] < CAP:
                    exact[i, found[i]] = n
                found[i] += 1
            counts[i, label] += 1
    return counts.sum(axis=0), exact, found


py = getattr(count_blocks, "py_func", count_blocks)
count_serial = njit(cache=True)(py)
count_parallel = njit(parallel=True)(py)  # no cache: see text


class Kernel:
    """Tables for one map and the label counts of any range."""

    def __init__(self, q, c, cycles, size=1 << 20, k=16,
                 max_steps=10**6, limit_bits=120):
        mult, add = jump_table(q, c, k)
        self.exact_tables = mult, add  # Python integers
        self.mult = np.array(mult, np.int64)
        self.add = np.array(add, np.int64)
        room = (2**63 - 1 - max(add)) // q**k
        self.guard = (room << k) | ((1 << k) - 1)
        members = {m: cycle_through(q, c, m) for m in cycles}
        size = max([size, *(max(ms) for ms in members.values())])
        self.size, self.k, self.limit = size, k, 2**limit_bits
        self.max_jumps = -(-max_steps // k)
        self.codes = {m: i for i, m in enumerate(cycles, 1)}
        self.lab = np.zeros(size + 1, np.uint8)
        for m, code in self.codes.items():
            self.lab[members[m]] = code
        n = 1
        while n <= size:
            n = fill_labels(self.lab, n, *self.args()[1:])
            if n <= size:
                self.lab[n] = self.exact_label(n)
                n += 1

    def args(self):
        return (self.lab, self.mult, self.add, self.size, self.k,
                self.guard, self.max_jumps)

    def exact_label(self, n):
        """The same function on Python integers, up to the limit."""
        f = getattr(label_of, "py_func", label_of)
        label = f(n, self.lab, *self.exact_tables, self.size,
                  self.k, self.limit, self.max_jumps)
        return UNLABELED if label == EXACT else label

    def count(self, lo, hi, target="serial", block=1 << 16):
        """Counts per label code; starts marked EXACT are redone
        with exact arithmetic. Returns (counts, number redone)."""
        if target == "gpu":
            from .gpu import count_gpu
            counts, exact = count_gpu(self, lo, hi)
        else:
            f = {"serial": count_serial,
                 "parallel": count_parallel}[target]
            counts, buf, found = f(lo, hi, *self.args(), block)
            if found.max(initial=0) > CAP:
                raise RuntimeError(f"over {CAP} exact starts")
            exact = [int(n) for i, m in enumerate(found)
                     for n in buf[i, :m]]
        for n in exact:
            counts[EXACT] -= 1
            counts[self.exact_label(n)] += 1
        return counts, len(exact)
