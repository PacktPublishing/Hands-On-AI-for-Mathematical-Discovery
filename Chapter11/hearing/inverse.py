"""From eigenvalues back to the semi-axes."""

import numpy as np
from scipy.optimize import least_squares

from .bodies import geometry, weyl
from .galerkin import lowest

FIRST_THREE = (1, 2, 3)


def ear(axes, which=FIRST_THREE, degree=20):
    """The logarithms of the chosen levels (numbered from 1), and
    their derivatives with respect to the logarithms of the axes."""
    lam, slope, _ = lowest(axes, max(which), degree)
    pick = np.array(which) - 1
    return np.log(lam[pick]), slope[pick] / lam[pick, None]


def hear(levels, start, which=FIRST_THREE, degree=20, steps=60):
    """Newton's method for semi-axes with these levels. Returns
    sorted axes, or None if it does not converge."""
    target, p = np.log(levels), np.log(np.asarray(start, float))
    for _ in range(steps):
        value, slope = ear(np.exp(p), which, degree)
        step = np.linalg.lstsq(slope, target - value, 1e-14)[0]
        p += step * min(1, 0.2 / np.abs(step).max())
        if np.abs(p).max() > 4:
            return None
        if np.abs(step).max() < 1e-11:
            return np.sort(np.exp(p))
    return None


def orientation(axes, which=FIRST_THREE, degree=20):
    """The determinant of the derivatives. Where its sign changes,
    the map from axes to levels folds."""
    return np.linalg.det(ear(axes, which, degree)[1])


def three_terms(levels, skip=30):
    """Volume, area, and curvature from a least-squares fit of
    Weyl's law to the staircase of the levels."""
    lam = np.asarray(levels)
    n = np.arange(1, len(lam) + 1) - 0.5
    terms = np.stack([weyl(lam, *e) for e in np.eye(3)], axis=1)
    return np.linalg.lstsq(terms[skip:], n[skip:], rcond=None)[0]


def smooth_axes(levels, skip=30):
    """The ellipsoid whose smooth Weyl law fits the levels best."""
    lam = np.asarray(levels)
    n = np.arange(1, len(lam) + 1) - 0.5

    def misfit(p):
        return (weyl(lam, *geometry(np.exp(p))) - n)[skip:]
    fits = [least_squares(misfit, np.log(start)) for start in (
        (1, 1.4, 2), (1, 1.1, 3), (1.2, 1.5, 1.9))]
    return np.sort(np.exp(min(fits, key=lambda f: f.cost).x))
