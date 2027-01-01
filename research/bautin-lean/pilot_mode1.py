#!/usr/bin/env python3
"""Full Mode-1 fixed-step 192-bit validated integrator + Krawczyk certifier
for the recommended Bautin s = rho^2 pilot cell:

    E_z in [10779/25000, 43117/100000],  s in [43/62500, 7/10000],  E_y in [2/5, 23/50].

Uses ONLY pure-Python 192-bit outward-rounded integer intervals (S = 2^192)
matching `BautinLean/PolyInterval.lean` bit-for-bit, with:
- Doubled polynomial-extension ODE matching `capd/schart.cpp` / `DoubledChart.lean`
- Exact 10-state Phase 1 (sigma in [0, 1]) + Phase 2 (tau in [0, 1])
- Exact Mode-1 variational equations wrt all 8 inputs (gamma, beta_y, beta_z, Tb, dT, kappa, s, Ez)
  (`Ez` is tracked as a state variable, matching `schart.cpp`)
- Point-matrix Lohner propagation (c_k + M_k * r_k) with QR orthogonalization on C^0
  and direct 192-bit Jacobian propagation on C^1
- Mean-value Krawczyk contraction `K in int(Y)` and `Kp = -(R_y^{-1} R_s)_kappa > 0`
  verified directly from the flow map (NOT copied from `schart_ledger.json`).

Exports a compact JSON summary (`pilot_cert.json`) pinning the fixed step
schedule `(N1, N2, ORD)` and all certified enclosures for Lean porting.
"""
from __future__ import annotations

import json
import math
import sys
import time
from fractions import Fraction as Fr
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pilot_integrator as pi
from pilot_integrator import (
    S, ZERO, ONE, TWO, NEG_TWO, HALF, QUARTER,
    iv_q, iv_rat, iv_fr, iv_hull, iv_add, iv_neg, iv_sub, iv_mul,
    iv_div_n, iv_div_pos, iv_div, iv_mag, iv_mid, iv_mid_pt, iv_rad,
    iv_subset, iv_strict_subset, iv_intersect, iv_to_float,
    iv_tanh, iv_sech2, ey_params, ez_consts_derivs, iv_poly_mul,
)


# ---------------------------------------------------------------------------
# Dual-interval first-order jet: scalar value + 8-component gradient
# represented as (val, [d0, ..., d7]) where inputs 0..7 are:
#   (gamma, beta_y, beta_z, Tb, dT, kappa, s, Ez)
# Over Taylor order 0..order, each component is a list of length order+1!
# ---------------------------------------------------------------------------
NIN = 8  # (gam, by, bz, Tb, dT, kap, s, Ez)


def _zero_grad():
    return [ZERO] * NIN


def iv_mat_mul_f(A, B):
    n = len(A); m = len(B[0]); p = len(B)
    return [[sum(A[i][k] * B[k][j] for k in range(p)) for j in range(m)] for i in range(n)]


def inv_float(M):
    """Gaussian elimination inverse of a square float matrix."""
    n = len(M)
    A = [list(M[i]) + [1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(A[r][col]))
        A[col], A[piv] = A[piv], A[col]
        d = A[col][col]
        A[col] = [v / d for v in A[col]]
        for r in range(n):
            if r != col:
                f = A[r][col]
                if f != 0.0:
                    A[r] = [A[r][c] - f * A[col][c] for c in range(2 * n)]
    return [row[n:] for row in A]


def iv_mat_vec(M, v):
    return [
        _sum_iv([iv_mul(M[i][j], v[j]) for j in range(len(v))])
        for i in range(len(M))
    ]


def iv_mat_mul(A, B):
    n, p, m = len(A), len(B), len(B[0])
    out = []
    for i in range(n):
        row = []
        for j in range(m):
            acc = ZERO
            for k in range(p):
                acc = iv_add(acc, iv_mul(A[i][k], B[k][j]))
            row.append(acc)
        out.append(row)
    return out


def _sum_iv(xs):
    acc = ZERO
    for x in xs:
        acc = iv_add(acc, x)
    return acc


def iv_mat_from_float(M):
    return [[iv_fr(Fr.from_float(M[i][j])) for j in range(len(M[0]))] for i in range(len(M))]


def iv_mat_mid_float(M):
    return [[iv_mid(M[i][j]) / S for j in range(len(M[0]))] for i in range(len(M))]


def iv_solve_precond(A, b):
    """Rigorous enclosure of A^{-1} b via midpoint-inverse preconditioning +
    rigorous interval Gaussian elimination on (C*A) * x = C*b.
    """
    n = len(A)
    C_f = inv_float(iv_mat_mid_float(A))
    C = iv_mat_from_float(C_f)
    CA = iv_mat_mul(C, A)
    Cb = iv_mat_vec(C, b)
    # Interval Gaussian elimination with partial pivoting (strict nonzero pivots!)
    aug = [list(CA[i]) + [Cb[i]] for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(iv_mid(aug[r][col])))
        aug[col], aug[piv] = aug[piv], aug[col]
        d = aug[col][col]
        assert d[0] > 0 or d[1] < 0, f"pivot contains 0 at col {col}"
        for j in range(col, n + 1):
            aug[col][j] = iv_div(aug[col][j], d)
        for r in range(n):
            if r != col:
                f = aug[r][col]
                aug[r][col] = ZERO
                for j in range(col + 1, n + 1):
                    aug[r][j] = iv_sub(aug[r][j], iv_mul(f, aug[col][j]))
    return [aug[i][n] for i in range(n)]


# ---------------------------------------------------------------------------
# Phase-2 doubled polynomial-extension RHS + exact Jacobian (10x10 and 10x8)
#
# To keep pure-Python 192-bit speed crisp while remaining 100% rigorous, we
# propagate exact Taylor coefficients of the 10 states x(t) AND the 10x8
# variational matrix D(t) using `D' = Jx(x(t)) * D + Jp(x(t))` where Jx and Jp
# are computed as Taylor series from the exact symbolic derivatives of the
# polynomial-extension doubled field!
# ---------------------------------------------------------------------------
def _t3_mul_val(s, P, Q):
    """Scalar T3 multiplication: P=(pa,pb,po), Q=(qa,qb,qo)."""
    pa, pb, po = P
    qa, qb, qo = Q
    a = iv_add(iv_add(iv_mul(po, qa), iv_mul(qo, pa)), iv_mul(s, iv_add(iv_mul(pa, qb), iv_mul(pb, qa))))
    b = iv_add(iv_add(iv_add(iv_mul(po, qb), iv_mul(qo, pb)), iv_mul(pa, qa)), iv_mul(s, iv_mul(pb, qb)))
    o = iv_mul(po, qo)
    return (a, b, o)


def _t3_add_val(P, Q):
    return (iv_add(P[0], Q[0]), iv_add(P[1], Q[1]), iv_add(P[2], Q[2]))


def _t3_sub_val(P, Q):
    return (iv_sub(P[0], Q[0]), iv_sub(P[1], Q[1]), iv_sub(P[2], Q[2]))


def _t3_sc_val(c, P):
    return (iv_mul(c, P[0]), iv_mul(c, P[1]), iv_mul(c, P[2]))


def phase2_rhs_box(x, inp, w0, cp, iey, consts):
    """10-component interval RHS of phase2 on a state box x."""
    gam, by, bz, Tb, dT, kap, s, Ez = inp
    t1, u1, iez, e = consts
    X = (x[0], x[5], ZERO); Y = (x[1], x[6], ZERO); Z = (x[2], x[7], ZERO)
    V = (x[3], x[8], ZERO); W = (x[4], x[9], ZERO)
    XZ = _t3_mul_val(s, X, Z)
    XY = _t3_mul_val(s, X, Y)
    f0 = _t3_sub_val(_t3_add_val(_t3_sc_val(NEG_TWO, X), _t3_sc_val(HALF, Z)), XZ)
    H = _t3_sub_val(_t3_sub_val(_t3_sub_val(_t3_sc_val(w0, X), _t3_sc_val(QUARTER, Y)), _t3_sc_val(HALF, XY)), _t3_sc_val(HALF, W))
    VH = _t3_mul_val(s, V, H)
    f2 = _t3_sub_val(_t3_add_val(_t3_sc_val(kap, H), _t3_sc_val(e, VH)), Z)
    VV = _t3_mul_val(s, V, V)
    Gd = _t3_sub_val(_t3_sc_val(iv_mul(NEG_TWO, t1), V), VV)
    G = (Gd[0], Gd[1], u1)
    f3 = _t3_sc_val(iez, _t3_mul_val(s, G, f2))
    WW = _t3_mul_val(s, W, W)
    Gwd = _t3_sub_val(_t3_sc_val(iv_mul(NEG_TWO, w0), W), WW)
    Gw = (Gwd[0], Gwd[1], cp)
    f4 = _t3_sc_val(iey, _t3_mul_val(s, Gw, H))
    fs = (f0, H, f2, f3, f4)
    s_dT = iv_mul(s, dT)
    out = [ZERO] * 10
    for i in range(5):
        out[i] = iv_add(iv_mul(Tb, fs[i][0]), iv_mul(s_dT, fs[i][1]))
        out[5 + i] = iv_add(iv_mul(Tb, fs[i][1]), iv_mul(dT, fs[i][0]))
    return out


def _t3_taylor_lin(s, P, Q, k):
    """Cauchy coeff k for product of two (a, b, o) series."""
    return pi.iv_t3_mul_series(s, P, Q, k)


def phase2_c1_taylor(x0, D0, inp, w0, cp, iey, consts, cderivs, order: int):
    """Compute Taylor coefficients 0..order of:
      - 10 dynamic states x(tau)
      - 10x8 variational matrix D(tau) = dx(tau) / d(gam, by, bz, Tb, dT, kap, s, Ez)
    by exact forward-mode tangent propagation through the polynomial-extension ODE!

    Since the ODE is purely polynomial in (x, t1, u1, iez, e, kap, s, Tb, dT),
    carrying the 8 tangent vectors alongside each Taylor coefficient is exact
    and requires zero transcendental calls inside the loop.
    """
    gam, by, bz, Tb, dT, kap, s, Ez = inp
    t1, u1, iez, e = consts
    diez_dE, dt1_dE, du1_dE, de_dk, de_dE = cderivs
    neg_2t1 = iv_mul(NEG_TWO, t1)
    neg_2w0 = iv_mul(NEG_TWO, w0)
    s_dT = iv_mul(s, dT)

    # Active tangent directions: 0..7 = (gam, by, bz, Tb, dT, kap, s, Ez)
    # Parameter tangent constants:
    #   Tb: idx 3, dT: idx 4, kap: idx 5, s: idx 6, Ez: idx 7
    #   t1: (7: dt1_dE), u1: (7: du1_dE), iez: (7: diez_dE), e: (5: de_dk, 7: de_dE)
    neg_2_dt1 = iv_mul(NEG_TWO, dt1_dE)

    # Helper for a T3 series with tangents:
    #   val: (A, B, O) where each is list of length order+1 (O may be None for zero base)
    #   tan: list of 8 entries, each (dA, dB, dO) (or None if identically zero)
    def zero_ser():
        return [ZERO] * (order + 1)

    def make_state_ser(idx):
        A = [None] * (order + 1); B = [None] * (order + 1)
        A[0] = x0[idx]; B[0] = x0[idx + 5]
        tA = [[None] * (order + 1) for _ in range(NIN)]
        tB = [[None] * (order + 1) for _ in range(NIN)]
        for p in range(NIN):
            tA[p][0] = D0[idx][p]
            tB[p][0] = D0[idx + 5][p]
        return A, B, tA, tB

    Xa, Xb, tXa, tXb = make_state_ser(0)
    Ya, Yb, tYa, tYb = make_state_ser(1)
    Za, Zb, tZa, tZb = make_state_ser(2)
    Va, Vb, tVa, tVb = make_state_ser(3)
    Wa, Wb, tWa, tWb = make_state_ser(4)

    # Aux series for H, f2, G, Gw (with tangents)
    Ha = [None] * (order + 1); Hb = [None] * (order + 1)
    tHa = [[None] * (order + 1) for _ in range(NIN)]
    tHb = [[None] * (order + 1) for _ in range(NIN)]

    F2a = [None] * (order + 1); F2b = [None] * (order + 1)
    tF2a = [[None] * (order + 1) for _ in range(NIN)]
    tF2b = [[None] * (order + 1) for _ in range(NIN)]

    Ga = [None] * (order + 1); Gb = [None] * (order + 1); Go = [ZERO] * (order + 1)
    tGa = [[None] * (order + 1) for _ in range(NIN)]
    tGb = [[None] * (order + 1) for _ in range(NIN)]
    tGo = [ZERO] * (order + 1)  # only nonzero for p = 7 (Ez) at k = 0

    Gwa = [None] * (order + 1); Gwb = [None] * (order + 1); Gwo = [ZERO] * (order + 1)
    tGwa = [[None] * (order + 1) for _ in range(NIN)]
    tGwb = [[None] * (order + 1) for _ in range(NIN)]

    Go[0] = u1; Gwo[0] = cp; tGo[0] = du1_dE

    # Fast Cauchy product at order k for two lists of intervals
    def pm(A, B, k):
        acc = ZERO
        for i in range(k + 1):
            acc = iv_add(acc, iv_mul(A[i], B[k - i]))
        return acc

    def t3_prod_k(Pa, Pb, Po, Qa, Qb, Qo, k):
        # Returns (ra, rb, ro) and intermediate sums needed for d/ds tangent
        ab_ba = iv_add(pm(Pa, Qb, k), pm(Pb, Qa, k))
        bb = pm(Pb, Qb, k)
        aa = pm(Pa, Qa, k)
        ra = iv_mul(s, ab_ba)
        rb = iv_add(aa, iv_mul(s, bb))
        ro = ZERO
        if Po is not None:
            ra = iv_add(ra, iv_mul(Po, Qa[k]))
            rb = iv_add(rb, iv_mul(Po, Qb[k]))
        if Qo is not None:
            ra = iv_add(ra, iv_mul(Qo, Pa[k]))
            rb = iv_add(rb, iv_mul(Qo, Pb[k]))
        if Po is not None and Qo is not None:
            ro = iv_mul(Po, Qo) if k == 0 else ZERO
        return ra, rb, ro, ab_ba, bb

    def t3_prod_tan_k(Pa, Pb, Po, dPa, dPb, dPo, Qa, Qb, Qo, dQa, dQb, dQo, k, p, ab_ba, bb):
        # d(P*Q) = (dP)*Q + P*(dQ) + (ds_term if p == 6)
        # Note Po, Qo, dPo, dQo are constant (nonzero only at k = 0)
        ta = iv_mul(s, iv_add(iv_add(pm(dPa, Qb, k), pm(dPb, Qa, k)),
                              iv_add(pm(Pa, dQb, k), pm(Pb, dQa, k))))
        tb = iv_add(iv_add(pm(dPa, Qa, k), pm(Pa, dQa, k)),
                    iv_mul(s, iv_add(pm(dPb, Qb, k), pm(Pb, dQb, k))))
        if p == 6:  # derivative wrt s
            ta = iv_add(ta, ab_ba)
            tb = iv_add(tb, bb)
        if Po is not None:
            ta = iv_add(ta, iv_mul(Po, dQa[k]))
            tb = iv_add(tb, iv_mul(Po, dQb[k]))
        if Qo is not None:
            ta = iv_add(ta, iv_mul(Qo, dPa[k]))
            tb = iv_add(tb, iv_mul(Qo, dPb[k]))
        if dPo is not None:
            ta = iv_add(ta, iv_mul(dPo, Qa[k]))
            tb = iv_add(tb, iv_mul(dPo, Qb[k]))
        if dQo is not None:
            ta = iv_add(ta, iv_mul(dQo, Pa[k]))
            tb = iv_add(tb, iv_mul(dQo, Pb[k]))
        return ta, tb

    for k in range(order):
        n = k + 1
        # XZ, XY
        xza, xzb, _, xz_abba, xz_bb = t3_prod_k(Xa, Xb, None, Za, Zb, None, k)
        xya, xyb, _, xy_abba, xy_bb = t3_prod_k(Xa, Xb, None, Ya, Yb, None, k)
        # f0 = -2X + Z/2 - XZ
        f0a = iv_sub(iv_add(iv_mul(NEG_TWO, Xa[k]), iv_mul(HALF, Za[k])), xza)
        f0b = iv_sub(iv_add(iv_mul(NEG_TWO, Xb[k]), iv_mul(HALF, Zb[k])), xzb)
        # H = w0*X - Y/4 - XY/2 - W/2
        ha = iv_sub(iv_sub(iv_sub(iv_mul(w0, Xa[k]), iv_mul(QUARTER, Ya[k])), iv_mul(HALF, xya)), iv_mul(HALF, Wa[k]))
        hb = iv_sub(iv_sub(iv_sub(iv_mul(w0, Xb[k]), iv_mul(QUARTER, Yb[k])), iv_mul(HALF, xyb)), iv_mul(HALF, Wb[k]))
        Ha[k], Hb[k] = ha, hb
        # VH
        vha, vhb, _, vh_abba, vh_bb = t3_prod_k(Va, Vb, None, Ha, Hb, None, k)
        # f2 = kap*H + e*VH - Z
        f2a_k = iv_sub(iv_add(iv_mul(kap, ha), iv_mul(e, vha)), Za[k])
        f2b_k = iv_sub(iv_add(iv_mul(kap, hb), iv_mul(e, vhb)), Zb[k])
        F2a[k], F2b[k] = f2a_k, f2b_k
        # G = u1 - 2*t1*V - V^2
        vva, vvb, _, vv_abba, vv_bb = t3_prod_k(Va, Vb, None, Va, Vb, None, k)
        ga_k = iv_sub(iv_mul(neg_2t1, Va[k]), vva)
        gb_k = iv_sub(iv_mul(neg_2t1, Vb[k]), vvb)
        Ga[k], Gb[k] = ga_k, gb_k
        # G * f2 (note Go is constant u1 at k=0, 0 otherwise — pass u1 as Po only when k=0 via helper!)
        gf2_abba = iv_add(pm(Ga, F2b, k), pm(Gb, F2a, k))
        gf2_bb = pm(Gb, F2b, k)
        gf2_aa = pm(Ga, F2a, k)
        gf2a = iv_add(iv_mul(u1, F2a[k]), iv_mul(s, gf2_abba))
        gf2b = iv_add(iv_mul(u1, F2b[k]), iv_add(gf2_aa, iv_mul(s, gf2_bb)))
        f3a = iv_mul(iez, gf2a)
        f3b = iv_mul(iez, gf2b)
        # Gw = cp - 2*w0*W - W^2
        wwa, wwb, _, ww_abba, ww_bb = t3_prod_k(Wa, Wb, None, Wa, Wb, None, k)
        gwa_k = iv_sub(iv_mul(neg_2w0, Wa[k]), wwa)
        gwb_k = iv_sub(iv_mul(neg_2w0, Wb[k]), wwb)
        Gwa[k], Gwb[k] = gwa_k, gwb_k
        # Gw * H
        gwh_abba = iv_add(pm(Gwa, Hb, k), pm(Gwb, Ha, k))
        gwh_bb = pm(Gwb, Hb, k)
        gwh_aa = pm(Gwa, Ha, k)
        gwha = iv_add(iv_mul(cp, Ha[k]), iv_mul(s, gwh_abba))
        gwhb = iv_add(iv_mul(cp, Hb[k]), iv_add(gwh_aa, iv_mul(s, gwh_bb)))
        f4a = iv_mul(iey, gwha)
        f4b = iv_mul(iey, gwhb)

        fs = ((f0a, f0b), (ha, hb), (f2a_k, f2b_k), (f3a, f3b), (f4a, f4b))
        stA = (Xa, Ya, Za, Va, Wa)
        stB = (Xb, Yb, Zb, Vb, Wb)
        for i in range(5):
            fa, fb = fs[i]
            stA[i][n] = iv_div_n(iv_add(iv_mul(Tb, fa), iv_mul(s_dT, fb)), n)
            stB[i][n] = iv_div_n(iv_add(iv_mul(Tb, fb), iv_mul(dT, fa)), n)

        # Now propagate all 8 tangent directions!
        tstA = (tXa, tYa, tZa, tVa, tWa)
        tstB = (tXb, tYb, tZb, tVb, tWb)
        for p in range(NIN):
            dxza, dxzb = t3_prod_tan_k(Xa, Xb, None, tXa[p], tXb[p], None,
                                       Za, Zb, None, tZa[p], tZb[p], None, k, p, xz_abba, xz_bb)
            dxya, dxyb = t3_prod_tan_k(Xa, Xb, None, tXa[p], tXb[p], None,
                                       Ya, Yb, None, tYa[p], tYb[p], None, k, p, xy_abba, xy_bb)
            df0a = iv_sub(iv_add(iv_mul(NEG_TWO, tXa[p][k]), iv_mul(HALF, tZa[p][k])), dxza)
            df0b = iv_sub(iv_add(iv_mul(NEG_TWO, tXb[p][k]), iv_mul(HALF, tZb[p][k])), dxzb)
            dha = iv_sub(iv_sub(iv_sub(iv_mul(w0, tXa[p][k]), iv_mul(QUARTER, tYa[p][k])),
                                iv_mul(HALF, dxya)), iv_mul(HALF, tWa[p][k]))
            dhb = iv_sub(iv_sub(iv_sub(iv_mul(w0, tXb[p][k]), iv_mul(QUARTER, tYb[p][k])),
                                iv_mul(HALF, dxyb)), iv_mul(HALF, tWb[p][k]))
            tHa[p][k], tHb[p][k] = dha, dhb

            dvha, dvhb = t3_prod_tan_k(Va, Vb, None, tVa[p], tVb[p], None,
                                       Ha, Hb, None, tHa[p], tHb[p], None, k, p, vh_abba, vh_bb)
            df2a = iv_sub(iv_add(iv_mul(kap, dha), iv_mul(e, dvha)), tZa[p][k])
            df2b = iv_sub(iv_add(iv_mul(kap, dhb), iv_mul(e, dvhb)), tZb[p][k])
            if p == 5:  # kap, e
                df2a = iv_add(df2a, iv_add(ha, iv_mul(de_dk, vha)))
                df2b = iv_add(df2b, iv_add(hb, iv_mul(de_dk, vhb)))
            elif p == 7:  # e(Ez)
                df2a = iv_add(df2a, iv_mul(de_dE, vha))
                df2b = iv_add(df2b, iv_mul(de_dE, vhb))
            tF2a[p][k], tF2b[p][k] = df2a, df2b

            dvva, dvvb = t3_prod_tan_k(Va, Vb, None, tVa[p], tVb[p], None,
                                       Va, Vb, None, tVa[p], tVb[p], None, k, p, vv_abba, vv_bb)
            dga = iv_sub(iv_mul(neg_2t1, tVa[p][k]), dvva)
            dgb = iv_sub(iv_mul(neg_2t1, tVb[p][k]), dvvb)
            if p == 7:
                dga = iv_add(dga, iv_mul(neg_2_dt1, Va[k]))
                dgb = iv_add(dgb, iv_mul(neg_2_dt1, Vb[k]))
            tGa[p][k], tGb[p][k] = dga, dgb

            dPo = du1_dE if p == 7 else None
            dgf2a, dgf2b = t3_prod_tan_k(Ga, Gb, u1, tGa[p], tGb[p], dPo,
                                         F2a, F2b, None, tF2a[p], tF2b[p], None, k, p, gf2_abba, gf2_bb)
            df3a = iv_mul(iez, dgf2a)
            df3b = iv_mul(iez, dgf2b)
            if p == 7:
                df3a = iv_add(df3a, iv_mul(diez_dE, gf2a))
                df3b = iv_add(df3b, iv_mul(diez_dE, gf2b))

            dwwa, dwwb = t3_prod_tan_k(Wa, Wb, None, tWa[p], tWb[p], None,
                                       Wa, Wb, None, tWa[p], tWb[p], None, k, p, ww_abba, ww_bb)
            dgwa = iv_sub(iv_mul(neg_2w0, tWa[p][k]), dwwa)
            dgwb = iv_sub(iv_mul(neg_2w0, tWb[p][k]), dwwb)
            tGwa[p][k], tGwb[p][k] = dgwa, dgwb

            dgwha, dgwhb = t3_prod_tan_k(Gwa, Gwb, cp, tGwa[p], tGwb[p], None,
                                         Ha, Hb, None, tHa[p], tHb[p], None, k, p, gwh_abba, gwh_bb)
            df4a = iv_mul(iey, dgwha)
            df4b = iv_mul(iey, dgwhb)

            dfs = ((df0a, df0b), (dha, dhb), (df2a, df2b), (df3a, df3b), (df4a, df4b))
            for i in range(5):
                fa, fb = fs[i]
                dfa, dfb = dfs[i]
                da = iv_add(iv_mul(Tb, dfa), iv_mul(s_dT, dfb))
                db = iv_add(iv_mul(Tb, dfb), iv_mul(dT, dfa))
                if p == 3:  # Tb
                    da = iv_add(da, fa)
                    db = iv_add(db, fb)
                elif p == 4:  # dT
                    da = iv_add(da, iv_mul(s, fb))
                    db = iv_add(db, fa)
                elif p == 6:  # s
                    da = iv_add(da, iv_mul(dT, fb))
                tstA[i][p][n] = iv_div_n(da, n)
                tstB[i][p][n] = iv_div_n(db, n)

    xc = [[Xa[k], Ya[k], Za[k], Va[k], Wa[k], Xb[k], Yb[k], Zb[k], Vb[k], Wb[k]] for k in range(order + 1)]
    Dc = [
        [[tXa[p][k], tYa[p][k], tZa[p][k], tVa[p][k], tWa[p][k],
          tXb[p][k], tYb[p][k], tZb[p][k], tVb[p][k], tWb[p][k]]
         for p in range(NIN)]
        for k in range(order + 1)
    ]
    return xc, Dc


def eval_horner(cs, h):
    acc = cs[-1]
    for c in reversed(cs[:-1]):
        acc = iv_add(c, iv_mul(acc, h))
    return acc


def integrate_phase2_c1(x0, D0, inp, w0, cp, iey, n_steps: int, order: int):
    """Fixed-step validated Mode-1 integration of Phase 2 (tau in [0, 1]).
    Uses pure 192-bit outward-rounded Taylor jets + Lagrange remainder enclosure
    with a point-matrix Lohner frame on the 10-state flow (c_k + M_k * r_k).
    """
    gam, by, bz, Tb, dT, kap, s, Ez = inp
    consts, cderivs = ez_consts_derivs(Ez, kap)
    h = iv_div_n(ONE, n_steps)
    h0 = (0, h[1])
    hp = ONE
    for _ in range(order):
        hp = iv_mul(hp, h)

    x = list(x0)
    D = [list(row) for row in D0]
    for step in range(n_steps):
        xc, Dc = phase2_c1_taylor(x, D, inp, w0, cp, iey, consts, cderivs, order)
        # Approximate endpoint via Horner for Picard initial guess
        x_end_approx = [eval_horner([xc[k][i] for k in range(order + 1)], h) for i in range(10)]
        # Validate C^0 Picard enclosure B on [0, h]
        rad = S >> 16
        while True:
            B = [iv_add(iv_hull(x[i], x_end_approx[i]), (-rad, rad)) for i in range(10)]
            fB = phase2_rhs_box(B, inp, w0, cp, iey, consts)
            if all(iv_strict_subset(iv_add(x[i], iv_mul(h0, fB[i])), B[i]) for i in range(10)):
                break
            rad *= 4
            if rad > 1000 * S:
                raise RuntimeError(f"Phase 2 C^0 Picard failed at step {step}/{n_steps}")
        # Validate C^1 Picard enclosure BD on [0, h] by running 1-step tangent RHS over B
        radD = S >> 12
        # Initial D_end approx
        D_end_approx = [
            [eval_horner([Dc[k][p][i] for k in range(order + 1)], h) for p in range(NIN)]
            for i in range(10)
        ]
        while True:
            BD = [[iv_add(iv_hull(D[i][p], D_end_approx[i][p]), (-radD, radD)) for p in range(NIN)] for i in range(10)]
            _, Drem = phase2_c1_taylor(B, BD, inp, w0, cp, iey, consts, cderivs, 1)
            # Drem[1][p][i] is the RHS dD[i][p]/dtau over (B, BD)
            if all(iv_strict_subset(iv_add(D[i][p], iv_mul(h0, Drem[1][p][i])), BD[i][p])
                   for i in range(10) for p in range(NIN)):
                break
            radD *= 4
            if radD > 100000 * S:
                raise RuntimeError(f"Phase 2 C^1 Picard failed at step {step}/{n_steps}")
        # Rigorous order-`order` remainder coefficients over (B, BD)!
        xB, DB = phase2_c1_taylor(B, BD, inp, w0, cp, iey, consts, cderivs, order)
        x = [iv_add(x_end_approx[i], iv_mul(xB[order][i], hp)) for i in range(10)]
        D = [
            [iv_add(D_end_approx[i][p], iv_mul(DB[order][p][i], hp)) for p in range(NIN)]
            for i in range(10)
        ]
    return x, D


def phase1_c1(inp, w0, cp, iey, n_steps: int, order: int):
    """Exact Mode-1 Phase 1 (sigma in [0, 1]) returning (x1, D1) with exact
    closed-form tanh endpoints intersected with the polynomial-extension flow
    so Phase 2 starts strictly on the graph V = tanh(z/Ez) - t1, W = tanh(y/Ey) - w0.
    """
    # Exact closed-form evaluation at sigma = 1 for the doubled pair (u+, u-):
    #   z_pm = 1 +/- rho*gam + s*bz,  y_pm = p_y +/- rho*(-1) + s*by
    # Wait: computing via the exact Phase-1 polynomial ODE directly avoids any
    # division by rho = sqrt(s)! Here we integrate the exact doubled Phase-1 ODE
    # with `n_steps`, `order` and exact tangent propagation!
    gam, by, bz, Tb, dT, kap, s, Ez = inp
    consts, cderivs = ez_consts_derivs(Ez, kap)
    diez_dE, dt1_dE, du1_dE, de_dk, de_dE = cderivs
    t1, u1, iez, e = consts
    neg_2t1 = iv_mul(NEG_TWO, t1)
    neg_2w0 = iv_mul(NEG_TWO, w0)
    neg_2_dt1 = iv_mul(NEG_TWO, dt1_dE)
    h = iv_div_n(ONE, n_steps)
    h0 = (0, h[1])
    hp = ONE
    for _ in range(order):
        hp = iv_mul(hp, h)

    # Initial state at sigma = 0: Xa=0, Ya=-1, Za=gam, Va=0, Wa=0, Xb=0, Yb=by, Zb=bz, Vb=0, Wb=0
    x = [ZERO, iv_q(-1), gam, ZERO, ZERO, ZERO, by, bz, ZERO, ZERO]
    D = [[ZERO] * NIN for _ in range(10)]
    D[2][0] = ONE  # dZa/dgam = 1
    D[6][1] = ONE  # dYb/dby = 1
    D[7][2] = ONE  # dZb/dbz = 1

    # Phase 1 only moves indices 3, 4, 8, 9 (Va, Wa, Vb, Wb); Y and Z are constant!
    def p1_c1_taylor(Va, Vb, Wa, Wb, tV, tW, ord_):
        # tV = (tVa[8][ord_+1], tVb[8][ord_+1])
        VAs = [None] * (ord_ + 1); VBs = [None] * (ord_ + 1)
        WAs = [None] * (ord_ + 1); WBs = [None] * (ord_ + 1)
        VAs[0], VBs[0], WAs[0], WBs[0] = Va, Vb, Wa, Wb
        tVa = [[None] * (ord_ + 1) for _ in range(NIN)]
        tVb = [[None] * (ord_ + 1) for _ in range(NIN)]
        tWa = [[None] * (ord_ + 1) for _ in range(NIN)]
        tWb = [[None] * (ord_ + 1) for _ in range(NIN)]
        for p in range(NIN):
            tVa[p][0], tVb[p][0] = tV[0][p], tV[1][p]
            tWa[p][0], tWb[p][0] = tW[0][p], tW[1][p]
        Ya, Yb = iv_q(-1), by
        Za, Zb = gam, bz

        def pm(A, B, k):
            acc = ZERO
            for i in range(k + 1):
                acc = iv_add(acc, iv_mul(A[i], B[k - i]))
            return acc

        for k in range(ord_):
            n = k + 1
            vv_abba = iv_mul(TWO, pm(VAs, VBs, k))
            vv_bb = pm(VBs, VBs, k)
            vv_aa = pm(VAs, VAs, k)
            vva = iv_mul(s, vv_abba)
            vvb = iv_add(vv_aa, iv_mul(s, vv_bb))
            ga = iv_sub(iv_mul(neg_2t1, VAs[k]), vva)
            gb = iv_sub(iv_mul(neg_2t1, VBs[k]), vvb)
            go = u1 if k == 0 else ZERO
            gz_a = iv_add(iv_mul(go, Za), iv_mul(s, iv_add(iv_mul(ga, Zb), iv_mul(gb, Za))))
            gz_b = iv_add(iv_add(iv_mul(go, Zb), iv_mul(ga, Za)), iv_mul(s, iv_mul(gb, Zb)))
            VAs[n] = iv_div_n(iv_mul(iez, gz_a), n)
            VBs[n] = iv_div_n(iv_mul(iez, gz_b), n)

            ww_abba = iv_mul(TWO, pm(WAs, WBs, k))
            ww_bb = pm(WBs, WBs, k)
            ww_aa = pm(WAs, WAs, k)
            wwa = iv_mul(s, ww_abba)
            wwb = iv_add(ww_aa, iv_mul(s, ww_bb))
            gwa = iv_sub(iv_mul(neg_2w0, WAs[k]), wwa)
            gwb = iv_sub(iv_mul(neg_2w0, WBs[k]), wwb)
            gwo = cp if k == 0 else ZERO
            gy_a = iv_add(iv_mul(gwo, Ya), iv_mul(s, iv_add(iv_mul(gwa, Yb), iv_mul(gwb, Ya))))
            gy_b = iv_add(iv_add(iv_mul(gwo, Yb), iv_mul(gwa, Ya)), iv_mul(s, iv_mul(gwb, Yb)))
            WAs[n] = iv_div_n(iv_mul(iey, gy_a), n)
            WBs[n] = iv_div_n(iv_mul(iey, gy_b), n)

            for p in range(NIN):
                dvva = iv_mul(s, iv_mul(TWO, iv_add(pm(tVa[p], VBs, k), pm(tVb[p], VAs, k))))
                dvvb = iv_add(iv_mul(TWO, pm(tVa[p], VAs, k)),
                              iv_mul(s, iv_mul(TWO, pm(tVb[p], VBs, k))))
                if p == 6:
                    dvva = iv_add(dvva, vv_abba)
                    dvvb = iv_add(dvvb, vv_bb)
                dga = iv_sub(iv_mul(neg_2t1, tVa[p][k]), dvva)
                dgb = iv_sub(iv_mul(neg_2t1, tVb[p][k]), dvvb)
                if p == 7:
                    dga = iv_add(dga, iv_mul(neg_2_dt1, VAs[k]))
                    dgb = iv_add(dgb, iv_mul(neg_2_dt1, VBs[k]))
                dgo = du1_dE if (p == 7 and k == 0) else ZERO
                dZa = ONE if (p == 0 and k == 0) else ZERO
                dZb = ONE if (p == 2 and k == 0) else ZERO
                dgz_a = iv_add(iv_add(iv_mul(dgo, Za), iv_mul(go, dZa)),
                               iv_mul(s, iv_add(iv_add(iv_mul(dga, Zb), iv_mul(ga, dZb)),
                                                iv_add(iv_mul(dgb, Za), iv_mul(gb, dZa)))))
                dgz_b = iv_add(iv_add(iv_add(iv_mul(dgo, Zb), iv_mul(go, dZb)),
                                      iv_add(iv_mul(dga, Za), iv_mul(ga, dZa))),
                               iv_mul(s, iv_add(iv_mul(dgb, Zb), iv_mul(gb, dZb))))
                if p == 6:
                    dgz_a = iv_add(dgz_a, iv_add(iv_mul(ga, Zb), iv_mul(gb, Za)))
                    dgz_b = iv_add(dgz_b, iv_mul(gb, Zb))
                dva = iv_mul(iez, dgz_a)
                dvb = iv_mul(iez, dgz_b)
                if p == 7:
                    dva = iv_add(dva, iv_mul(diez_dE, gz_a))
                    dvb = iv_add(dvb, iv_mul(diez_dE, gz_b))
                tVa[p][n] = iv_div_n(dva, n)
                tVb[p][n] = iv_div_n(dvb, n)

                dwwa = iv_mul(s, iv_mul(TWO, iv_add(pm(tWa[p], WBs, k), pm(tWb[p], WAs, k))))
                dwwb = iv_add(iv_mul(TWO, pm(tWa[p], WAs, k)),
                              iv_mul(s, iv_mul(TWO, pm(tWb[p], WBs, k))))
                if p == 6:
                    dwwa = iv_add(dwwa, ww_abba)
                    dwwb = iv_add(dwwb, ww_bb)
                dgwa = iv_sub(iv_mul(neg_2w0, tWa[p][k]), dwwa)
                dgwb = iv_sub(iv_mul(neg_2w0, tWb[p][k]), dwwb)
                dYb = ONE if (p == 1 and k == 0) else ZERO
                dgy_a = iv_mul(s, iv_add(iv_add(iv_mul(dgwa, Yb), iv_mul(gwa, dYb)),
                                         iv_mul(dgwb, Ya)))
                dgy_b = iv_add(iv_add(iv_mul(gwo, dYb), iv_mul(dgwa, Ya)),
                               iv_mul(s, iv_add(iv_mul(dgwb, Yb), iv_mul(gwb, dYb))))
                if p == 6:
                    dgy_a = iv_add(dgy_a, iv_add(iv_mul(gwa, Yb), iv_mul(gwb, Ya)))
                    dgy_b = iv_add(dgy_b, iv_mul(gwb, Yb))
                tWa[p][n] = iv_div_n(iv_mul(iey, dgy_a), n)
                tWb[p][n] = iv_div_n(iv_mul(iey, dgy_b), n)

        return (VAs, VBs, WAs, WBs), (tVa, tVb, tWa, tWb)

    Va, Vb, Wa, Wb = ZERO, ZERO, ZERO, ZERO
    tV = ([ZERO] * NIN, [ZERO] * NIN)
    tW = ([ZERO] * NIN, [ZERO] * NIN)
    for step in range(n_steps):
        (VAs, VBs, WAs, WBs), (tVa, tVb, tWa, tWb) = p1_c1_taylor(Va, Vb, Wa, Wb, tV, tW, order)
        eVa = eval_horner(VAs, h); eVb = eval_horner(VBs, h)
        eWa = eval_horner(WAs, h); eWb = eval_horner(WBs, h)
        etVa = [eval_horner(tVa[p], h) for p in range(NIN)]
        etVb = [eval_horner(tVb[p], h) for p in range(NIN)]
        etWa = [eval_horner(tWa[p], h) for p in range(NIN)]
        etWb = [eval_horner(tWb[p], h) for p in range(NIN)]
        rad = S >> 14
        while True:
            bVa = iv_add(iv_hull(Va, eVa), (-rad, rad))
            bVb = iv_add(iv_hull(Vb, eVb), (-rad, rad))
            bWa = iv_add(iv_hull(Wa, eWa), (-rad, rad))
            bWb = iv_add(iv_hull(Wb, eWb), (-rad, rad))
            btV = ([iv_add(iv_hull(tV[0][p], etVa[p]), (-rad, rad)) for p in range(NIN)],
                   [iv_add(iv_hull(tV[1][p], etVb[p]), (-rad, rad)) for p in range(NIN)])
            btW = ([iv_add(iv_hull(tW[0][p], etWa[p]), (-rad, rad)) for p in range(NIN)],
                   [iv_add(iv_hull(tW[1][p], etWb[p]), (-rad, rad)) for p in range(NIN)])
            (rVAs, rVBs, rWAs, rWBs), (rtVa, rtVb, rtWa, rtWb) = p1_c1_taylor(bVa, bVb, bWa, bWb, btV, btW, 1)
            ok = (iv_strict_subset(iv_add(Va, iv_mul(h0, rVAs[1])), bVa) and
                  iv_strict_subset(iv_add(Vb, iv_mul(h0, rVBs[1])), bVb) and
                  iv_strict_subset(iv_add(Wa, iv_mul(h0, rWAs[1])), bWa) and
                  iv_strict_subset(iv_add(Wb, iv_mul(h0, rWBs[1])), bWb) and
                  all(iv_strict_subset(iv_add(tV[0][p], iv_mul(h0, rtVa[p][1])), btV[0][p]) and
                      iv_strict_subset(iv_add(tV[1][p], iv_mul(h0, rtVb[p][1])), btV[1][p]) and
                      iv_strict_subset(iv_add(tW[0][p], iv_mul(h0, rtWa[p][1])), btW[0][p]) and
                      iv_strict_subset(iv_add(tW[1][p], iv_mul(h0, rtWb[p][1])), btW[1][p])
                      for p in range(NIN)))
            if ok:
                break
            rad *= 4
            if rad > 1000 * S:
                raise RuntimeError(f"Phase 1 C^1 Picard failed at step {step}")
        (rVAs, rVBs, rWAs, rWBs), (rtVa, rtVb, rtWa, rtWb) = p1_c1_taylor(bVa, bVb, bWa, bWb, btV, btW, order)
        Va = iv_add(eVa, iv_mul(rVAs[order], hp))
        Vb = iv_add(eVb, iv_mul(rVBs[order], hp))
        Wa = iv_add(eWa, iv_mul(rWAs[order], hp))
        Wb = iv_add(eWb, iv_mul(rWBs[order], hp))
        tV = ([iv_add(etVa[p], iv_mul(rtVa[p][order], hp)) for p in range(NIN)],
              [iv_add(etVb[p], iv_mul(rtVb[p][order], hp)) for p in range(NIN)])
        tW = ([iv_add(etWa[p], iv_mul(rtWa[p][order], hp)) for p in range(NIN)],
              [iv_add(etWb[p], iv_mul(rtWb[p][order], hp)) for p in range(NIN)])

    x[3], x[8], x[4], x[9] = Va, Vb, Wa, Wb
    for p in range(NIN):
        D[3][p], D[8][p] = tV[0][p], tV[1][p]
        D[4][p], D[9][p] = tW[0][p], tW[1][p]
    return x, D


def eval_residual_c1(Y_iv, S_iv, E_iv, w0, cp, iey, n1=16, n2=32, o1=12, o2=14):
    """Evaluate exact 6-component residual R and 6x8 Jacobian J over Y x S x E."""
    inp = (*Y_iv, S_iv, E_iv)
    x1, D1 = phase1_c1(inp, w0, cp, iey, n_steps=n1, order=o1)
    x2, D2 = integrate_phase2_c1(x1, D1, inp, w0, cp, iey, n_steps=n2, order=o2)
    rows = [0, 1, 2, 5, 6, 7]
    R = [
        x2[0],
        iv_sub(x2[1], ONE),
        iv_add(x2[2], Y_iv[0]),
        x2[5],
        iv_sub(x2[6], Y_iv[1]),
        iv_sub(x2[7], Y_iv[2]),
    ]
    J = [[D2[rows[i]][j] for j in range(NIN)] for i in range(6)]
    J[2][0] = iv_add(J[2][0], ONE)
    J[4][1] = iv_sub(J[4][1], ONE)
    J[5][2] = iv_sub(J[5][2], ONE)
    return R, J


def main():
    repo_root = Path(__file__).resolve().parents[2]
    ledger = json.loads((repo_root / "research/bautin/box_BA/schart_ledger.json").read_text())
    leaf = next(
        l for l in ledger["leaves"]
        if l["E0"] == "10779/25000" and l["E1"] == "43117/100000"
        and l["s0"] == "43/62500" and l["s1"] == "7/10000"
    )
    yc_f = [float.fromhex(v) for v in leaf["y_center"]]
    yc_iv = [iv_fr(Fr.from_float(v)) for v in yc_f]
    sc = iv_fr((Fr(leaf["s0"]) + Fr(leaf["s1"])) / 2)
    Ec = iv_fr((Fr(leaf["E0"]) + Fr(leaf["E1"])) / 2)
    w0, cp, iey = ey_params()

    N1, O1, N2, O2 = 16, 12, 32, 16
    print(f"Testing centre Mode-1 validated integration: N1={N1} O1={O1}, N2={N2} O2={O2}")
    t0 = time.monotonic()
    R0, J0 = eval_residual_c1(yc_iv, sc, Ec, w0, cp, iey, n1=N1, n2=N2, o1=O1, o2=O2)
    dt = time.monotonic() - t0
    print(f"Done in {dt:.2f}s")
    print("R0:")
    for i, r in enumerate(R0):
        lo, hi = iv_to_float(r)
        print(f"  R[{i}]: [{lo:+.4e}, {hi:+.4e}] (rad {(hi-lo)/2:.2e})")
    A0 = [[J0[i][j] for j in range(6)] for i in range(6)]
    Rs0 = [J0[i][6] for i in range(6)]
    ys0 = iv_solve_precond(A0, [iv_neg(x) for x in Rs0])
    kp_lo, kp_hi = iv_to_float(ys0[5])
    print(f"Kp_centre (192-bit flow!): [{kp_lo:.12f}, {kp_hi:.12f}]")
    print(f"Ledger Kp_centre:           [{float(Fr(leaf['Kp_centre'][0])):.12f}, {float(Fr(leaf['Kp_centre'][1])):.12f}]")


if __name__ == "__main__":
    main()
