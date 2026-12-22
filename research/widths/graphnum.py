"""Floating-point guide for the periodic-orbit graph (no proof weight).

Width-parameterised version of slab/graphnum.py: graph_point(y) returns
(z, T, kappa) with Phi_T(1/2, y, z) = (1/2, y, z) for the widths at the centre
of the width box and the gain coordinate kappa = e tanh(1/E_z).
"""
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
if _HERE not in _sys.path:
    _sys.path.insert(0, _HERE)
import wpath  # noqa: F401
import numpy as np
from scipy.integrate import solve_ivp
import widths as W

EY, EZ = W.EY_MID, W.EZ_MID
TZ = np.tanh(1 / EZ)


def rhs(t, X, k):
    x, y, z = X
    H = (x * (10 - y) - np.tanh(y / EY)) / 2
    return [z * (1 - x) - x, H, k * np.tanh(z / EZ) / TZ * H + 1 - z]


def resid(u, y):
    z, T, k = u
    s = solve_ivp(rhs, (0, T), [0.5, y, z], args=(k,), method='DOP853', rtol=1e-13, atol=1e-15)
    X = s.y[:, -1]
    return np.array([X[0] - 0.5, X[1] - y, X[2] - z])


def graph_point(y, u0=None, it=12):
    u = np.array(u0 if u0 is not None else (1.0175, 16.04, 5.292427 * np.tanh(1 / 0.43)), float)
    for _ in range(it):
        r = resid(u, y)
        J = np.zeros((3, 3))
        for j, h in enumerate((1e-7, 1e-6, 1e-8)):
            du = np.zeros(3); du[j] = h
            J[:, j] = (resid(u + du, y) - resid(u - du, y)) / (2 * h)
        step = np.linalg.solve(J, -r)
        u = u + step
        if np.max(np.abs(step)) < 1e-12:
            break
    return u
