"""Floating-point helpers used only to choose box centres, frames and nominal
return times.  Nothing computed here is used as a bound."""
import numpy as np
from scipy.integrate import solve_ivp
E = 0.43
GAIN = 5.292434


def f(t, X, e=GAIN):
    x, y, z = X
    H = (x * (10 - y) - np.tanh(y / E)) / 2
    return [z * (1 - x) - x, H, e * np.tanh(z / E) * H + 1 - z]


def sec(t, X, e=GAIN):
    return X[0] - 0.5
sec.direction = 1


def ret(y, z, e=GAIN, tmin=1.0, var=False):
    """First upward return of (1/2,y,z) after tmin: (y1, z1, T, DP)."""
    def fv(t, Y):
        X = Y[:3]
        x, yy, zz = X
        H = (x * (10 - yy) - np.tanh(yy / E)) / 2
        b = np.tanh(zz / E)
        a = np.tanh(yy / E)
        J = np.array([[-zz - 1, 0, 1 - x],
                      [(10 - yy) / 2, -(x + (1 - a * a) / E) / 2, 0],
                      [0, 0, 0]])
        J[2] = e * b * J[1]
        J[2, 2] = e * (1 - b * b) / E * H - 1
        V = Y[3:].reshape(3, 3)
        return np.concatenate([f(t, X, e), (J @ V).ravel()])

    def ev(t, Y):
        return Y[0] - 0.5
    ev.direction = 1
    ev.terminal = True
    Y0 = np.concatenate([[0.5, y, z], np.eye(3).ravel()])
    s0 = solve_ivp(fv, [0, tmin], Y0, method='DOP853', rtol=1e-13, atol=1e-15)
    s = solve_ivp(fv, [tmin, 400], s0.y[:, -1], method='DOP853', rtol=1e-13, atol=1e-15, events=ev)
    T = s.t_events[0][0]
    Y = s.y_events[0][0]
    X = Y[:3]
    V = Y[3:].reshape(3, 3)
    F = np.array(f(0, X, e))
    Proj = np.eye(3) - np.outer(F, [1, 0, 0]) / F[0]
    DP = (Proj @ V)[1:, 1:]
    return X[1], X[2], T, DP


def frame(DP):
    w, V = np.linalg.eig(DP)
    w, V = w.real, V.real
    o = np.argsort(-np.abs(w))
    u, s = V[:, o[0]], V[:, o[1]]
    if u[0] < 0:
        u = -u
    if s[1] < 0:
        s = -s
    lw = np.linalg.inv(V[:, o])[0]  # left eigenvector row for the weak multiplier
    return w[o[0]], u / np.linalg.norm(u), s / np.linalg.norm(s)


def trace_point(y, z=None, e=GAIN):
    """Return a point on (approximately) the attractor trace near ordinate y."""
    if z is None:
        z = 1 + (8 - y) * 0.43
    y1, z1, _, _ = ret(y, z, e)
    # one more return lands within ~1e-7 of the trace; correct ordinate by
    # following the trace slope
    y2, z2, T, DP = ret(y1, z1, e)
    return y2, z2, T, DP
