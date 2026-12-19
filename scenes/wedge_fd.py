"""Finite-difference solver for the wedge problems of scenes 6 and 8.

Solves  u_rr + u_r / r + u_thth / r^2 - mu^2 u = 0  in 0 < th < alpha,
with u = 1 on the lower face for r < a, u = 0 elsewhere on the boundary.
In s = ln r the equation is  u_ss + u_thth - mu^2 e^{2s} u = 0  on a uniform grid.
"""

from __future__ import annotations

import numpy as np
from scipy.ndimage import map_coordinates
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import spsolve


def solve_wedge(mu: float, alpha: float = np.pi / 3, a: float = 1.0, r0: float = 1e-3, R: float = 12.0,
                ns: int = 260, nt: int = 64):
    s = np.linspace(np.log(r0), np.log(R), ns)
    th = np.linspace(0, alpha, nt)
    hs, ht = s[1] - s[0], th[1] - th[0]
    r = np.exp(s)
    u = np.zeros((ns, nt))
    # boundary values
    u[:, 0] = (r < a).astype(float)
    u[0, :] = (alpha - th) / alpha          # near the vertex absorption is negligible
    u[-1, :] = 0.0
    u[:, -1] = 0.0
    ii, jj = np.meshgrid(np.arange(1, ns - 1), np.arange(1, nt - 1), indexing="ij")
    idx = -np.ones((ns, nt), dtype=int)
    idx[1:-1, 1:-1] = np.arange(ii.size).reshape(ii.shape)
    A = lil_matrix((ii.size, ii.size))
    b = np.zeros(ii.size)
    cs, ct = 1 / hs**2, 1 / ht**2
    for i, j in zip(ii.ravel(), jj.ravel()):
        k = idx[i, j]
        A[k, k] = -2 * cs - 2 * ct - mu**2 * r[i] ** 2
        for (p, q, c) in ((i - 1, j, cs), (i + 1, j, cs), (i, j - 1, ct), (i, j + 1, ct)):
            if idx[p, q] >= 0:
                A[k, idx[p, q]] = c
            else:
                b[k] -= c * u[p, q]
    u[1:-1, 1:-1] = spsolve(A.tocsr(), b).reshape(ii.shape)
    return s, th, u


def sample(sol, r, th):
    """Bilinear sample of a solution at arrays of (r, th); NaN-free, 0 outside."""
    s, tg, u = sol
    fi = (np.log(np.clip(r, np.exp(s[0]), np.exp(s[-1]))) - s[0]) / (s[1] - s[0])
    fj = np.clip(th, tg[0], tg[-1]) / (tg[1] - tg[0])
    return map_coordinates(u, [fi, fj], order=1, mode="nearest")
