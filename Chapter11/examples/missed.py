"""Two common recipes for many levels, checked by counting: solve in
windows, merge the results, and drop what appears twice."""

import numpy as np

import common  # noqa: F401
from hearing import count, fem

K, M, _ = fem.pencil((1, 1, 1), 3, curved=True)
top = 290
true = count.below(K, M, top)
print(f"{K.shape[0]} unknowns, {true} levels below {top}")
print("windows  per window     merged with tolerance")
print("every    levels        1e-8   1e-4   1e-3")
for step in (10, 20, 30):
    for size in (20, 30, 40):
        found = np.sort(np.concatenate([
            fem.lowest(K, M, size, shift)
            for shift in np.arange(5, top + 10, step)]))
        found = found[found < top]
        kept = [1 + int((found[1:] / found[:-1] - 1 > tol).sum())
                for tol in (1e-8, 1e-4, 1e-3)]
        print(f"{step:5}{size:9}" + " " * 7
              + "".join(f"{k:7}" for k in kept))

print("\nwindows with a count at both ends:")
edges = [0, 50.3, 100.3, 150.3, 200.3, 250.3, top]
counts = [count.below(K, M, e) for e in edges]
parts = [count.window(K, M, a, b, known)
         for a, b, known in zip(edges, edges[1:],
                                zip(counts, counts[1:]))]
print("levels at the edges", *counts)
print("levels found       ", *np.cumsum([0] + [
    len(p) for p in parts]))
