"""Gain-augmented validated first-return maps (two gate widths, gain kappa).

Width-parameterised version of slab/rr4.py: E is replaced by E_y in the
y-gate and by E_z in the z-gate, tanh(z/E) by rho(z) = tanh(z/E_z)/tanh(1/E_z)
and the gain e by kappa = e tanh(1/E_z) (widths.py).  The gain column is
d(z')/d kappa = rho(z) y'.

The gain e is adjoined as a fourth state variable with e' = 0, so that the
flow is transported on sets c0 + M0 u + r0 in R^4 and the derivative of the
return map with respect to the gain is carried by the same Lohner-type
mean-value form as the state derivative.  A gain interval S then enters the
return map linearly (through the fourth column of DP) instead of as an
untracked ball radius inside every Taylor coefficient.

The field, Taylor recursion and remainder bounds are those of
global-closure/rigorous_return.py (Chart.series), with one added Jacobian
column of the original: d(z')/de = tanh(z/E) y' (chart-scaled).  Nothing else
is changed.
"""
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
if _HERE not in _sys.path:
    _sys.path.insert(0, _HERE)
import wpath  # noqa: F401  (pinned floating-point environment, module order)
import os, sys
import numpy as np
from flint import arb, arb_mat
import rigorous_return as RR
from rigorous_return import (ONE, HALF, PY, TP, CP, need, col, dot, entries,
                             horner, rownorm, transition_series, Chart)
from widths import EY, EZ, TZ, SZ

def _ident(n):
    return arb_mat([[1 if i == j else 0 for j in range(n)] for i in range(n)])


def _basis(n):
    return arb_mat([[RR.BP[i, j] if i < 3 and j < 3 else (1 if i == j else 0) for j in range(n)] for i in range(n)])


ID4, BP4 = _ident(4), _basis(4)
BQ4 = BP4.inv()
_BASES = {}


def bases(n):
    if n not in _BASES:
        B = _basis(n)
        _BASES[n] = (_ident(n), B, B.inv())
    return _BASES[n]


def _zgate(ez):
    """t = tanh(1/E_z) and s = 2/sinh(2/E_z) for an E_z ball (a state value or
    the global box)."""
    if ez is EZ:
        return TZ, SZ
    return (ONE / ez).tanh(), 2 / (2 / ez).sinh()


def _rho0(w, ez, t, s):
    tw = (w / ez).tanh()
    return 1 + s * tw / (1 + t * tw)


def _orho(Rz, k, t, s):
    rt = [Rz[0] - 1] + list(Rz[1:k + 1])
    return (s if k == 0 else 0) - t * (2 * rt[k] + dot(rt, rt, k))


def chart_series(xi, n, jac, d, alpha0, i_d=None, i_z=None, sign=1, i_y=None):
    """Taylor coefficients 0..n of the solution and 0..n-1 of the Jacobian for
    the gain-augmented chart field with state (xi_1, xi_2, xi_3, kappa[, delta]
    [, E_z]).  i_d: index of the scale state (None: delta = d is a parameter);
    i_z: index of the E_z state (None: E_z is the global ball of widths.py).

    z-gate: rho = tanh((1 + delta c)/E_z)/t, d rho/dc = delta OR/E_z,
    d rho/d delta = c OR/E_z and
        d rho/dE_z = (s rho - z OR)/E_z^2
                   = (s (rho - 1) - s w + z t (2 (rho - 1) + (rho - 1)^2))/E_z^2,
    w = delta c, z = 1 + w (the second form has no cancellation at z = 1).

    i_y: index of an E_y state, physical chart only (d exactly 1).  The chart
    translation p_y and TP = tanh(p_y/E_y) = (10 - p_y)/2 stay balls over the
    width box (their variation is below 1e-14); the y-gate is
    alpha0 = tanh(y/E_y) - TP, y = p_y + xi_2, with
        d G/d E_y = (y/(2 E_y^2)) sech^2(y/E_y),
    so the E_y interval enters through a mean-value column instead of the
    quotient form CP (b/E_y) tanhc/(1 + TP tanh), which over an E_y ball has
    CP around 0 and overestimates the gate far from p (FAILED.md W3)."""
    e = xi[3]
    ez = xi[i_z] if i_z is not None else EZ
    if i_y is not None:
        need(i_d is None and d.is_exact() and d == 1, 'E_y state needs the physical chart')
        ey = xi[i_y]
    else:
        ey = EY
    t_, s_ = _zgate(ez)
    nst = len(xi)
    X, Y, Z = [xi[0]], [xi[1]], [xi[2]]
    Al = [((PY + xi[1]) / ey).tanh() - TP if i_y is not None else alpha0(xi[1])]
    Bz = [_rho0(d * xi[2], ez, t_, s_)]
    S, Gs, Hs, OB, Js = [], [], [], [], []
    for k in range(n):
        S.append((CP if k == 0 else 0) - d * (2 * TP * Al[k] + d * dot(Al, Al, k)))
        Gs.append((X[k] * (10 - PY) - Y[k] / 2 - Al[k] - d * dot(X, Y, k)) / 2)
        BG = dot(Bz, Gs, k)
        Hs.append(e * BG - Z[k])
        OB.append(_orho(Bz, k, t_, s_))
        if jac:
            t = 1 if k == 0 else 0
            J = [[arb(0)] * nst for _ in range(nst)]
            J[0][0] = -2 * t - d * Z[k]
            J[0][2] = HALF * t - d * X[k]
            J[1][0] = ((10 - PY) * t - d * Y[k]) / 2
            J[1][1] = -(HALF * t + d * X[k] + S[k] / ey) / 2
            J[2][0] = e * sum(Bz[i] * (((10 - PY) * (1 if k - i == 0 else 0) - d * Y[k - i]) / 2) for i in range(k + 1))
            J[2][1] = -e * sum(Bz[i] * ((HALF * (1 if k - i == 0 else 0) + d * X[k - i] + S[k - i] / ey) / 2) for i in range(k + 1))
            J[2][2] = e * d * dot(OB, Gs, k) / ez - t
            J[2][3] = BG
            if i_d is not None:
                AlD = [(dot(Y, S, i) / EY - Al[i]) / d for i in range(k + 1)]
                GD = [(-AlD[i] - dot(X, Y, i)) / 2 for i in range(k + 1)]
                BzD = [dot(OB, Z, i) / ez for i in range(k + 1)]
                J[0][i_d] = -dot(X, Z, k)
                J[1][i_d] = GD[k]
                J[2][i_d] = e * (dot(BzD, Gs, k) + dot(Bz, GD, k))
            if i_z is not None:
                rt = [Bz[0] - 1] + Bz[1:k + 1]
                ws = [d * Z[i] for i in range(k + 1)]
                zp = [(1 if i == 0 else 0) + ws[i] for i in range(k + 1)]
                Q = [t_ * (2 * rt[i] + dot(rt, rt, i)) for i in range(k + 1)]
                ez2 = ez * ez
                PE = [(s_ * rt[i] - s_ * ws[i] + dot(zp, Q, i)) / ez2 for i in range(k + 1)]
                J[2][i_z] = e * dot(PE, Gs, k)
            if i_y is not None:
                ey2 = 2 * ey * ey
                GY = [(PY * S[i] + dot(Y, S, i)) / ey2 for i in range(k + 1)]
                J[1][i_y] = GY[k]
                J[2][i_y] = e * dot(Bz, GY, k)
            Js.append(arb_mat(J))
        X.append((-2 * X[k] + Z[k] / 2 - d * dot(X, Z, k)) / (k + 1))
        Y.append(Gs[k] / (k + 1))
        Z.append(Hs[k] / (k + 1))
        Al.append(dot(S, Gs, k) / (ey * (k + 1)))
        Bz.append(d * dot(OB, Hs, k) / (ez * (k + 1)))
    ser = []
    for k in range(n + 1):
        row = [X[k], Y[k], Z[k]] + [xi[j] if k == 0 else arb(0) for j in range(3, nst)]
        ser.append(col(row))
    if sign < 0:
        ser = [s * ((-1) ** k) for k, s in enumerate(ser)]
        Js = [j * (-((-1) ** k)) for k, j in enumerate(Js)]
    return ser, Js


class Chart4(Chart):
    """Chart q = p + delta*xi (delta = 1: physical; delta may be a ball containing 0)
    with state (xi_1, xi_2, xi_3, kappa) or (xi_1, xi_2, xi_3, kappa, E_z): with
    five entries the z-width is a tracked constant state (mean-value column
    d f/d E_z), with four it is the global ball of widths.py."""

    def __init__(self, sign=1, delta=None):
        Chart.__init__(self, arb(0), arb(1) if delta is None else delta)
        self.sign = sign            # +1 forward, -1 time-reversed

    def physical(self, xi):
        return Chart.physical(self, xi[:3])

    def _ez(self, xi):
        return xi[4] if len(xi) > 4 else EZ

    def field(self, xi):
        e, d = xi[3], self.d
        ez = self._ez(xi)
        t_, s_ = _zgate(ez)
        a, b, c = xi[:3]
        if len(xi) > 5:            # (.., kappa, E_z, E_y): physical chart only
            need(d.is_exact() and d == 1, 'E_y state needs the physical chart')
            al = ((PY + b) / xi[5]).tanh() - TP
        else:
            al = self.alpha0(b)
        G = (a * (10 - PY) - b / 2 - al - d * a * b) / 2
        bz = _rho0(d * c, ez, t_, s_)
        f = [-2 * a + c / 2 - d * a * c, G, e * bz * G - c]
        return [self.sign * v for v in f] + [arb(0)] * (len(xi) - 3)

    def series(self, xi, n, jac=True):
        return chart_series(xi, n, jac, self.d, self.alpha0, None, 4 if len(xi) > 4 else None, self.sign,
                            5 if len(xi) > 5 else None)

    def jacobian(self, xi):
        return self.series(xi, 1)[1][0]


def qr_orth4(Mp):
    n = Mp.nrows()
    a = np.array([[float(Mp[i, j].mid()) for j in range(n)] for i in range(n)])
    q, _ = np.linalg.qr(a)
    return arb_mat([[arb(float(q[i, j])) for j in range(n)] for i in range(n)])


class Flow4:
    """Validated transport of c0 + M0 u + r0 in R^4 (Lohner QR form)."""

    def __init__(self, chart, order=12):
        self.ch, self.N = chart, order

    def tube(self, X, h):
        F = self.ch.field(entries(X))
        rad = [arb(3 * abs(h * v).upper() + 1e-16) for v in F]
        for _ in range(40):
            T = [x + arb(0, r) for x, r in zip(entries(X), rad)]
            G = self.ch.field(T)
            ok = [abs(h * g) < r for g, r in zip(G, rad)]
            if all(ok):
                return T, G
            rad = [r * 2 if not o else r for r, o in zip(rad, ok)]
        raise ArithmeticError('tube')

    def run(self, c0, M0, r0, T, steps, domain=True, monitor=None, sections=True):
        ch, N = self.ch, self.N
        n = len(c0)
        ID4, BP4, BQ4 = bases(n)
        h = arb(T) / steps
        need(h > 0)
        m = M0.ncols()
        U0 = col([arb(0, 1)] * m)
        R0 = col(r0)
        center = col(c0)
        A, Qb, Em = ID4, ID4, arb_mat(n, n)
        dx = col([0] * n)
        log = []
        for k in range(steps):
            dxh = col([v.union(0) for v in entries(dx)])
            X = center + (A * M0) * U0 + A * R0 + Qb * ((Em * M0) * U0 + Em * R0) + BP4 * dxh
            T_, G = self.tube(X, h)
            if domain:
                x, y, z = ch.physical(T_)
                need(0 < x < 1 and 0 < y < 10 and z > 0, 'domain', k)
            if sections and T_[0].contains(0):
                need(not G[0].contains(0), 'tangency', k)
                log.append((k, G[0] > 0))
            Dser, L = ch.series(T_, N)
            nL = rownorm(L[0])
            need(nL * h < arb('0.5'), 'step too large', k)
            Aser, _ = ch.series(entries(center), N, jac=False)
            Aser[-1] = Dser[-1]
            end = horner(Aser, h)
            _, J = ch.series(entries(X), N - 1)
            Vb = ID4 + arb_mat([[arb(0, 1)] * n] * n) * ((nL * h).exp() - 1)
            Rem = transition_series(L, Vb)[-1]
            Ust = horner(transition_series(J, ID4) + [Rem], h)
            step = BQ4 * Ust * BP4
            newc = end.mid()
            dx = step * dx + BQ4 * (end - newc)
            center = newc
            SA = Ust * A
            An = SA.mid()
            Rres = SA - An
            Qn = qr_orth4((Ust.mid() * Qb).mid())
            Qi = Qn.inv()
            Em = (Qi * (Ust * Qb)) * Em + Qi * Rres
            A, Qb = An, Qn
            if monitor is not None and monitor(k, A + Qb * Em, X):
                self.stopped = k
                break
        return center + BP4 * dx, A + Qb * Em, log


def first_return4(chart, c0, M0, r0, T, steps, order=12):
    """As rigorous_return.first_return, in the gain-augmented state space."""
    Zc, V, log = Flow4(chart, order).run(c0, M0, r0, T, steps)
    U0 = col([arb(0, 1)] * M0.ncols())
    R0 = col(r0)

    def apply(Mat):
        return (Mat * M0) * U0 + Mat * R0
    Z = Zc + apply(V)
    ups = [k for k, s in log if s]
    downs = [k for k, s in log if not s]
    need(len(ups) > 0 and ups[0] == 0, 'initial block')
    init = 0
    while init + 1 in ups:
        init += 1
    fin = [k for k in ups if k > init]
    if fin:
        need(fin == list(range(fin[0], steps)), 'final block')
    need(all(init < k < (fin[0] if fin else steps) for k in downs), 'ordering')
    need(len(downs) > 0, 'no lower/upper alternation')
    fx = chart.field(entries(Zc))[0]
    need(fx > 0, 'centre speed')
    dt = arb((2 * abs(Z[0, 0]).upper() / fx.lower()).upper()) + arb('1e-40')
    F0 = chart.field(entries(Z))
    rad = [arb(3 * abs(dt * v).upper() + 1e-30) for v in F0]
    for _ in range(40):
        TR = [z + arb(0, r) for z, r in zip(entries(Z), rad)]
        G = chart.field(TR)
        ok = [abs(dt * g) < r for g, r in zip(G, rad)]
        if all(ok):
            break
        rad = [r * 2 if not o else r for r, o in zip(rad, ok)]
    else:
        raise ArithmeticError('return tube')
    need(G[0] > 0, 'return speed')
    tau = (-Z[0, 0]) / G[0]
    need(abs(tau) < dt, 'return window')
    n = len(c0)
    ratio = [g / G[0] for g in G]
    Pc = col([Zc[i, 0] - Zc[0, 0] * ratio[i] for i in range(n)])
    JT = chart.jacobian(TR)
    pad = (rownorm(JT) * dt).exp() - 1
    Vt = V + arb(0, 1) * dt * (JT * V + JT * (arb_mat([[arb(0, 1)] * n] * n) * pad) * V)
    Proj = arb_mat([[(1 if i == j else 0) - (ratio[i] if j == 0 else 0) for j in range(n)] for i in range(n)])
    DP = Proj * Vt
    return dict(Pc=Pc, DP=DP, tau=arb(T) + tau, img=Pc + apply(DP), Z=Z, log=log)


class Chart5(Chart4):
    """Blow-up chart q = p + delta*xi with the scale delta adjoined as a fifth
    state (delta' = 0): state (xi_1, xi_2, xi_3, kappa, delta[, E_z]).  The
    Jacobian column d/d delta is exact; the saturated entropy-gate term enters
    through d alpha0/d delta = (b S/E_y - alpha0)/delta (series division by the
    state delta, which must stay away from 0)."""

    def __init__(self, sign=1):
        Chart4.__init__(self, sign)

    def physical(self, xi):
        d = xi[4]
        return HALF + d * xi[0], PY + d * xi[1], ONE + d * xi[2]

    def _ez(self, xi):
        return xi[5] if len(xi) > 5 else EZ

    def field(self, xi):
        self.d = xi[4]
        f = Chart4.field(self, xi[:4] + ([xi[5]] if len(xi) > 5 else []))
        return f[:4] + [arb(0)] * (len(xi) - 4)

    def series(self, xi, n, jac=True):
        self.d = xi[4]
        return chart_series(xi, n, jac, xi[4], self.alpha0, 4, 5 if len(xi) > 5 else None, self.sign)
