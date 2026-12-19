"""Floating-point predictor of the blown-up small-cycle branch (no proof weight).

Chart q = p + delta (0, -1, c) on x = 1/2; unknowns (c, T, e).  The entropy gate
is used in its linearisation at p_y = 8 (sech^2(8/E) ~ 3e-16 is below float
resolution), which is adequate for centres of validated boxes.
"""
import numpy as np
from scipy.integrate import solve_ivp

E = 0.43
CP = 1 - np.tanh(8 / E) ** 2


def field(t, X, e, d):
    a, b, c = X
    G = (a * 2 - b / 2 - CP * b / E - d * a * b) / 2
    bz = np.tanh((1 + d * c) / E)
    return [-2 * a + c / 2 - d * a * c, G, e * bz * G - c]


def residual(u, d):
    c, T, e = u
    s = solve_ivp(field, (0, T), [0, -1, c], args=(e, d), method='DOP853', rtol=1e-13, atol=1e-15)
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


U0 = (0.43269230769230844, 16.019042244414084, 5.2924421938724397)


def branch(ds, u=U0):
    out, u = [], np.array(U0)
    for d in ds:
        u = solve(d, u)
        out.append(u.copy())
    return out


def return_time(d, c, e):
    """Floating-point first-return time to the chart section a = 0 (x = 1/2)
    with a increasing, from (0, -1, c) at scale d (no proof weight: used only as
    the integration horizon of a validated first return)."""
    def ev(t, X, e_, d_):
        return X[0]
    ev.direction = 1
    s = solve_ivp(field, (0, 2.0), [0, -1, c], args=(e, d), method='DOP853', rtol=1e-12, atol=1e-14)
    s2 = solve_ivp(field, (2.0, 60.0), s.y[:, -1], args=(e, d), method='DOP853', rtol=1e-12, atol=1e-14,
                   events=ev)
    return float(s2.t_events[0][0])
