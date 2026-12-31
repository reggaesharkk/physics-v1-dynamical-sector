"""Second-order directional jets of the blow-up shooting map as state VALUES.

Width-parameterised version of hopf/c2eps.py (widths.py): entropy gate w with
E_y; z-gate rho = tanh((1 + delta c)/E_z)/tanh(1/E_z), evaluated as an eps-jet
by rho = 1 + s tw/(1 + t tw), tw = tanh(delta c/E_z), with derivative OR/E_z;
the gain state e is kappa = e tanh(1/E_z).  The z-width E_z is an eighth
constant state (index IZ), so that its interval enters through a mean-value
column (d f_c/d E_z = kappa G d rho/d E_z, d rho/d E_z = (s rho - z OR)/E_z^2,
evaluated without cancellation as in rr4.chart_series) and not as an untracked
ball; t = tanh(1/E_z) and s = (1 - t^2)/t are computed from that state.

Chart and state as in c2blow.py: xi = (a, b, c, w, e, T, delta), rescaled time
s in [0, 1], d xi/ds = (T f(a, b, c, w; e, delta), 0, 0, 0), with the entropy
gate state w (see c2blow.py for the division-free construction).

Along a straight parameter line p(eps) = p + eps * dv (p = (delta, c, T, e)),
the initial state xi0(p(eps)) and the flow give a curve X(eps) = Phi(xi0(p(eps)))
with Taylor coefficients X = x0 + eps x1 + eps^2 x2 + O(eps^3).  The truncated
eps-jet of the field, X' = F(X) mod eps^3, is an ODE in R^21 whose Jacobian is
block lower-triangular Toeplitz,

    [[J0, 0, 0], [J1, J0, 0], [J2, J1, J0]],   J_k = eps-coefficient k of DF(X(eps)),

and needs only first derivatives of the field.  The final values x2(1) are
(1/2) D^2 Phi~[dv, dv]; they are enclosed as VALUES of the first-order
QR-Lohner method, so the second derivatives are not read from a derivative
output (the cause of the wrapping in c2blow.py, see FAILED.md).

The direction dv = (1, c', T', e') is an interval vector; the result is valid
for every dv in that box, hence for the true branch direction whenever the
first-order enclosure of (c', T', e') lies in the box (checked by the caller).
"""
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
if _HERE not in _sys.path:
    _sys.path.insert(0, _HERE)
import wpath  # noqa: F401
import sys
from flint import arb, arb_mat
from rigorous_return import ONE, HALF, PY, TP, CP, need, col, entries, horner, rownorm, transition_series
from c2blow import qr_orth, w0_value, W1, W2, U_MAX, W1X, W2X, U_MAX_EXT
from widths import EY, TZ, SZ
from widths import EZ as EZW     # (EZ is the zero eps-jet below)


def wbounds(dc, rd):
    """Bounds of w0', w0'' valid on the scale range |delta| <= |dc| + rd."""
    if abs(dc) + rd <= EY * U_MAX:
        return W1, W2
    need(abs(dc) + rd <= EY * U_MAX_EXT, 'delta range')
    return W1X, W2X

NB = 8
IA, IB, IC, IW, IE, IT, ID, IZ = range(8)
NA = 3 * NB
IDA = arb_mat([[1 if i == j else 0 for j in range(NA)] for i in range(NA)])
Z0 = arb(0)


class EJ:
    """Truncated eps-jet v0 + v1 eps + v2 eps^2 over arb."""
    __slots__ = ('v',)

    def __init__(self, v0, v1=Z0, v2=Z0):
        self.v = (v0, v1, v2)

    def __add__(s, o):
        if isinstance(o, EJ):
            return EJ(s.v[0] + o.v[0], s.v[1] + o.v[1], s.v[2] + o.v[2])
        return EJ(s.v[0] + o, s.v[1], s.v[2])
    __radd__ = __add__

    def __neg__(s):
        return EJ(-s.v[0], -s.v[1], -s.v[2])

    def __sub__(s, o):
        return s + (-o)

    def __rsub__(s, o):
        return (-s) + o

    def __mul__(s, o):
        if isinstance(o, EJ):
            a, b = s.v, o.v
            return EJ(a[0] * b[0], a[0] * b[1] + a[1] * b[0], a[0] * b[2] + a[1] * b[1] + a[2] * b[0])
        return EJ(s.v[0] * o, s.v[1] * o, s.v[2] * o)
    __rmul__ = __mul__

    def tanh(s):
        t0 = s.v[0].tanh()
        o = 1 - t0 * t0
        return EJ(t0, o * s.v[1], o * s.v[2] - t0 * o * s.v[1] * s.v[1])

    def inv(s):
        """1/(v0 + v1 eps + v2 eps^2) mod eps^3."""
        i0 = ONE / s.v[0]
        i1 = -s.v[1] * i0 * i0
        return EJ(i0, i1, (s.v[1] * s.v[1] * i0 - s.v[2]) * i0 * i0)


EZ = EJ(Z0)


def dot(a, b, k):
    s = a[0] * b[k]
    for i in range(1, k + 1):
        s = s + a[i] * b[k - i]
    return s


def conv(u, v, n):
    return [dot(u, v, k) for k in range(n)]


def to_jets(X):
    """21 arb -> 7 EJ (blocks x0, x1, x2); 7 arb -> 7 EJ with zero jets."""
    if len(X) == NB:
        return [EJ(X[i]) for i in range(NB)]
    if len(X) == 2 * NB:
        return [EJ(X[i], X[NB + i]) for i in range(NB)]
    return [EJ(X[i], X[NB + i], X[2 * NB + i]) for i in range(NB)]


def base_series(X, n, jac=True):
    nj = len(X) // NB
    """Time-Taylor coefficients 0..n of the jet state; if jac, coefficients
    0..n-1 of the 21 x 21 Jacobian of the jet field."""
    a0, b0, c0, w0, e, T, d, ez = to_jets(X)
    Xs, Ys, Zs, Ws = [a0], [b0], [c0], [w0]
    ezi = ez.inv()
    tz = ezi.tanh()
    sz = (ONE - tz * tz) * tz.inv()
    tw = (d * c0 * ezi).tanh()
    Bz = [tw * sz * (tw * tz + ONE).inv() + ONE]
    S, Gs, Hs, OB, F1, SG = [], [], [], [], [], []
    for k in range(n):
        S.append((d * (Ws[k] * (2 * TP) + d * dot(Ws, Ws, k))) * (-1) + (CP if k == 0 else 0))
        Gs.append((Xs[k] * (10 - PY) - Ys[k] * HALF - Ws[k] - d * dot(Xs, Ys, k)) * HALF)
        Hs.append(e * dot(Bz, Gs, k) - Zs[k])
        rt = [Bz[0] - ONE] + Bz[1:k + 1]
        OB.append((rt[k] * 2 + dot(rt, rt, k)) * (-1) * tz + (sz if k == 0 else EZ))
        F1.append(Xs[k] * (-2) + Zs[k] * HALF - d * dot(Xs, Zs, k))
        SG.append(dot(S, Gs, k))
        r = ONE / (k + 1)
        Xs.append(T * F1[k] * r)
        Ys.append(T * Gs[k] * r)
        Zs.append(T * Hs[k] * r)
        Ws.append(T * SG[k] * (r / EY))
        Bz.append(T * d * dot(OB, Hs, k) * ezi * r)
    ser = []
    for k in range(n + 1):
        row = [Xs[k], Ys[k], Zs[k], Ws[k]] + ([e, T, d, ez] if k == 0 else [EZ, EZ, EZ, EZ])
        ser.append(col([row[i].v[j] for j in range(nj) for i in range(NB)]))
    if not jac:
        return ser, None
    m = n
    A, Bs, Cs, Wsr = Xs[:m], Ys[:m], Zs[:m], Ws[:m]
    BZ, O = Bz[:m], OB[:m]
    one = [EJ(ONE)] + [EZ] * (m - 1)
    dS = [d] + [EZ] * (m - 1)

    def sc(u, c):
        return [x * c for x in u]

    def add(*us):
        return [sum(xs[1:], xs[0]) for xs in zip(*us)]
    # G partials
    Ga = [x * HALF for x in add(sc(one, 10 - PY), [x * (-1) for x in conv(dS, Bs, m)])]
    Gb = [x * HALF for x in add(sc(one, -HALF), [x * (-1) for x in conv(dS, A, m)])]
    Gw = sc(one, -HALF)
    Gd = [x * (-HALF) for x in conv(A, Bs, m)]
    Gser = Gs[:m]
    # bz partials
    bzc = [x * d * ezi for x in O]
    bzd = [x * ezi for x in conv(O, Cs, m)]
    # d rho/d E_z along the solution (no cancellation at z = 1)
    rtm = [BZ[0] - ONE] + BZ[1:m]
    wsm = [d * x for x in Cs]
    zpm = [wsm[0] + ONE] + wsm[1:]
    Qm = [(rtm[i] * 2 + dot(rtm, rtm, i)) * tz for i in range(m)]
    ezi2 = ezi * ezi
    PEm = [(sz * rtm[i] - sz * wsm[i] + dot(zpm, Qm, i)) * ezi2 for i in range(m)]
    # S partials
    Sw = [x * (-1) for x in add(sc(dS, 2 * TP), [x * 2 for x in conv(conv(dS, dS, m), Wsr, m)])]
    Sd = [x * (-1) for x in add(sc(Wsr, 2 * TP), [x * 2 for x in conv(dS, conv(Wsr, Wsr, m), m)])]
    Sser = S[:m]
    eBz = [x * e for x in BZ]
    P = {}
    # row a: fa = -2a + c/2 - d a c
    P[(IA, IA)] = add(sc(one, -2), [x * (-1) for x in conv(dS, Cs, m)])
    P[(IA, IC)] = add(sc(one, HALF), [x * (-1) for x in conv(dS, A, m)])
    P[(IA, ID)] = [x * (-1) for x in conv(A, Cs, m)]
    P[(IA, IT)] = F1[:m]
    # row b: G
    P[(IB, IA)], P[(IB, IB)], P[(IB, IW)], P[(IB, ID)] = Ga, Gb, Gw, Gd
    P[(IB, IT)] = Gser
    # row c: e bz G - c
    P[(IC, IA)] = conv(eBz, Ga, m)
    P[(IC, IB)] = conv(eBz, Gb, m)
    P[(IC, IW)] = conv(eBz, Gw, m)
    P[(IC, IC)] = add([x * e for x in conv(bzc, Gser, m)], sc(one, -1))
    P[(IC, ID)] = [x * e for x in add(conv(bzd, Gser, m), conv(BZ, Gd, m))]
    P[(IC, IE)] = conv(BZ, Gser, m)
    P[(IC, IZ)] = [x * e for x in conv(PEm, Gser, m)]
    P[(IC, IT)] = Hs[:m]
    # row w: S G / E_y
    iE = ONE / EY
    P[(IW, IA)] = [x * iE for x in conv(Sser, Ga, m)]
    P[(IW, IB)] = [x * iE for x in conv(Sser, Gb, m)]
    P[(IW, IW)] = [x * iE for x in add(conv(Sw, Gser, m), conv(Sser, Gw, m))]
    P[(IW, ID)] = [x * iE for x in add(conv(Sd, Gser, m), conv(Sser, Gd, m))]
    P[(IW, IT)] = [x * iE for x in SG[:m]]
    Ls = []
    for k in range(m):
        L = arb_mat(nj * NB, nj * NB)
        for (i, j), s in P.items():
            fac = s[k] if j == IT else s[k] * T
            for r in range(nj):          # block row r, block column r - q
                for q in range(r + 1):
                    v = fac.v[q]
                    L[r * NB + i, (r - q) * NB + j] += v
        Ls.append(L)
    return ser, Ls


def field(X):
    ser, _ = base_series(X, 1, jac=False)
    return entries(ser[1])


def tube(wv, h):
    Fv = field(wv)
    rad = [arb(3 * abs(h * v).upper() + 1e-16) for v in Fv]
    for _ in range(80):
        Tb = [x + arb(0, r) for x, r in zip(wv, rad)]
        G = field(Tb)
        ok = [abs(h * g) < r for g, r in zip(G, rad)]
        if all(ok):
            return Tb
        rad = [r * 2 if not o else r for r, o in zip(rad, ok)]
    raise ArithmeticError("tube", [ (abs(h*g).upper(), r) for g,r in zip(G,rad) if not abs(h*g) < r][:3])


def run(c0, M0, steps, order=10):
    N = order
    na = M0.nrows()
    IDA = arb_mat([[1 if i == j else 0 for j in range(na)] for i in range(na)])
    h = ONE / steps
    m = M0.ncols()
    U0 = col([arb(0, 1)] * m)
    center = col(c0)
    A, Qb, Em = IDA, IDA, arb_mat(na, na)
    dx = col([0] * na)
    for k in range(steps):
        dxh = col([v.union(0) for v in entries(dx)])
        X = center + (A * M0) * U0 + Qb * ((Em * M0) * U0) + dxh
        try:
            T_ = tube(entries(X), h)
        except ArithmeticError as ex:
            raise ArithmeticError('tube at step', k, ex.args)
        d = T_[ID]
        x, y, z = HALF + d * T_[0], PY + d * T_[1], ONE + d * T_[2]
        need(0 < x < 1 and 0 < y < 10 and z > 0, 'domain', k)
        Dser, L = base_series(T_, N)
        nL = rownorm(L[0])
        need(nL * h < arb('0.5'), 'step too large', k)
        Aser, _ = base_series(entries(center), N, jac=False)
        Aser[-1] = Dser[-1]
        end = horner(Aser, h)
        _, J = base_series(entries(X), N - 1)
        Vb = IDA + arb_mat([[arb(0, 1)] * na] * na) * ((nL * h).exp() - 1)
        Rem = transition_series(L, Vb)[-1]
        Ust = horner(transition_series(J, IDA) + [Rem], h)
        newc = end.mid()
        dx = Ust * dx + (end - newc)
        center = newc
        SA = Ust * A
        An = SA.mid()
        Rres = SA - An
        Qn = qr_orth((Ust.mid() * Qb).mid(), na)
        Qi = Qn.inv()
        Em = (Qi * (Ust * Qb)) * Em + Qi * Rres
        A, Qb = An, Qn
    return center + dx, A + Qb * Em


EZC = EZW.mid()
EZR = arb(abs(EZW - EZC).upper())          # E_z box = EZC + [-EZR, EZR]


def _ezbox(ezbox):
    if ezbox is None:
        return EZC, EZR
    c = ezbox.mid()
    return c, arb(abs(ezbox - c).upper())


def jet_box(dc, cc, Tc, ec, rd, rc, rT, re, dvc, dvT, dve, steps=800, order=10, sigma=None, dvd=1, nj=3,
            dvz=0, ezbox=None):
    """Box enclosures, for all (delta, c, T, e) in the box and every direction
    dv = (1, dvc, dvT, dve) with dvc, dvT, dve arb balls, of
      R0  : residual at the centre,
      D1  : 3 x 4 first derivatives of R over the box (columns delta, c, T, e),
      Q2  : (1/2) D^2 R [dv, dv] (3-vector) over the box,
    uniformly for E_z in ezbox (default: the global width box; a tracked state
    with radius column).  dvz is the E_z component of the direction (default 0);
    D1 has a fifth column d R/d E_z.
    The jet is transported along sigma * dv (sigma a small dyadic scale, which
    keeps the norm of the Toeplitz Jacobian moderate) and rescaled exactly."""
    sg = arb(sigma) if sigma is not None else arb(1) / 64
    W1, W2 = wbounds(dc, rd)
    cm = [dc.mid(), cc.mid(), Tc.mid(), ec.mid()]
    off = [abs(x - y) for x, y in zip([dc, cc, Tc, ec], cm)]
    rad = [rd + off[0], rc + off[1], rT + off[2], re + off[3]]
    wv = w0_value(arb(cm[0]))
    wm = wv.mid()
    dirc = [dvc.mid(), dvT.mid(), dve.mid()]
    dirr = [dvc.rad(), dvT.rad(), dve.rad()]
    na = nj * NB
    c0 = [arb(0)] * na
    zc, zr = _ezbox(ezbox)
    c0[IB], c0[IC], c0[IW], c0[IE], c0[IT], c0[ID], c0[IZ] = arb(-1), cm[1], wm, cm[3], cm[2], cm[0], zc
    c0[NB + IC], c0[NB + IT], c0[NB + IE], c0[NB + ID] = sg * dirc[0], sg * dirc[1], sg * dirc[2], sg * dvd
    c0[NB + IZ] = sg * dvz
    cols = []

    def column(entries_):
        v = [arb(0)] * na
        for i, x in entries_:
            v[i] = x
        cols.append(v)
    column([(ID, rad[0]), (IW, arb((W1 * rad[0]).upper()))])
    column([(IC, rad[1])])
    column([(IT, rad[2])])
    column([(IE, rad[3])])
    column([(IZ, zr)])
    column([(IW, arb(abs(wv - wm).upper()))])
    column([(NB + IC, arb((sg * dirr[0]).upper()))])
    column([(NB + IT, arb((sg * dirr[1]).upper()))])
    column([(NB + IE, arb((sg * dirr[2]).upper()))])
    column([(NB + IW, arb((sg * W1 * abs(arb(dvd))).upper()))])
    if nj == 3:
        column([(2 * NB + IW, arb((sg * sg * W2 * abs(arb(dvd)) ** 2 / 2).upper()))])
    M0 = arb_mat([[cols[j][i] for j in range(len(cols))] for i in range(na)])
    Zc, Va = run(c0, M0, steps, order)
    U0 = col([arb(0, 1)] * len(cols))
    Wbox = Zc + (Va * M0) * U0
    E0 = arb_mat(na, 5)
    E0[ID, 0] = 1
    E0[IW, 0] = W1
    E0[IC, 1] = 1
    E0[IT, 2] = 1
    E0[IE, 3] = 1
    E0[IZ, 4] = 1
    G = Va * E0
    sel = [[0, 0, 0, 0, 0], [0, 0, 0, 0, 0], [0, 1, 0, 0, 0]]
    R0 = col([Zc[IA, 0], Zc[IB, 0] + 1, Zc[IC, 0] - cm[1]])
    D1 = arb_mat(3, 5)
    for i in range(3):
        for j in range(5):
            D1[i, j] = G[i, j] - sel[i][j]
    Q2 = col([Wbox[2 * NB + i, 0] / (sg * sg) for i in range(3)]) if nj == 3 else None
    # first-order directional derivative DR[dv] as values (selection: c row minus dv_c)
    Q1 = col([Wbox[NB + IA, 0] / sg, Wbox[NB + IB, 0] / sg, Wbox[NB + IC, 0] / sg - (dirc[0] + arb(0, dirr[0].upper()))])
    return dict(R0=R0, D1=D1, Q1=Q1, Q2=Q2, centre=cm, Wbox=Wbox)


def branch_jets(res):
    """u' = -B^{-1} R_delta and u'' = -B^{-1} (2 Q2) over the box (u = (c, T, e))."""
    D1 = res['D1']
    B = arb_mat([[D1[i, j] for j in (1, 2, 3)] for i in range(3)])
    Rd = col([D1[i, 0] for i in range(3)])
    up = -B.solve(Rd)
    upp = -B.solve(res['Q2'] * 2)
    return dict(dc=up[0, 0], dT=up[1, 0], de=up[2, 0], d2c=upp[0, 0], d2T=upp[1, 0],
                d2e=upp[2, 0], detB=B.det())


def first_order_box(dc, cc, Tc, ec, rd, rc, rT, re, steps=800, order=10, ezbox=None):
    """First-order enclosures with the 8-dimensional flow alone:
    R0 at the centre and D1 (3 x 5, columns delta, c, T, e, E_z) over the box,
    uniformly for E_z in ezbox (default: the global width box)."""
    W1, W2 = wbounds(dc, rd)
    cm = [dc.mid(), cc.mid(), Tc.mid(), ec.mid()]
    off = [abs(x - y) for x, y in zip([dc, cc, Tc, ec], cm)]
    rad = [rd + off[0], rc + off[1], rT + off[2], re + off[3]]
    wv = w0_value(arb(cm[0]))
    wm = wv.mid()
    zc, zr = _ezbox(ezbox)
    c0 = [arb(0), arb(-1), cm[1], wm, cm[3], cm[2], cm[0], zc]
    M0 = arb_mat(NB, 6)
    M0[ID, 0] = rad[0]
    M0[IW, 0] = arb((W1 * rad[0]).upper())
    M0[IC, 1] = rad[1]
    M0[IT, 2] = rad[2]
    M0[IE, 3] = rad[3]
    M0[IW, 4] = arb(abs(wv - wm).upper())
    M0[IZ, 5] = zr
    Zc, Va = run(c0, M0, steps, order)
    E0 = arb_mat(NB, 5)
    E0[ID, 0] = 1
    E0[IW, 0] = W1
    E0[IC, 1] = 1
    E0[IT, 2] = 1
    E0[IE, 3] = 1
    E0[IZ, 4] = 1
    G = Va * E0
    sel = [[0, 0, 0, 0, 0], [0, 0, 0, 0, 0], [0, 1, 0, 0, 0]]
    R0 = col([Zc[IA, 0], Zc[IB, 0] + 1, Zc[IC, 0] - cm[1]])
    D1 = arb_mat(3, 5)
    for i in range(3):
        for j in range(5):
            D1[i, j] = G[i, j] - sel[i][j]
    return dict(R0=R0, D1=D1, centre=cm)


def value_jacobian(dc, cc, Tc, ec, rd, rc, rT, re, steps=800, order=10, ezbox=None, with_ez=False):
    """B = R_(c,T,e) and R_delta over the box (and every E_z in ezbox), each
    column enclosed as the VALUES of a first-order directional jet (mean-value
    form, no derivative output).  Returns (B 3x3, Rd 3x1), and R_Ez 3x1 as a
    third entry if with_ez."""
    Z = arb(0)
    cols = []
    dirs = [(Z, Z, Z, 1, 0), (arb(1), Z, Z, 0, 0), (Z, arb(1), Z, 0, 0), (Z, Z, arb(1), 0, 0)]
    if with_ez:
        dirs.append((Z, Z, Z, 0, 1))
    for k, d in enumerate(dirs):
        r = jet_box(dc, cc, Tc, ec, rd, rc, rT, re, d[0], d[1], d[2], steps, order, dvd=d[3], nj=2,
                    dvz=d[4], ezbox=ezbox)
        cols.append(r['Q1'])
    B = arb_mat([[cols[j + 1][i, 0] for j in range(3)] for i in range(3)])
    Rd = cols[0]
    if with_ez:
        return B, Rd, cols[4]
    return B, Rd
