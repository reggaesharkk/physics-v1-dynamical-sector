"""Gain-augmented validated first-return maps.

The gain e is adjoined as a fourth state variable with e' = 0, so that the
flow is transported on sets c0 + M0 u + r0 in R^4 and the derivative of the
return map with respect to the gain is carried by the same Lohner-type
mean-value form as the state derivative.  A gain interval S then enters the
return map linearly (through the fourth column of DP) instead of as an
untracked ball radius inside every Taylor coefficient.

The field, Taylor recursion and remainder bounds are those of
global-closure/rigorous_return.py (Chart.series), with one added Jacobian
column: d(z')/de = tanh(z/E) y' (chart-scaled).  Nothing else is changed.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'global-closure'))
import numpy as np
from flint import arb, arb_mat
import rigorous_return as RR
from rigorous_return import (E, ONE, HALF, PY, TP, CP, need, col, dot, entries,
                             horner, rownorm, transition_series, Chart)

ID4 = arb_mat([[1 if i == j else 0 for j in range(4)] for i in range(4)])
BP4 = arb_mat([[RR.BP[i, j] if i < 3 and j < 3 else (1 if i == j else 0) for j in range(4)] for i in range(4)])
BQ4 = BP4.inv()


class Chart4(Chart):
    """Physical chart (delta = 1) with state (x - 1/2, y - p_y, z - 1, e)."""

    def __init__(self, sign=1):
        Chart.__init__(self, arb(0))
        self.sign = sign            # +1 forward, -1 time-reversed

    def physical(self, xi):
        return Chart.physical(self, xi[:3])

    def field(self, xi):
        self.e = xi[3]
        f = Chart.field(self, xi[:3])
        return [self.sign * v for v in f] + [arb(0)]

    def series(self, xi, n, jac=True):
        e = xi[3]
        d = self.d
        X, Y, Z = [xi[0]], [xi[1]], [xi[2]]
        Al = [self.alpha0(xi[1])]
        Bz = [((ONE + d * xi[2]) / E).tanh()]
        S, Gs, Hs, OB, Js = [], [], [], [], []
        for k in range(n):
            S.append((CP if k == 0 else 0) - d * (2 * TP * Al[k] + d * dot(Al, Al, k)))
            Gs.append((X[k] * (10 - PY) - Y[k] / 2 - Al[k] - d * dot(X, Y, k)) / 2)
            BG = dot(Bz, Gs, k)
            Hs.append(e * BG - Z[k])
            OB.append((1 if k == 0 else 0) - dot(Bz, Bz, k))
            if jac:
                t = 1 if k == 0 else 0
                j00 = -2 * t - d * Z[k]
                j02 = HALF * t - d * X[k]
                j10 = ((10 - PY) * t - d * Y[k]) / 2
                j11 = -(HALF * t + d * X[k] + S[k] / E) / 2
                j20 = e * sum(Bz[i] * (((10 - PY) * (1 if k - i == 0 else 0) - d * Y[k - i]) / 2) for i in range(k + 1))
                j21 = -e * sum(Bz[i] * ((HALF * (1 if k - i == 0 else 0) + d * X[k - i] + S[k - i] / E) / 2) for i in range(k + 1))
                j22 = e * d * dot(OB, Gs, k) / E - t
                Js.append(arb_mat([[j00, 0, j02, 0], [j10, j11, 0, 0], [j20, j21, j22, BG], [0, 0, 0, 0]]))
            X.append((-2 * X[k] + Z[k] / 2 - d * dot(X, Z, k)) / (k + 1))
            Y.append(Gs[k] / (k + 1))
            Z.append(Hs[k] / (k + 1))
            Al.append(dot(S, Gs, k) / (E * (k + 1)))
            Bz.append(d * dot(OB, Hs, k) / (E * (k + 1)))
        ser = [col([X[k], Y[k], Z[k], e if k == 0 else arb(0)]) for k in range(n + 1)]
        if self.sign < 0:
            ser = [s * ((-1) ** k) for k, s in enumerate(ser)]
            Js = [j * (-((-1) ** k)) for k, j in enumerate(Js)]
        return ser, Js

    def jacobian(self, xi):
        return self.series(xi, 1)[1][0]


def qr_orth4(Mp):
    a = np.array([[float(Mp[i, j].mid()) for j in range(4)] for i in range(4)])
    q, _ = np.linalg.qr(a)
    return arb_mat([[arb(float(q[i, j])) for j in range(4)] for i in range(4)])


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
        h = arb(T) / steps
        need(h > 0)
        m = M0.ncols()
        U0 = col([arb(0, 1)] * m)
        R0 = col(r0)
        center = col(c0)
        A, Qb, Em = ID4, ID4, arb_mat(4, 4)
        dx = col([0, 0, 0, 0])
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
            Vb = ID4 + arb_mat([[arb(0, 1)] * 4] * 4) * ((nL * h).exp() - 1)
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
    ratio = [g / G[0] for g in G]
    Pc = col([Zc[i, 0] - Zc[0, 0] * ratio[i] for i in range(4)])
    JT = chart.jacobian(TR)
    pad = (rownorm(JT) * dt).exp() - 1
    Vt = V + arb(0, 1) * dt * (JT * V + JT * (arb_mat([[arb(0, 1)] * 4] * 4) * pad) * V)
    Proj = arb_mat([[(1 if i == j else 0) - (ratio[i] if j == 0 else 0) for j in range(4)] for i in range(4)])
    DP = Proj * Vt
    return dict(Pc=Pc, DP=DP, tau=arb(T) + tau, img=Pc + apply(DP), Z=Z, log=log)
