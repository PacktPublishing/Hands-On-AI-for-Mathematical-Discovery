"""How many eigenvalues of K u = lambda M u lie below a number?
Sylvester's law of inertia answers without computing one of them: as
many as K - s M has negative pivots."""

import numpy as np
from scipy.sparse.linalg import eigsh, splu


def below(K, M, s):
    """The number of eigenvalues below s."""
    lu = splu(K - s * M, permc_spec="MMD_AT_PLUS_A",
              diag_pivot_thresh=0, options={"SymmetricMode": True})
    if not np.array_equal(lu.perm_r, lu.perm_c):
        raise ArithmeticError("rows were exchanged; move s")
    return int((lu.U.diagonal() < 0).sum())


def window(K, M, a, b, known=None):
    """All levels between a and b, with a proof of completeness: the
    solver is asked for as many as the inertia counts."""
    low, high = known or (below(K, M, a), below(K, M, b))
    if high == low:
        return np.empty(0)
    lam = eigsh(K, high - low, M, sigma=(a + b) / 2,
                return_eigenvectors=False)
    lam = np.sort(lam)
    if len(lam) and a < lam[0] and lam[-1] < b:
        return lam
    raise ArithmeticError(f"levels missing between {a} and {b}")
