"""Floating-point predictor of the blown-up small-cycle branch (no proof weight).

Width-parameterised version of hopf/predictor.py: chart q = p + delta (0, -1, c)
on x = 1/2, unknowns (c, T, kappa), widths at the centre of the width box
(widths.EY_MID, widths.EZ_MID).  Used only for centres of validated boxes and
integration horizons.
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
CP = 1 - np.tanh(8 / EY) ** 2
TZ = np.tanh(1 / EZ)


def field(t, X, k, d):
    a, b, c = X
    G = (a * 2 - b / 2 - CP * b / EY - d * a * b) / 2
    rho = np.tanh((1 + d * c) / EZ) / TZ
    return [-2 * a + c / 2 - d * a * c, G, k * rho * G - c]


def residual(u, d):
    c, T, k = u
    s = solve_ivp(field, (0, T), [0, -1, c], args=(k, d), method='DOP853', rtol=1e-13, atol=1e-15)
    X = s.y[:, -1]
    return np.array([X[0], X[1] + 1, X[2] - c])


def solve(d, u):
    u = np.array(u, float)
    for _ in range(20):
        r = residual(u, d)
        J = np.zeros((3, 3))
        for j, h in enumerate((1e-6, 1e-6, 1e-7)):
            du = np.zeros(3)
            du[j] = h
            J[:, j] = (residual(u + du, d) - residual(u - du, d)) / (2 * h)
        st = np.linalg.solve(J, -r)
        u = u + st
        if np.max(abs(st)) < 1e-14:
            break
    return u


# Hopf point in the chart: c0 = 45/104 (eigenvector), T0 = 2 pi/omega, kappa_H = 135/26
U0 = (0.43269230769230844, 16.019042244414084, 135 / 26)

_CACHE = {}


def branch_point(d):
    """solve() continued from the Hopf point in steps of 0.002 (cached)."""
    key = round(d, 12)
    if key in _CACHE:
        return _CACHE[key]
    grid = sorted(k for k in _CACHE if k < d)
    u, d0 = (np.array(U0), 0.0) if not grid else (_CACHE[grid[-1]], grid[-1])
    x = d0
    while x + 0.002 < d:
        x += 0.002
        u = solve(x, u)
        _CACHE[round(x, 12)] = u
    u = solve(d, u)
    _CACHE[key] = u
    return u


def return_time(d, c, k):
    def ev(t, X, k_, d_):
        return X[0]
    ev.direction = 1
    s = solve_ivp(field, (0, 2.0), [0, -1, c], args=(k, d), method='DOP853', rtol=1e-12, atol=1e-14)
    s2 = solve_ivp(field, (2.0, 60.0), s.y[:, -1], args=(k, d), method='DOP853', rtol=1e-12, atol=1e-14,
                   events=ev)
    return float(s2.t_events[0][0])
