"""Quadratic finite elements on a tetrahedral mesh of the ellipsoid,
the classical route to its eigenvalues."""

import numpy as np
import skfem
from scipy.sparse.linalg import eigsh
from skfem.helpers import dot, grad


@skfem.BilinearForm
def stiffness(u, v, w):
    return dot(grad(u), grad(v))


@skfem.BilinearForm
def mass(u, v, w):
    return u * v


def ball_mesh(refine, curved):
    """Tetrahedra in the unit ball. Flat ones have their corners on
    the sphere; curved ones also the midpoints of their edges."""
    mesh = skfem.MeshTet.init_ball(refine)
    if not curved:
        return mesh
    a, b, c = mesh.facets[:, mesh.boundary_facets()]
    edges = np.sort(np.hstack([[a, b], [b, c], [a, c]]), axis=0)
    p, q = mesh.p[:, np.unique(edges, axis=1)].swapaxes(0, 1)
    rim = {tuple(x) for x in np.round((p + q).T / 2, 9)}
    mesh = skfem.MeshTet2.from_mesh(mesh)
    points = mesh.doflocs.copy()
    move = [tuple(x) in rim for x in np.round(points.T, 9)]
    points[:, move] /= np.linalg.norm(points[:, move], axis=0)
    return skfem.MeshTet2(points, mesh.t)


def pencil(axes, refine, curved=False):
    """K and M of the eigenvalue problem K u = lambda M u, without
    the boundary, and the mean width of an element."""
    mesh = ball_mesh(refine, curved).scaled(axes)
    basis = skfem.Basis(mesh, skfem.ElementTetP2(), intorder=6)
    inside = basis.complement_dofs(basis.get_dofs())
    K, M = (form.assemble(basis)[inside][:, inside].tocsc()
            for form in (stiffness, mass))
    size = 4 / 3 * np.pi * np.prod(axes) / mesh.t.shape[1]
    return K, M, (6 * size)**(1 / 3)


def lowest(K, M, count, shift=0.0):
    """The levels nearest to `shift`, from ARPACK with a
    factorization of K - shift M."""
    return np.sort(eigsh(K, count, M, sigma=shift,
                         return_eigenvectors=False))
