"""The labeling function as a GPU kernel that counts on the GPU.

Without a GPU, NUMBA_ENABLE_CUDASIM=1 runs it in a simulator."""

import numpy as np
from numba import cuda

from .kernels import EXACT, label_of

THREADS = 256  # threads per block: one counter per label code
label_gpu = cuda.jit(device=True)(
    getattr(label_of, "py_func", label_of))


@cuda.jit
def count_kernel(lo, hi, lab, mult, add, size, k, guard, max_jumps,
                 counts, exact, found):
    local = cuda.shared.array(THREADS, np.int64)
    t = cuda.threadIdx.x
    local[t] = 0
    cuda.syncthreads()
    n = lo + cuda.grid(1)
    while n < hi:  # grid-stride loop over the starts
        if n <= size:
            label = lab[n]
        else:
            label = label_gpu(n, lab, mult, add, size, k, guard,
                              max_jumps)
        if label == EXACT:
            i = cuda.atomic.add(found, 0, 1)
            if i < exact.size:
                exact[i] = n
        cuda.atomic.add(local, label, 1)
        n += cuda.gridsize(1)
    cuda.syncthreads()
    cuda.atomic.add(counts, t, local[t])


def count_gpu(kernel, lo, hi, blocks=4096, cap=1 << 16):
    """Label counts of [lo, hi) and the starts marked EXACT."""
    lab, mult, add, size, k, guard, max_jumps = kernel.args()
    tables = [cuda.to_device(a) for a in (lab, mult, add)]
    counts = cuda.to_device(np.zeros(THREADS, np.int64))
    exact = cuda.device_array(cap, np.int64)
    found = cuda.to_device(np.zeros(1, np.int64))
    blocks = max(1, min(blocks, -(-(hi - lo) // THREADS)))
    count_kernel[blocks, THREADS](lo, hi, *tables, size, k, guard,
                                  max_jumps, counts, exact, found)
    m = int(found.copy_to_host()[0])
    if m > cap:
        raise RuntimeError(f"over {cap} exact starts")
    return counts.copy_to_host(), exact[:m].copy_to_host().tolist()
