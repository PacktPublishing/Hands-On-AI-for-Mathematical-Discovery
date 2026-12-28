"""Bodies whose Dirichlet eigenvalues are known in closed form, and
the geometry that Weyl's law hears."""

import numpy as np
from scipy.optimize import brentq
from scipy.special import jn_zeros, spherical_jn


def bessel_zeros(top):
    """zeros[l]: the zeros of the spherical Bessel function j_l up
    to `top`. Two neighbors for j_(l-1) enclose exactly one for j_l,
    so each lies in a known interval and none can be missed."""
    zeros = [np.pi * np.arange(1, int(top) + 3)]
    while zeros[-1][0] <= top:
        l, z = len(zeros), zeros[-1]
        zeros.append(np.array([
            brentq(lambda x: spherical_jn(l, x), a, b, xtol=1e-13)
            for a, b in zip(z, z[1:])]))
    return [z[z <= top] for z in zeros]


def lowest(count, levels_up_to, top=10.0):
    """The first `count` levels, from a function that lists all
    levels up to a bound."""
    while len(levels := np.sort(levels_up_to(top))) < count:
        top *= 1.5
    return levels[:count]


def ball(count, r=1.0, copies=lambda l: 2 * l + 1):
    def up_to(top):
        zeros = bessel_zeros(r * np.sqrt(top))
        return np.concatenate([np.repeat((z / r)**2, copies(l))
                               for l, z in enumerate(zeros)])
    return lowest(count, up_to, 10 / r**2)


def half_ball(count, r=1.0):
    """The eigenfunctions of the ball that vanish on a plane
    through the center: l of the 2 l + 1 for each l."""
    return ball(count, r, copies=lambda l: l)


def box(count, *sides):
    def up_to(top):
        n = [np.arange(1, int(s * np.sqrt(top) / np.pi) + 1)
             for s in sides]
        x, y, z = np.meshgrid(*n, indexing="ij")
        a, b, c = sides
        lam = np.pi**2 * (x**2 / a**2 + y**2 / b**2 + z**2 / c**2)
        return lam[lam <= top]
    return lowest(count, up_to)


def cylinder(count, r, height):
    def up_to(top):
        out, m = [], 0
        while True:
            k = np.sqrt(top)
            z = jn_zeros(m, int(r * k / np.pi) + 2) / r
            if z[0]**2 > top:
                return np.concatenate(out or [[]])
            n = np.arange(1, int(height * k / np.pi) + 1)
            lam = np.add.outer(z**2, (np.pi * n / height)**2)
            out.append(np.repeat(lam[lam <= top], 2 if m else 1))
            m += 1
    return lowest(count, up_to)


NODES, WEIGHTS = np.polynomial.legendre.leggauss(48)


def geometry(axes):
    """Volume, surface area, and integrated mean curvature of the
    ellipsoid with these semi-axes."""
    phi = 2 * np.pi * np.arange(96) / 96
    s = np.sqrt(1 - NODES**2)
    n = np.stack([np.outer(np.cos(phi), s),
                  np.outer(np.sin(phi), s),
                  np.tile(NODES, (96, 1))], axis=-1)
    axes = np.asarray(axes, float)

    def sphere(f):  # the integral of |f| over the unit sphere
        w = 2 * np.pi / 96 * WEIGHTS
        return float((np.linalg.norm(f, axis=-1) @ w).sum())
    det = float(axes.prod())
    return 4 / 3 * np.pi * det, det * sphere(n / axes), sphere(
        n * axes)


def weyl(lam, volume, area, curvature):
    """The smooth part of the number of levels below lam."""
    return (volume * lam**1.5 / (6 * np.pi**2)
            - area * lam / (16 * np.pi)
            + curvature * lam**0.5 / (6 * np.pi**2))
