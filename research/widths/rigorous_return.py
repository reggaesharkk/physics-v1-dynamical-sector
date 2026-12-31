"""Validated first-return maps for the soft-wall system with two gate widths.

Width-parameterised version of global-closure/rigorous_return.py (same Taylor
series with Lagrange remainder and Lohner-type mean-value transport) for

    x' = z(1-x) - x
    y' = (x(10-y) - tanh(y/E_y))/2
    z' = e tanh(z/E_z) y' + 1 - z = kappa rho(z) y' + 1 - z,

with (E_y, E_z) interval balls from widths.py and the gain coordinate
kappa = e tanh(1/E_z) (the attribute named e of a Chart is kappa).  The
z-gate enters only through rho = tanh(z/E_z)/tanh(1/E_z) and its derivative
OR/E_z (widths.rho0, widths.orho); the y-gate through E_y.

written in the chart q = p + delta*xi about the equilibrium p = (1/2, p_y, 1).
delta = 1 is the physical chart. delta may be an interval containing 0: the
rescaled field f(p + delta xi)/delta is written without division, using the
exact equilibrium identity (10 - p_y)/2 = tanh(p_y/E_y), valid for every E_y in
the box (p_y, TP, CP are enclosures over the box).

All quantities are arb balls; no midpoint is ever used as a bound unless the
discarded radius is transported into an explicit error term.
"""
from flint import arb, arb_mat, ctx

ctx.prec = 160
from widths import EY, EZ, TZ, SZ, rho0, orho
ONE = arb(1)
HALF = arb(1) / 2


def need(cond, *msg):
    if not cond:
        raise ArithmeticError(*msg)


def col(v):
    return arb_mat([[t] for t in v])


def tanhc(u):
    """Enclosure of tanh(u)/u for an arb u (value 1 at u = 0)."""
    if u.contains(0):
        m = abs(u).upper()
        m = arb(m)
        lo = (m.tanh() / m) if m > 0 else ONE
        return lo.union(ONE)
    return u.tanh() / u


# ---------------------------------------------------------------- equilibrium
def equilibrium_py(prec_bits=150):
    """Rigorous bracket of the unique p_y with (10 - p_y)/2 = tanh(p_y/E_y), for
    every E_y in the box (a sign change valid over the whole box).

    h(y) = (10 - y)/2 - tanh(y/E) is strictly decreasing, so a sign change on
    a bracket proves the root lies inside it.
    """
    def h(y):
        return (10 - y) / 2 - (y / EY).tanh()
    lo, hi = arb(8), arb(8) + arb('1e-13')
    need(h(lo) > 0 and h(hi) < 0)
    for _ in range(prec_bits):
        mid = ((lo + hi) / 2).mid()
        v = h(mid)
        if v > 0:
            lo = mid
        elif v < 0:
            hi = mid
        else:
            break
    return lo.union(hi), lo, hi


PY, PY_LO, PY_HI = equilibrium_py()
TP = (10 - PY) / 2           # = tanh(p_y/E_y) exactly at the true root
CP = 1 - TP * TP             # = sech^2(p_y/E_y)


def dot(a, b, k):
    s = a[0] * b[k]
    for i in range(1, k + 1):
        s += a[i] * b[k - i]
    return s


class Chart:
    """Chart q = p + delta*xi, gain coordinate kappa (attribute e; arb balls)."""

    def __init__(self, e, delta=ONE):
        self.e = arb(e)
        self.d = arb(delta)

    # physical point from chart coordinates
    def physical(self, xi):
        a, b, c = xi
        return HALF + self.d * a, PY + self.d * b, ONE + self.d * c

    def alpha0(self, b):
        # (tanh((p_y + d b)/E_y) - tanh(p_y/E_y))/d without division by d
        u = self.d * b / EY
        tu = u.tanh()
        return CP * (b / EY) * tanhc(u) / (1 + TP * tu)

    def field(self, xi):
        a, b, c = xi
        d, e = self.d, self.e
        al = self.alpha0(b)
        G = (a * (10 - PY) - b / 2 - al - d * a * b) / 2
        bz = rho0(d * c)
        return [-2 * a + c / 2 - d * a * c, G, e * bz * G - c]

    def series(self, xi, n, jac=True):
        """Taylor coefficients 0..n of the solution through xi, and of the
        Jacobian Df along it (coefficients 0..n-1 suffice for the transition
        series of order n)."""
        d, e = self.d, self.e
        X, Y, Z = [xi[0]], [xi[1]], [xi[2]]
        Al = [self.alpha0(xi[1])]
        Bz = [rho0(d * xi[2])]
        S, Gs, Hs, OB = [], [], [], []
        Js = []
        for k in range(n):
            S.append((CP if k == 0 else 0) - d * (2 * TP * Al[k] + d * dot(Al, Al, k)))
            Gs.append((X[k] * (10 - PY) - Y[k] / 2 - Al[k] - d * dot(X, Y, k)) / 2)
            Hs.append(e * dot(Bz, Gs, k) - Z[k])
            OB.append(orho(Bz, k))
            if jac:
                t = 1 if k == 0 else 0
                j00 = -2 * t - d * Z[k]
                j02 = HALF * t - d * X[k]
                j10 = ((10 - PY) * t - d * Y[k]) / 2
                j11 = -(HALF * t + d * X[k] + S[k] / EY) / 2
                r2 = [j10, j11]
                # third row: e*b*(row 2) + e*(1-b^2)*G*d/E in the last slot - delta_k0
                j20 = e * sum(Bz[i] * (((10 - PY) * (1 if k - i == 0 else 0) - d * Y[k - i]) / 2) for i in range(k + 1))
                j21 = -e * sum(Bz[i] * ((HALF * (1 if k - i == 0 else 0) + d * X[k - i] + S[k - i] / EY) / 2) for i in range(k + 1))
                j22 = e * d * dot(OB, Gs, k) / EZ - t
                Js.append(arb_mat([[j00, 0, j02], [j10, j11, 0], [j20, j21, j22]]))
            X.append((-2 * X[k] + Z[k] / 2 - d * dot(X, Z, k)) / (k + 1))
            Y.append(Gs[k] / (k + 1))
            Z.append(Hs[k] / (k + 1))
            Al.append(dot(S, Gs, k) / (EY * (k + 1)))
            Bz.append(d * dot(OB, Hs, k) / (EZ * (k + 1)))
        return [col([X[k], Y[k], Z[k]]) for k in range(n + 1)], Js

    def jacobian(self, xi):
        return self.series(xi, 1)[1][0]


ID = arb_mat([[1, 0, 0], [0, 1, 0], [0, 0, 1]])


def transition_series(Js, V0):
    """Coefficients of V' = J(t) V, V(0) = V0."""
    Vs = [V0]
    for k in range(len(Js)):
        acc = Js[0] * Vs[k]
        for i in range(1, k + 1):
            acc = acc + Js[i] * Vs[k - i]
        Vs.append(acc * (ONE / (k + 1)))
    return Vs


def horner(cs, h):
    r = cs[-1]
    for c in reversed(cs[:-1]):
        r = c + r * h
    return r


def rownorm(A):
    return max(sum(abs(v) for v in row) for row in A.tolist())


def entries(v):
    return list(v.entries())


def hull(a, b):
    return a.union(b)


# adapted basis (any invertible matrix is valid; this one is near the
# eigenbasis of Df(p) and reduces wrapping)
BP = arb_mat([[1, 0, 1], [arb('1.156'), arb('-1.813'), arb('-0.333')], [4, arb('.784'), arb('-2.5')]])
BQ = BP.inv()


class Flow:
    """Validated transport of the set c0 + M0 u + r0, u in [-1,1]^m, where
    c0 is a 3-vector of exact points, M0 a 3 x m ball matrix and r0 a 3-vector of
    centred balls."""

    def __init__(self, chart, order=24):
        self.ch = chart
        self.N = order

    def tube(self, X, h):
        F = self.ch.field(entries(X))
        rad = [3 * abs(h * v).upper() + 1e-16 for v in F]
        rad = [arb(r) for r in rad]
        for _ in range(40):
            T = [x + arb(0, r) for x, r in zip(entries(X), rad)]
            G = self.ch.field(T)
            ok = [abs(h * g) < r for g, r in zip(G, rad)]
            if all(ok):
                return T, G
            rad = [r * 2 if not o else r for r, o in zip(rad, ok)]
        raise ArithmeticError('tube')

    def run(self, c0, M0, r0, T, steps, record=False, domain=True, monitor=None, sections=True):
        """Returns (Zc, V, log): Zc encloses Phi_T(c0), V encloses D Phi_T on
        the whole initial set.  D Phi is carried as A + Qb E (A point matrix,
        Qb point matrix with rigorous inverse, E interval matrix), updated by
        the QR form of Lohner's method to suppress wrapping."""
        ch, N = self.ch, self.N
        h = arb(T) / steps
        need(h > 0)
        m = M0.ncols()
        U0 = col([arb(0, 1)] * m) if m else None
        R0 = col(r0)
        center = col(c0)
        A = ID
        Qb = ID
        E = arb_mat(3, 3)
        dx = col([0, 0, 0])
        log = []
        self.tubes = []
        for k in range(steps):
            dxh = col([v.union(0) for v in entries(dx)])
            AM = A * M0 if m else None
            EM = E * M0 if m else None
            X = center + (AM * U0 if m else 0) + A * R0 + Qb * ((EM * U0 if m else 0) + E * R0) + BP * dxh
            T_, G = self.tube(X, h)
            if domain:
                x, y, z = ch.physical(T_)
                need(0 < x < 1 and 0 < y < 10 and z > 0, 'domain', k)
            sx = T_[0]
            if sections and sx.contains(0):
                need(not G[0].contains(0), 'tangency', k)
                log.append((k, G[0] > 0))
            Dser, L = ch.series(T_, N)
            nL = rownorm(L[0])
            need(nL * h < arb('0.5'), 'step too large', k)
            Aser, _ = ch.series(entries(center), N, jac=False)
            Aser[-1] = Dser[-1]
            end = horner(Aser, h)
            _, J = ch.series(entries(X), N - 1)
            Vb = ID + arb_mat([[arb(0, 1)] * 3] * 3) * ((nL * h).exp() - 1)
            Rem = transition_series(L, Vb)[-1]
            Ust = horner(transition_series(J, ID) + [Rem], h)
            # centre error in the fixed adapted basis
            step = BQ * Ust * BP
            newc = end.mid()
            dx = step * dx + BQ * (end - newc)
            center = newc
            # derivative: A + Qb E  ->  S A + S Qb E
            SA = Ust * A
            An = SA.mid()
            Rres = SA - An
            Sm = Ust.mid()
            Mq = (Sm * Qb).mid()
            Qn = qr_orth(Mq)
            Qi = Qn.inv()
            E = (Qi * (Ust * Qb)) * E + Qi * Rres
            A, Qb = An, Qn
            if record:
                self.tubes.append((T_, Ust, h))
            if monitor is not None and monitor(k, A + Qb * E, X):
                self.stopped = k
                break
        Zc = center + BP * dx
        V = A + Qb * E
        return Zc, V, log


def qr_orth(Mp):
    import numpy as np
    a = np.array([[float(Mp[i, j].mid()) for j in range(3)] for i in range(3)])
    # order columns by decreasing norm for stability (Lohner's heuristic)
    q, _ = np.linalg.qr(a)
    return arb_mat([[arb(float(q[i, j])) for j in range(3)] for i in range(3)])


def first_return(chart, c0, M0, r0, T, steps, order=24, dt=None):
    """Validated first upward return to {xi_1 = 0} for the set c0 + M0 u + r0.

    Returns dict with:
      Pc   : enclosure of the return of the centre c0 (3-vector)
      DP   : enclosure of DP (3 x 3, chart coords) over the whole set
      tau  : return-time enclosure for the whole set
      img  : C0 enclosure of the returned set (mean-value form)
    Raises ArithmeticError if any hypothesis fails.
    """
    fl = Flow(chart, order)
    Zc, V, log = fl.run(c0, M0, r0, T, steps)
    m = M0.ncols()
    U0 = col([arb(0, 1)] * m) if m else col([])
    R0 = col(r0)

    def apply(Mat):
        return ((Mat * M0) * U0 if m else col([0, 0, 0])) + Mat * R0
    Z = Zc + apply(V)
    # crossing structure: initial block of upward hits from step 0, then
    # only downward hits, then a final upward block reaching the end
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
    # extension window
    if dt is None:
        fx = chart.field(entries(Zc))[0]
        need(fx > 0, 'centre speed')
        dt = arb((2 * abs(Z[0, 0]).upper() / fx.lower()).upper()) + arb('1e-40')
    dt = arb(dt)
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
    need(abs(tau) < dt, 'return window', tau, dt)
    # x strictly increasing on [T - dt, T + dt]; if a final block exists it
    # overlaps (its last step ends at T), so the whole final interval is monotone.
    ratio = [g / G[0] for g in G]
    Pc = col([Zc[i, 0] - Zc[0, 0] * ratio[i] for i in range(3)])
    JT = chart.jacobian(TR)
    Lj = rownorm(JT)
    pad = (Lj * dt).exp() - 1
    # D Phi_tau = I + int_0^tau J(Phi_s) D Phi_s ds with |tau| <= dt and
    # D Phi_s in I + pad [-1,1]^{3x3}: first-order form keeps J V together
    JV = JT * V
    Vt = V + arb(0, 1) * dt * (JV + JT * (arb_mat([[arb(0, 1)] * 3] * 3) * pad) * V)
    Proj = arb_mat([[(1 if i == j else 0) - (ratio[i] if j == 0 else 0) for j in range(3)] for i in range(3)])
    DP = Proj * Vt
    img = Pc + apply(DP)
    return dict(Pc=Pc, DP=DP, tau=arb(T) + tau, img=img, Z=Z, log=log, init=init, fin=fin)


# ---------------------------------------------------------------- orbital stage
def _fd(series_list, k):
    """k-th coefficient of the derivative of a series."""
    return (k + 1) * series_list[k + 1]


class Orbital:
    """Augmented orbital system in pseudo-time s in [0,1]:
        xi1' = c,  xi2' = c F2/F1,  xi3' = c F3/F1,  c' = 0,
    where F is the chart field.  Starting from xi1(0) = -c (c > 0) the section
    xi1 = 0 is reached exactly at s = 1, and xi1 < 0 for s < 1."""
    dim = 4

    def __init__(self, chart):
        self.ch = chart

    def _aux(self, X, Y, Z, n, Al, Bz):
        """Extend alpha and b series to order n given state series up to n."""
        ch = self.ch
        d = ch.d
        while len(Al) <= n:
            k = len(Al) - 1   # compute coefficient k+1 from derivative order k
            S = [(CP if i == 0 else 0) - d * (2 * TP * Al[i] + d * dot(Al, Al, i)) for i in range(k + 1)]
            OB = [orho(Bz, i) for i in range(k + 1)]
            dY = [_fd(Y, i) for i in range(k + 1)]
            dZ = [_fd(Z, i) for i in range(k + 1)]
            Al.append(dot(S, dY, k) / (EY * (k + 1)))
            Bz.append(d * dot(OB, dZ, k) / (EZ * (k + 1)))

    def series(self, w, n, jac=True):
        ch = self.ch
        d, e = ch.d, ch.e
        X, Y, Z, C = [w[0]], [w[1]], [w[2]], w[3]
        Al = [ch.alpha0(w[1])]
        Bz = [rho0(d * w[2])]
        Q2, Q3, F1s, Gs, F3s = [], [], [], [], []
        Js = []
        for k in range(n):
            # state known to order k; aux to order k
            self._aux(X, Y, Z, k, Al, Bz)
            S_k = (CP if k == 0 else 0) - d * (2 * TP * Al[k] + d * dot(Al, Al, k))
            F1s.append(-2 * X[k] + Z[k] / 2 - d * dot(X, Z, k))
            Gs.append((X[k] * (10 - PY) - Y[k] / 2 - Al[k] - d * dot(X, Y, k)) / 2)
            F3s.append(e * dot(Bz, Gs, k) - Z[k])
            # quotient series q = num/F1
            q2 = (Gs[k] - sum(Q2[i] * F1s[k - i] for i in range(k))) / F1s[0]
            q3 = (F3s[k] - sum(Q3[i] * F1s[k - i] for i in range(k))) / F1s[0]
            Q2.append(q2)
            Q3.append(q3)
            if jac:
                t = 1 if k == 0 else 0
                S = [(CP if i == 0 else 0) - d * (2 * TP * Al[i] + d * dot(Al, Al, i)) for i in range(k + 1)]
                OB = [orho(Bz, i) for i in range(k + 1)]
                # chart Jacobian rows (series coefficient k)
                g10 = [((10 - PY) * (1 if i == 0 else 0) - d * Y[i]) / 2 for i in range(k + 1)]
                g11 = [-(HALF * (1 if i == 0 else 0) + d * X[i] + S[i] / EY) / 2 for i in range(k + 1)]
                f10 = [-2 * (1 if i == 0 else 0) - d * Z[i] for i in range(k + 1)]
                f12 = [HALF * (1 if i == 0 else 0) - d * X[i] for i in range(k + 1)]
                h20 = [e * dot(Bz, g10, i) for i in range(k + 1)]
                h21 = [e * dot(Bz, g11, i) for i in range(k + 1)]
                h22 = [e * d * dot(OB, Gs, i) / EZ - (1 if i == 0 else 0) for i in range(k + 1)]
                # 1/F1 series to order k
                inv = [ONE / F1s[0]]
                for i in range(1, k + 1):
                    inv.append(-sum(inv[j] * F1s[i - j] for j in range(i)) / F1s[0])
                # d(c F_j/F1)/dxi = c (grad F_j - Q_j grad F1)/F1
                gF1 = [f10, [0] * (k + 1), f12]
                gF2 = [g10, g11, [0] * (k + 1)]
                gF3 = [h20, h21, h22]

                def entry(gj, Qj, m):
                    num = [gj[m][i] - dot(Qj, gF1[m], i) for i in range(k + 1)]
                    return C * dot(num, inv, k)
                row2 = [entry(gF2, Q2, m) for m in range(3)] + [Q2[k]]
                row3 = [entry(gF3, Q3, m) for m in range(3)] + [Q3[k]]
                Js.append(arb_mat([[0, 0, 0, t], row2, row3, [0, 0, 0, 0]]))
            X.append(C * (1 if k == 0 else 0) / (k + 1))
            Y.append(C * Q2[k] / (k + 1))
            Z.append(C * Q3[k] / (k + 1))
        return [col([X[k], Y[k], Z[k], (C if k == 0 else arb(0))]) for k in range(n + 1)], Js

    def field(self, w):
        F = self.ch.field(w[:3])
        return [w[3], w[3] * F[1] / F[0], w[3] * F[2] / F[0], arb(0)], F[0]


ID4 = arb_mat([[int(i == j) for j in range(4)] for i in range(4)])


def qr_orth_n(Mp, n):
    import numpy as np
    a = np.array([[float(Mp[i, j].mid()) for j in range(n)] for i in range(n)])
    q, _ = np.linalg.qr(a)
    return arb_mat([[arb(float(q[i, j])) for j in range(n)] for i in range(n)])


def run_orbital(chart, w0, M0, r0, steps=8, order=20):
    """Lohner transport of the 4D set w0 + M0 u + r0 over s in [0,1]."""
    sysm = Orbital(chart)
    N = order
    h = ONE / steps
    m = M0.ncols()
    U0 = col([arb(0, 1)] * m)
    R0 = col(r0)
    center = col(w0)
    A, Qb, Em = ID4, ID4, arb_mat(4, 4)
    dx = col([0, 0, 0, 0])
    for k in range(steps):
        dxh = col([v.union(0) for v in entries(dx)])
        X = center + (A * M0) * U0 + A * R0 + Qb * ((Em * M0) * U0 + Em * R0) + dxh
        Xe = entries(X)
        F0, f1 = sysm.field(Xe)
        rad = [arb(1.3 * abs(h * v).upper() + 1e-40) for v in F0]
        for _ in range(60):
            Tb = [x + arb(0, r) for x, r in zip(Xe, rad)]
            G, g1 = sysm.field(Tb)
            if not g1 > 0:
                raise ArithmeticError('orbital speed on tube')
            ok = [abs(h * g) < r for g, r in zip(G, rad)]
            if all(ok):
                break
            rad = [arb(1.25 * abs(h * g).upper() + 1e-40) if not o else r for r, o, g in zip(rad, ok, G)]
        else:
            raise ArithmeticError('orbital tube')
        need(g1 > 0, 'orbital speed')
        need(Tb[3] > 0, 'orbital span')
        Dser, L = sysm.series(Tb, N)
        nL = rownorm(L[0])
        need(nL * h < arb('0.5'), 'orbital step', nL)
        Aser, _ = sysm.series(entries(center), N, jac=False)
        Aser[-1] = Dser[-1]
        end = horner(Aser, h)
        _, J = sysm.series(Xe, N - 1)
        Vb = ID4 + arb_mat([[arb(0, 1)] * 4] * 4) * ((nL * h).exp() - 1)
        Rem = transition_series(L, Vb)[-1]
        Ust = horner(transition_series(J, ID4) + [Rem], h)
        newc = end.mid()
        dx = Ust * dx + (end - newc)
        center = newc
        SA = Ust * A
        An = SA.mid()
        Qn = qr_orth_n((Ust.mid() * Qb).mid(), 4)
        Qi = Qn.inv()
        Em = (Qi * (Ust * Qb)) * Em + Qi * (SA - An)
        A, Qb = An, Qn
    return center + dx, A + Qb * Em


def first_return_orbital(chart, c0, M0, r0, T1, steps, order=24, osteps=8, oorder=20):
    """First upward return using time flow to T1 and the orbital stage after.

    Returns dict(Pc, DPM, DPr, img): Pc encloses P(c0); DPM encloses DP M0 over
    the set (3 x m, chart coords); DPr encloses DP applied to the r0 box;
    img encloses P(set)."""
    fl = Flow(chart, order)
    Zc, V, log = fl.run(c0, M0, r0, T1, steps)
    ups = [k for k, s in log if s]
    downs = [k for k, s in log if not s]
    need(len(ups) > 0 and ups[0] == 0, 'initial block')
    init = 0
    while init + 1 in ups:
        init += 1
    need(all(k <= init for k in ups), 'upward hit before T1')
    need(len(downs) > 0 and all(k > init for k in downs), 'ordering')
    # orbital stage initial data: w = (xi, c) with c = -xi1
    m = M0.ncols()
    L0 = arb_mat([[1, 0, 0], [0, 1, 0], [0, 0, 1], [-1, 0, 0]])
    w0c = list(entries(L0 * Zc))
    w0 = [v.mid() for v in w0c]
    wr = [arb(0, (v - v.mid()).rad() + abs(v - v.mid()).upper()) for v in w0c]
    MV = L0 * V
    M1 = MV * M0
    R1 = MV * col(r0)
    r1 = [a + b for a, b in zip(wr, entries(R1))]
    # the initial set must have xi1 < 0 (c > 0)
    U0 = col([arb(0, 1)] * m)
    W0box = col(w0) + M1 * U0 + col(r1)
    need(W0box[3, 0] > 0, 'not before section at T1')
    Wc, DW = run_orbital(chart, w0, M1, r1, osteps, oorder)
    # Pc: return of c0 lies in the image of the centre data set w0 + r-part from Zc only
    # (enclose by mean value from w0)
    Pc_full = Wc + DW * col(wr)
    Pc = col([arb(0), Pc_full[1, 0], Pc_full[2, 0]])
    DPM4 = DW * M1
    DPr4 = DW * R1
    DPM = arb_mat([[DPM4[i, j] if i in (1, 2) else 0 for j in range(m)] for i in range(3)])
    DPr = col([DPr4[i, 0] if i in (1, 2) else 0 for i in range(3)])
    img = Pc + DPM * U0 + DPr
    DPf4 = DW * MV
    DPfull = arb_mat([[DPf4[i, j] if i in (1, 2) else 0 for j in range(3)] for i in range(3)])
    return dict(Pc=Pc, DPM=DPM, DPr=DPr, img=img, DPfull=DPfull, Wc=Wc)


class BackChart(Chart):
    """Time-reversed chart: xi' = -F(xi)."""

    def field(self, xi):
        return [-v for v in Chart.field(self, xi)]

    def series(self, xi, n, jac=True):
        S, J = Chart.series(self, xi, n, jac)
        S = [s * ((-1) ** k) for k, s in enumerate(S)]
        J = [j * (-((-1) ** k)) for k, j in enumerate(J)]
        return S, J
