"""Second-order validated flow (C^2 Lohner transport) for the shooting map.

Width-parameterised version of slab/c2flow.py (widths.py): E_y in the y-gate,
rho(z) = tanh(z/E_z)/tanh(1/E_z) in the z-gate, gain coordinate kappa (the
state named e).  rho' = OR/E_z and rho'' = -2 t rho OR/E_z^2 (t = tanh(1/E_z)),
since sech^2(z/E_z) = t OR and tanh(z/E_z) = t rho.

State xi = (a, b, c, e, T) with physical point (1/2 + a, p_y + b, 1 + c),
gain e and period T adjoined as constants; s in [0, 1] is rescaled time:

    d xi/ds = F(xi) = (T f(a, b, c; e), 0, 0).

The first variational matrix V = d xi(1)/d(y, z, T, e) (5 x 4) is adjoined, and
the augmented system (xi, V) of dimension 25 is transported by the first-order
QR-Lohner method of rr4.py. Its mean-value derivative encloses, over the
whole initial box, the second derivatives of the flow with respect to
(y, z, T, e). Taylor coefficients of f, of its Jacobian and of its Hessian
are produced by the same recursions as global-closure/rigorous_return.py,
including the Lagrange-form remainder on the a-priori tube.

Shooting residual R(y, z, T, e) = Phi^T(1/2, y, z; e) - (1/2, y, z).
"""
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
if _HERE not in _sys.path:
    _sys.path.insert(0, _HERE)
import wpath  # noqa: F401
import os, sys
import numpy as np
from flint import arb, arb_mat
from rigorous_return import (ONE, HALF, PY, TP, CP, need, col, dot, entries,
                             horner, rownorm, transition_series, Chart)
from widths import EY, EZ, TZ, rho0, orho

NB, NP = 5, 4                    # base dimension, number of parameters (y, z, T, e)
NA = NB + NB * NP                # augmented dimension
IDA = arb_mat([[1 if i == j else 0 for j in range(NA)] for i in range(NA)])
_ch = Chart(arb(0))


def zero_mat(r, c):
    return arb_mat(r, c)


def base_series(xi, n, hess=True):
    """Taylor data of the unscaled field f along the solution of xi' = F(xi).

    Returns (Xs, Fs, J, H):
      Xs[k] : coefficient k of xi (5 entries), k = 0..n
      J[k]  : coefficient k of DF (5 x 5), k = 0..n-1
      H[k]  : list over l of 5 x 5 matrices, H[k][l][m, p] = d^2 F_m / d xi_p d xi_l
    """
    a0, b0, c0, e, T = xi
    X, Y, Z = [a0], [b0], [c0]
    Al = [_ch.alpha0(b0)]
    Bz = [rho0(c0)]
    S, Gs, Hs, OB, F1 = [], [], [], [], []
    Js, Hss = [], []
    for k in range(n):
        S.append((CP if k == 0 else 0) - (2 * TP * Al[k] + dot(Al, Al, k)))
        Gs.append((X[k] * (10 - PY) - Y[k] / 2 - Al[k] - dot(X, Y, k)) / 2)
        BG = dot(Bz, Gs, k)
        Hs.append(e * BG - Z[k])
        OB.append(orho(Bz, k))
        F1.append(-2 * X[k] + Z[k] / 2 - dot(X, Z, k))
        t = 1 if k == 0 else 0
        # Jacobian of the unscaled f (3 x 4 in a, b, c, e)
        Ga = ((10 - PY) * t - Y[k]) / 2              # series of G_a
        Gb = -(HALF * t + X[k] + S[k] / EY) / 2      # series of G_b
        Gas = [((10 - PY) * (1 if i == 0 else 0) - Y[i]) / 2 for i in range(k + 1)]
        Gbs = [-(HALF * (1 if i == 0 else 0) + X[i] + S[i] / EY) / 2 for i in range(k + 1)]
        f00, f02 = -2 * t - Z[k], HALF * t - X[k]
        f20 = e * dot(Bz, Gas, k)
        f21 = e * dot(Bz, Gbs, k)
        f22 = e * dot(OB, Gs, k) / EZ - t
        f23 = BG
        Jf = [[f00, 0, f02, 0], [Ga, Gb, 0, 0], [f20, f21, f22, f23]]
        Fk = [F1[k], Gs[k], Hs[k]]
        J = zero_mat(NB, NB)
        for m in range(3):
            for p in range(4):
                if not (isinstance(Jf[m][p], int) and Jf[m][p] == 0):
                    J[m, p] = T * Jf[m][p]
            J[m, 4] = Fk[m]
        Js.append(J)
        if hess:
            # second derivatives of f (series coefficient k)
            # alpha0'' = -2 tanh(y/E_y) sech^2(y/E_y)/E_y^2 = -2 (TP + Al) S / E_y^2
            TA = [(TP if i == 0 else 0) + Al[i] for i in range(k + 1)]
            a2 = -2 * dot(TA, S, k) / (EY * EY)
            Gbb = -a2 / 2
            Gab = -HALF * t
            bz1 = [OB[i] / EZ for i in range(k + 1)]                   # rho'
            BO = [dot(Bz, OB, i) for i in range(k + 1)]
            bz2 = [-2 * TZ * BO[i] / (EZ * EZ) for i in range(k + 1)]   # rho''
            Gbbs = [-(-2 * dot(TA, S, i) / (EY * EY)) / 2 for i in range(k + 1)]
            Gabs = [-HALF * (1 if i == 0 else 0) for i in range(k + 1)]
            h = [[[0] * 4 for _ in range(4)] for _ in range(3)]
            h[0][0][2] = h[0][2][0] = -t
            h[1][0][1] = h[1][1][0] = Gab
            h[1][1][1] = Gbb
            # f3 = e bz(c) G(a, b) - c
            h[2][2][2] = e * dot(bz2, Gs, k)
            h[2][0][2] = h[2][2][0] = e * dot(bz1, Gas, k)
            h[2][1][2] = h[2][2][1] = e * dot(bz1, Gbs, k)
            h[2][0][1] = h[2][1][0] = e * dot(Bz, Gabs, k)
            h[2][1][1] = e * dot(Bz, Gbbs, k)
            h[2][3][0] = h[2][0][3] = dot(Bz, Gas, k)
            h[2][3][1] = h[2][1][3] = dot(Bz, Gbs, k)
            h[2][3][2] = h[2][2][3] = dot(bz1, Gs, k)
            Hk = []
            for l in range(NB):
                M = zero_mat(NB, NB)
                for m in range(3):
                    for p in range(NB):
                        if l < 4 and p < 4:
                            v = h[m][p][l]
                            if not (isinstance(v, int) and v == 0):
                                M[m, p] = T * v
                        elif l == 4 and p < 4:
                            v = Jf[m][p]
                            if not (isinstance(v, int) and v == 0):
                                M[m, p] = v
                        elif p == 4 and l < 4:
                            v = Jf[m][l]
                            if not (isinstance(v, int) and v == 0):
                                M[m, p] = v
                Hk.append(M)
            Hss.append(Hk)
        X.append(T * F1[k] / (k + 1))
        Y.append(T * Gs[k] / (k + 1))
        Z.append(T * Hs[k] / (k + 1))
        Al.append(dot(S, Gs, k) * T / (EY * (k + 1)))
        Bz.append(dot(OB, Hs, k) * T / (EZ * (k + 1)))
    Xs = [[X[k], Y[k], Z[k], e if k == 0 else arb(0), T if k == 0 else arb(0)] for k in range(n + 1)]
    return Xs, Js, Hss


def split(w):
    xi = list(w[:NB])
    V = arb_mat(NB, NP)
    for j in range(NP):
        for m in range(NB):
            V[m, j] = w[NB + j * NB + m]
    return xi, V


def aug_field(w):
    xi, V = split(w)
    Xs, J, _ = base_series(xi, 1, hess=False)
    F = [Xs[1][m] for m in range(NB)]          # coefficient 1 = F(xi)
    JV = J[0] * V
    return F + [JV[m, j] for j in range(NP) for m in range(NB)]


def aug_series(w, n, jac=True):
    """Taylor coefficients 0..n of (xi, V) and coefficients 0..n-1 of the
    augmented Jacobian."""
    xi, V0 = split(w)
    Xs, J, H = base_series(xi, n, hess=jac)
    Vs = [V0]
    for k in range(n):
        acc = J[0] * Vs[k]
        for i in range(1, k + 1):
            acc = acc + J[i] * Vs[k - i]
        Vs.append(acc * (ONE / (k + 1)))
    ser = [col(Xs[k] + [Vs[k][m, j] for j in range(NP) for m in range(NB)]) for k in range(n + 1)]
    if not jac:
        return ser, None
    Ls = []
    for k in range(n):
        L = zero_mat(NA, NA)
        for m in range(NB):
            for p in range(NB):
                v = J[k][m, p]
                L[m, p] = v
                for j in range(NP):
                    L[NB + j * NB + m, NB + j * NB + p] = v
        for l in range(NB):
            acc = None
            for i in range(k + 1):
                t = H[i][l] * Vs[k - i]
                acc = t if acc is None else acc + t
            for j in range(NP):
                for m in range(NB):
                    L[NB + j * NB + m, l] = acc[m, j]
        Ls.append(L)
    return ser, Ls


def qr_orth(Mp, n):
    a = np.array([[float(Mp[i, j].mid()) for j in range(n)] for i in range(n)])
    q, _ = np.linalg.qr(a)
    return arb_mat([[arb(float(q[i, j])) for j in range(n)] for i in range(n)])


def tube(w, h):
    F = aug_field(w)
    rad = [arb(3 * abs(h * v).upper() + 1e-16) for v in F]
    for _ in range(80):
        Tb = [x + arb(0, r) for x, r in zip(w, rad)]
        G = aug_field(Tb)
        ok = [abs(h * g) < r for g, r in zip(G, rad)]
        if all(ok):
            return Tb
        rad = [r * 2 if not o else r for r, o in zip(rad, ok)]
    raise ArithmeticError('tube')


def run(c0, M0, steps, order=10):
    """Transport c0 + M0 u (u in [-1,1]^m) in the augmented space over s in [0,1].

    c0: list of NA exact numbers (centre), M0: NA x m ball matrix.
    Returns (Zc, Vaug): Zc encloses the image of c0, Vaug encloses the
    derivative of the augmented time-1 map over the whole set.
    """
    N = order
    h = ONE / steps
    m = M0.ncols()
    U0 = col([arb(0, 1)] * m)
    center = col(c0)
    A, Qb, Em = IDA, IDA, arb_mat(NA, NA)
    dx = col([0] * NA)
    for k in range(steps):
        dxh = col([v.union(0) for v in entries(dx)])
        X = center + (A * M0) * U0 + Qb * ((Em * M0) * U0) + dxh
        T_ = tube(entries(X), h)
        x, y, z = HALF + T_[0], PY + T_[1], ONE + T_[2]
        need(0 < x < 1 and 0 < y < 10 and z > 0, 'domain', k)
        Dser, L = aug_series(T_, N)
        nL = rownorm(L[0])
        need(nL * h < arb('0.5'), 'step too large', k)
        Aser, _ = aug_series(entries(center), N, jac=False)
        Aser[-1] = Dser[-1]
        end = horner(Aser, h)
        _, J = aug_series(entries(X), N - 1)
        Vb = IDA + arb_mat([[arb(0, 1)] * NA] * NA) * ((nL * h).exp() - 1)
        Rem = transition_series(L, Vb)[-1]
        Ust = horner(transition_series(J, IDA) + [Rem], h)
        newc = end.mid()
        dx = Ust * dx + (end - newc)
        center = newc
        SA = Ust * A
        An = SA.mid()
        Rres = SA - An
        Qn = qr_orth((Ust.mid() * Qb).mid(), NA)
        Qi = Qn.inv()
        Em = (Qi * (Ust * Qb)) * Em + Qi * Rres
        A, Qb = An, Qn
    return center + dx, A + Qb * Em


def shooting_box(y, z, T, e, ry, rz, rT, re, steps=400, order=10):
    """Enclosures for the shooting residual on the box
    (y, z, T, e) + [-ry, ry] x [-rz, rz] x [-rT, rT] x [-re, re] (centre exact).

    Returns dict with
      R0  : R at the centre (3-vector)
      D1  : DR over the box (3 x 4, columns y, z, T, e)
      D2  : list over (j, q) of 3-vectors, D2[j][q] = d^2 R / dp_j dp_q over the box
    """
    a0 = arb(0)
    c = [a0, arb(y) - PY, arb(z) - 1, arb(e), arb(T)]
    cm = [v.mid() for v in c]
    off = [c[i] - cm[i] for i in range(NB)]           # centre rounding, into M0
    V0 = [[0, 0, 0, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]]
    c0 = cm + [arb(V0[mm][j]) for j in range(NP) for mm in range(NB)]
    rad = [arb(0), arb(ry), arb(rz), arb(re), arb(rT)]
    M0 = arb_mat(NA, NB)
    for i in range(1, NB):
        M0[i, i] = rad[i] + abs(off[i])
    Zc, Va = run(c0, M0, steps, order)
    # derivative of the initial augmented point w.r.t. (y, z, T, e)
    E0 = arb_mat(NA, NP)
    E0[1, 0] = 1
    E0[2, 1] = 1
    E0[4, 2] = 1
    E0[3, 3] = 1
    U0 = col([arb(0, 1)] * NB)
    Wbox = Zc + (Va * M0) * U0                       # augmented state over the box
    G = Va * E0                                       # d(aug state)/d params over box
    # R = Phi(a, b, c) - (0, b0, c0)
    sel = [[0, 0, 0, 0], [1, 0, 0, 0], [0, 1, 0, 0]]
    R0 = col([Zc[0, 0], Zc[1, 0] - cm[1], Zc[2, 0] - cm[2]])
    D1 = arb_mat(3, NP)
    for mm in range(3):
        for j in range(NP):
            D1[mm, j] = Wbox[NB + j * NB + mm, 0] - sel[mm][j]
    D2 = [[None] * NP for _ in range(NP)]
    for j in range(NP):
        for q in range(NP):
            D2[j][q] = col([G[NB + j * NB + mm, q] for mm in range(3)])
    return dict(R0=R0, D1=D1, D2=D2, Wbox=Wbox, centre=cm)


def curvature(res):
    """Enclosures of e'(y) and e''(y) along the zero set of R inside the box
    (unknowns z, T, e as functions of y)."""
    D1, D2 = res['D1'], res['D2']
    B = arb_mat([[D1[i, j] for j in (1, 2, 3)] for i in range(3)])
    Ry = col([D1[i, 0] for i in range(3)])
    v = -B.solve(Ry)
    d = [arb(1), v[0, 0], v[1, 0], v[2, 0]]
    w = col([0, 0, 0])
    for j in range(NP):
        for q in range(NP):
            w = w + D2[j][q] * (d[j] * d[q])
    u2 = -B.solve(w)
    return dict(de=v[2, 0], d2e=u2[2, 0], v=v, detB=B.det())
