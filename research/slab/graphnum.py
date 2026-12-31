"""Floating-point guide for the periodic-orbit graph (no proof weight).

graph_point(y) returns (z, T, e) with Phi_T(1/2, y, z; e) = (1/2, y, z),
found by Newton's method on the shooting residual with solve_ivp (DOP853).
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import fpenv
fpenv.ensure()
import numpy as np
from scipy.integrate import solve_ivp

E = 0.43


def rhs(t, X, e):
    x, y, z = X
    H = (x * (10 - y) - np.tanh(y / E)) / 2
    return [z * (1 - x) - x, H, e * np.tanh(z / E) * H + 1 - z]


def resid(u, y):
    z, T, e = u
    s = solve_ivp(rhs, (0, T), [0.5, y, z], args=(e,), method='DOP853', rtol=1e-13, atol=1e-15)
    X = s.y[:, -1]
    return np.array([X[0] - 0.5, X[1] - y, X[2] - z])


def graph_point(y, u0=(1.0175, 16.04, 5.292427), it=12):
    u = np.array(u0, float)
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


if __name__ == '__main__':
    import sys
    for y in map(float, sys.argv[1:]):
        print(y, repr(list(graph_point(y))))
