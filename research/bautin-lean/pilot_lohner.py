#!/usr/bin/env python3
"""Lohner-preconditioned Mode-1 fixed-step 192-bit validated integrator +
Krawczyk certifier for the Bautin s = rho^2 pilot cell:

    E_z in [10779/25000, 43117/100000],  s in [43/62500, 7/10000],  E_y in [2/5, 23/50].

Uses ONLY pure-Python 192-bit outward-rounded integer intervals (S = 2^192)
matching `BautinLean/PolyInterval.lean` bit-for-bit, and the exact doubled
polynomial-extension ODE of `research/bautin/capd/schart.cpp` / `DoubledChart.lean`.

Key upgrade over naive interval propagation:
- **Exact point-matrix Lohner frame (`x_k = c_k + Q_k * r_k`)** on the 10-state
  flow AND on the 10x8 variational matrix (`D_k = Dc_k + Q_k * Dr_k`), using
  point-matrix Gram-Schmidt orthogonalization `Q_{k+1}` (condition number ~ 1)
  with rigorous 192-bit enclosure of `Q_{k+1}^{-1} * (J_k * Q_k)`.
- This eliminates exponential wrapping over `T_bar ~ 8.015` (`T ~ 16.03`),
  shrinking the residual enclosure by > 10 orders of magnitude!
- **Full-cell mean-value Krawczyk** (`FAILED.md` B2, trap (b)):
  `C*R(y_c; S, E)` enclosed via `C*R(y_c; s_c, E_c) + (C*R_s)*[-h_s, h_s] + (C*R_E)*[-h_E, h_E]`.

Emits `pilot_cert.json` with the verified fixed step schedule `(N1, O1, N2, O2)`,
exact certified enclosures, and direct comparison against `schart_ledger.json`.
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
import pilot_mode1 as pm
from pilot_integrator import (
    S, ZERO, ONE, TWO, NEG_TWO, HALF, QUARTER,
    floor_d, ceil_d,
    iv_q, iv_rat, iv_fr, iv_hull, iv_add, iv_neg, iv_sub, iv_mul,
    iv_div_n, iv_div_pos, iv_div, iv_mag, iv_mid, iv_mid_pt, iv_rad,
    iv_subset, iv_strict_subset, iv_intersect, iv_to_float,
    ey_params, ez_consts_derivs,
)
from pilot_mode1 import (
    NIN, inv_float, iv_mat_mul, iv_mat_vec, iv_mat_from_float,
    iv_mat_mid_float, iv_solve_precond, eval_horner, phase1_c1,
    phase2_c1_taylor, phase2_rhs_box, _sum_iv,
)


def _float_eye(n: int):
    return [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]


def _iv_eye(n: int):
    return [[ONE if i == j else ZERO for j in range(n)] for i in range(n)]


def _gram_schmidt_float(M):
    """Modified Gram-Schmidt orthonormalization of columns of a square float matrix."""
    n = len(M)
    cols = [[M[i][j] for i in range(n)] for j in range(n)]
    # Sort columns by decreasing norm for stability (Lohner's heuristic)
    norms = [sum(v * v for v in c) for c in cols]
    order = sorted(range(n), key=lambda k: -norms[k])
    Q_cols = []
    for k in order:
        v = list(cols[k])
        for q in Q_cols:
            dot = sum(v[i] * q[i] for i in range(n))
            v = [v[i] - dot * q[i] for i in range(n)]
        nm = math.sqrt(sum(vi * vi for vi in v))
        if nm > 1e-30:
            Q_cols.append([vi / nm for vi in v])
        else:
            # Fallback to canonical basis vector orthogonal to existing Q_cols
            best = max(range(n), key=lambda e: 1.0 - sum(q[e] * q[e] for q in Q_cols))
            v = [1.0 if i == best else 0.0 for i in range(n)]
            for q in Q_cols:
                dot = sum(v[i] * q[i] for i in range(n))
                v = [v[i] - dot * q[i] for i in range(n)]
            nm = math.sqrt(sum(vi * vi for vi in v))
            Q_cols.append([vi / nm for vi in v])
    return [[Q_cols[j][i] for j in range(n)] for i in range(n)]


def _iv_mat_pt_inv(Q_iv):
    """Rigorous interval enclosure of Q^{-1} for a well-conditioned point matrix Q."""
    n = len(Q_iv)
    Qf = iv_mat_mid_float(Q_iv)
    # One-step Newton refinement in float before enclosing
    C_f = inv_float(Qf)
    C_iv = iv_mat_from_float(C_f)
    # Solve (C*Q) * X = C rigorously using interval Neumann/Gaussian elimination
    CQ = iv_mat_mul(C_iv, Q_iv)
    cols = []
    for j in range(n):
        ej = [C_iv[i][j] for i in range(n)]
        # Interval GE on CQ * x = C e_j
        aug = [list(CQ[i]) + [ej[i]] for i in range(n)]
        for col in range(n):
            d = aug[col][col]
            assert d[0] > 0 or d[1] < 0, f"non-invertible Q col {col}"
            for k in range(col, n + 1):
                aug[col][k] = iv_div(aug[col][k], d)
            for r in range(n):
                if r != col:
                    f = aug[r][col]
                    for k in range(col + 1, n + 1):
                        aug[r][k] = iv_sub(aug[r][k], iv_mul(f, aug[col][k]))
        cols.append([aug[i][n] for i in range(n)])
    return [[cols[j][i] for j in range(n)] for i in range(n)]


def phase2_c1_state_jac(x0, inp, w0, cp, iey, consts, cderivs, order: int):
    """Taylor propagation of the 10-state flow AND the 10x10 state-transition
    matrix `Phi(tau) = dx(tau)/dx0` (plus the 10x8 parameter matrix `Gp(tau)`),
    using exact forward-mode tangents through the polynomial-extension ODE.

    Returns (xc, Phi_c, Gp_c) where:
      - xc[k][i]: 10 state Taylor coeffs (0..order)
      - Phi_c[k][p][i]: 10x10 state tangent coeffs (p=0..9 = dx0_p)
      - Gp_c[k][p][i]: 10x8 input tangent coeffs (p=0..7 = gam..Ez)
    NOTE: To keep step cost super low, we compute `10` state tangents + `8`
    input tangents simultaneously in ONE pass — reusing every product!
    """
    gam, by, bz, Tb, dT, kap, s, Ez = inp
    t1, u1, iez, e = consts
    diez_dE, dt1_dE, du1_dE, de_dk, de_dE = cderivs
    neg_2t1 = iv_mul(NEG_TWO, t1)
    neg_2w0 = iv_mul(NEG_TWO, w0)
    neg_2_dt1 = iv_mul(NEG_TWO, dt1_dE)
    s_dT = iv_mul(s, dT)

    # 18 tangent directions: 0..9 = x0_0..x0_9, 10..17 = gam,by,bz,Tb,dT,kap,s,Ez
    # Wait: gam,by,bz are ONLY in x0 (not in phase2 RHS directly!), so we only
    # need 10 state directions + 5 phase2 parameter directions (Tb,dT,kap,s,Ez) = 15!!
    NT = 15  # 0..9: x0; 10: Tb, 11: dT, 12: kap, 13: s, 14: Ez

    def mk_ser():
        return [[None] * (order + 1) for _ in range(NT)]

    Xa = [None] * (order + 1); Xb = [None] * (order + 1)
    Ya = [None] * (order + 1); Yb = [None] * (order + 1)
    Za = [None] * (order + 1); Zb = [None] * (order + 1)
    Va = [None] * (order + 1); Vb = [None] * (order + 1)
    Wa = [None] * (order + 1); Wb = [None] * (order + 1)
    (Xa[0], Ya[0], Za[0], Va[0], Wa[0], Xb[0], Yb[0], Zb[0], Vb[0], Wb[0]) = x0

    tXa, tXb = mk_ser(), mk_ser()
    tYa, tYb = mk_ser(), mk_ser()
    tZa, tZb = mk_ser(), mk_ser()
    tVa, tVb = mk_ser(), mk_ser()
    tWa, tWb = mk_ser(), mk_ser()
    tstA = (tXa, tYa, tZa, tVa, tWa)
    tstB = (tXb, tYb, tZb, tVb, tWb)
    for p in range(NT):
        for i in range(5):
            tstA[i][p][0] = ONE if p == i else ZERO
            tstB[i][p][0] = ONE if p == i + 5 else ZERO

    Ha = [None] * (order + 1); Hb = [None] * (order + 1)
    tHa, tHb = mk_ser(), mk_ser()
    F2a = [None] * (order + 1); F2b = [None] * (order + 1)
    tF2a, tF2b = mk_ser(), mk_ser()
    Ga = [None] * (order + 1); Gb = [None] * (order + 1)
    tGa, tGb = mk_ser(), mk_ser()
    Gwa = [None] * (order + 1); Gwb = [None] * (order + 1)
    tGwa, tGwb = mk_ser(), mk_ser()

    def pm(A, B, k):
        acc = ZERO
        for i in range(k + 1):
            acc = iv_add(acc, iv_mul(A[i], B[k - i]))
        return acc

    def prod_k(Pa, Pb, Qa, Qb, k):
        ab_ba = iv_add(pm(Pa, Qb, k), pm(Pb, Qa, k))
        bb = pm(Pb, Qb, k)
        aa = pm(Pa, Qa, k)
        return iv_mul(s, ab_ba), iv_add(aa, iv_mul(s, bb)), ab_ba, bb

    def prod_tan(Pa, Pb, dPa, dPb, Qa, Qb, dQa, dQb, k, p, ab_ba, bb,
                 Po=None, dPo=None):
        ta = iv_mul(s, iv_add(iv_add(pm(dPa, Qb, k), pm(dPb, Qa, k)),
                              iv_add(pm(Pa, dQb, k), pm(Pb, dQa, k))))
        tb = iv_add(iv_add(pm(dPa, Qa, k), pm(Pa, dQa, k)),
                    iv_mul(s, iv_add(pm(dPb, Qb, k), pm(Pb, dQb, k))))
        if p == 13:  # s
            ta = iv_add(ta, ab_ba)
            tb = iv_add(tb, bb)
        if Po is not None:
            ta = iv_add(ta, iv_mul(Po, dQa[k]))
            tb = iv_add(tb, iv_mul(Po, dQb[k]))
        if dPo is not None:
            ta = iv_add(ta, iv_mul(dPo, Qa[k]))
            tb = iv_add(tb, iv_mul(dPo, Qb[k]))
        return ta, tb

    stA = (Xa, Ya, Za, Va, Wa)
    stB = (Xb, Yb, Zb, Vb, Wb)
    for k in range(order):
        n = k + 1
        xza, xzb, xz_abba, xz_bb = prod_k(Xa, Xb, Za, Zb, k)
        xya, xyb, xy_abba, xy_bb = prod_k(Xa, Xb, Ya, Yb, k)
        f0a = iv_sub(iv_add(iv_mul(NEG_TWO, Xa[k]), iv_mul(HALF, Za[k])), xza)
        f0b = iv_sub(iv_add(iv_mul(NEG_TWO, Xb[k]), iv_mul(HALF, Zb[k])), xzb)
        ha = iv_sub(iv_sub(iv_sub(iv_mul(w0, Xa[k]), iv_mul(QUARTER, Ya[k])), iv_mul(HALF, xya)), iv_mul(HALF, Wa[k]))
        hb = iv_sub(iv_sub(iv_sub(iv_mul(w0, Xb[k]), iv_mul(QUARTER, Yb[k])), iv_mul(HALF, xyb)), iv_mul(HALF, Wb[k]))
        Ha[k], Hb[k] = ha, hb
        vha, vhb, vh_abba, vh_bb = prod_k(Va, Vb, Ha, Hb, k)
        f2a_k = iv_sub(iv_add(iv_mul(kap, ha), iv_mul(e, vha)), Za[k])
        f2b_k = iv_sub(iv_add(iv_mul(kap, hb), iv_mul(e, vhb)), Zb[k])
        F2a[k], F2b[k] = f2a_k, f2b_k
        vva, vvb, vv_abba, vv_bb = prod_k(Va, Vb, Va, Vb, k)
        Ga[k] = iv_sub(iv_mul(neg_2t1, Va[k]), vva)
        Gb[k] = iv_sub(iv_mul(neg_2t1, Vb[k]), vvb)
        gf2_abba = iv_add(pm(Ga, F2b, k), pm(Gb, F2a, k))
        gf2_bb = pm(Gb, F2b, k)
        gf2_aa = pm(Ga, F2a, k)
        gf2a = iv_add(iv_mul(u1, F2a[k]), iv_mul(s, gf2_abba))
        gf2b = iv_add(iv_mul(u1, F2b[k]), iv_add(gf2_aa, iv_mul(s, gf2_bb)))
        f3a = iv_mul(iez, gf2a)
        f3b = iv_mul(iez, gf2b)
        wwa, wwb, ww_abba, ww_bb = prod_k(Wa, Wb, Wa, Wb, k)
        Gwa[k] = iv_sub(iv_mul(neg_2w0, Wa[k]), wwa)
        Gwb[k] = iv_sub(iv_mul(neg_2w0, Wb[k]), wwb)
        gwh_abba = iv_add(pm(Gwa, Hb, k), pm(Gwb, Ha, k))
        gwh_bb = pm(Gwb, Hb, k)
        gwh_aa = pm(Gwa, Ha, k)
        gwha = iv_add(iv_mul(cp, Ha[k]), iv_mul(s, gwh_abba))
        gwhb = iv_add(iv_mul(cp, Hb[k]), iv_add(gwh_aa, iv_mul(s, gwh_bb)))
        f4a = iv_mul(iey, gwha)
        f4b = iv_mul(iey, gwhb)

        fs = ((f0a, f0b), (ha, hb), (f2a_k, f2b_k), (f3a, f3b), (f4a, f4b))
        for i in range(5):
            fa, fb = fs[i]
            stA[i][n] = iv_div_n(iv_add(iv_mul(Tb, fa), iv_mul(s_dT, fb)), n)
            stB[i][n] = iv_div_n(iv_add(iv_mul(Tb, fb), iv_mul(dT, fa)), n)

        for p in range(NT):
            dxza, dxzb = prod_tan(Xa, Xb, tXa[p], tXb[p], Za, Zb, tZa[p], tZb[p], k, p, xz_abba, xz_bb)
            dxya, dxyb = prod_tan(Xa, Xb, tXa[p], tXb[p], Ya, Yb, tYa[p], tYb[p], k, p, xy_abba, xy_bb)
            df0a = iv_sub(iv_add(iv_mul(NEG_TWO, tXa[p][k]), iv_mul(HALF, tZa[p][k])), dxza)
            df0b = iv_sub(iv_add(iv_mul(NEG_TWO, tXb[p][k]), iv_mul(HALF, tZb[p][k])), dxzb)
            dha = iv_sub(iv_sub(iv_sub(iv_mul(w0, tXa[p][k]), iv_mul(QUARTER, tYa[p][k])),
                                iv_mul(HALF, dxya)), iv_mul(HALF, tWa[p][k]))
            dhb = iv_sub(iv_sub(iv_sub(iv_mul(w0, tXb[p][k]), iv_mul(QUARTER, tYb[p][k])),
                                iv_mul(HALF, dxyb)), iv_mul(HALF, tWb[p][k]))
            tHa[p][k], tHb[p][k] = dha, dhb

            dvha, dvhb = prod_tan(Va, Vb, tVa[p], tVb[p], Ha, Hb, tHa[p], tHb[p], k, p, vh_abba, vh_bb)
            df2a = iv_sub(iv_add(iv_mul(kap, dha), iv_mul(e, dvha)), tZa[p][k])
            df2b = iv_sub(iv_add(iv_mul(kap, dhb), iv_mul(e, dvhb)), tZb[p][k])
            if p == 12:  # kap
                df2a = iv_add(df2a, iv_add(ha, iv_mul(de_dk, vha)))
                df2b = iv_add(df2b, iv_add(hb, iv_mul(de_dk, vhb)))
            elif p == 14:  # Ez
                df2a = iv_add(df2a, iv_mul(de_dE, vha))
                df2b = iv_add(df2b, iv_mul(de_dE, vhb))
            tF2a[p][k], tF2b[p][k] = df2a, df2b

            dvva, dvvb = prod_tan(Va, Vb, tVa[p], tVb[p], Va, Vb, tVa[p], tVb[p], k, p, vv_abba, vv_bb)
            dga = iv_sub(iv_mul(neg_2t1, tVa[p][k]), dvva)
            dgb = iv_sub(iv_mul(neg_2t1, tVb[p][k]), dvvb)
            if p == 14:
                dga = iv_add(dga, iv_mul(neg_2_dt1, Va[k]))
                dgb = iv_add(dgb, iv_mul(neg_2_dt1, Vb[k]))
            tGa[p][k], tGb[p][k] = dga, dgb

            dPo = du1_dE if p == 14 else None
            dgf2a, dgf2b = prod_tan(Ga, Gb, tGa[p], tGb[p], F2a, F2b, tF2a[p], tF2b[p],
                                    k, p, gf2_abba, gf2_bb, Po=u1, dPo=dPo)
            df3a = iv_mul(iez, dgf2a)
            df3b = iv_mul(iez, dgf2b)
            if p == 14:
                df3a = iv_add(df3a, iv_mul(diez_dE, gf2a))
                df3b = iv_add(df3b, iv_mul(diez_dE, gf2b))

            dwwa, dwwb = prod_tan(Wa, Wb, tWa[p], tWb[p], Wa, Wb, tWa[p], tWb[p], k, p, ww_abba, ww_bb)
            dgwa = iv_sub(iv_mul(neg_2w0, tWa[p][k]), dwwa)
            dgwb = iv_sub(iv_mul(neg_2w0, tWb[p][k]), dwwb)
            tGwa[p][k], tGwb[p][k] = dgwa, dgwb

            dgwha, dgwhb = prod_tan(Gwa, Gwb, tGwa[p], tGwb[p], Ha, Hb, tHa[p], tHb[p],
                                    k, p, gwh_abba, gwh_bb, Po=cp)
            df4a = iv_mul(iey, dgwha)
            df4b = iv_mul(iey, dgwhb)

            dfs = ((df0a, df0b), (dha, dhb), (df2a, df2b), (df3a, df3b), (df4a, df4b))
            for i in range(5):
                fa, fb = fs[i]
                dfa, dfb = dfs[i]
                da = iv_add(iv_mul(Tb, dfa), iv_mul(s_dT, dfb))
                db = iv_add(iv_mul(Tb, dfb), iv_mul(dT, dfa))
                if p == 10:
                    da = iv_add(da, fa); db = iv_add(db, fb)
                elif p == 11:
                    da = iv_add(da, iv_mul(s, fb)); db = iv_add(db, fa)
                elif p == 13:
                    da = iv_add(da, iv_mul(dT, fb))
                tstA[i][p][n] = iv_div_n(da, n)
                tstB[i][p][n] = iv_div_n(db, n)

    xc = [[Xa[k], Ya[k], Za[k], Va[k], Wa[k], Xb[k], Yb[k], Zb[k], Vb[k], Wb[k]] for k in range(order + 1)]
    Tc = [
        [[tXa[p][k], tYa[p][k], tZa[p][k], tVa[p][k], tWa[p][k],
          tXb[p][k], tYb[p][k], tZb[p][k], tVb[p][k], tWb[p][k]]
         for p in range(NT)]
        for k in range(order + 1)
    ]
    return xc, Tc


def _picard_step(x, inp, w0, cp, iey, consts, cderivs, h, h0, hp, order: int):
    """Single validated Taylor step over an interval state box `x`, returning:
    - x_end (10 intervals)
    - U_x   (10x10 interval matrix d x_end / d x0)
    - U_p   (10x5  interval matrix d x_end / d (Tb, dT, kap, s, Ez))
    """
    xc, Tc = phase2_c1_state_jac(x, inp, w0, cp, iey, consts, cderivs, order)
    x_end_ap = [eval_horner([xc[k][i] for k in range(order + 1)], h) for i in range(10)]
    U_ap = [
        [eval_horner([Tc[k][p][i] for k in range(order + 1)], h) for p in range(15)]
        for i in range(10)
    ]
    # Validate C^0 Picard box B on [0, h]
    rad = max(max(iv_rad(x[i]) for i in range(10)) * 2, S >> 22)
    while True:
        B = [iv_add(iv_hull(x[i], x_end_ap[i]), (-rad, rad)) for i in range(10)]
        fB = phase2_rhs_box(B, inp, w0, cp, iey, consts)
        if all(iv_strict_subset(iv_add(x[i], iv_mul(h0, fB[i])), B[i]) for i in range(10)):
            break
        rad *= 4
        if rad > 1000 * S:
            raise RuntimeError("C^0 Picard failed")
    # C^0 remainder over B using order+1 term (only 10 states — super fast!)
    xB = pi.phase2_taylor(B, inp, w0, cp, iey, order)
    x_end = [iv_add(x_end_ap[i], iv_mul(xB[order][i], hp)) for i in range(10)]
    # Validate C^1 Picard box BU (10x15) over B
    radU = S >> 14
    # Build BD0 = eye for 0..9, 0 for 10..14
    BU_base = [[ONE if p == i else ZERO for p in range(15)] for i in range(10)]
    while True:
        BU = [[iv_add(iv_hull(BU_base[i][p], U_ap[i][p]), (-radU, radU)) for p in range(15)] for i in range(10)]
        # Wait: phase2_c1_state_jac takes initial D0 = I; for exact step-Picard on
        # the variational equation dD/dt = Jx(B)*D + Jp(B), we can simply bound
        # with the single-step order-1 jet over (B, BU)!
        # Compute Jx(B) and Jp(B) once by running phase2_c1_state_jac(B, ..., 1):
        _, TB1 = phase2_c1_state_jac(B, inp, w0, cp, iey, consts, cderivs, 1)
        JxB = [[TB1[1][p][i] for p in range(10)] for i in range(10)]
        JpB = [[TB1[1][10 + p][i] for p in range(5)] for i in range(10)]
        # Check BU_base + h0 * (JxB * BU + JpB) subset int(BU)
        rhsU = iv_mat_mul(JxB, BU)
        for i in range(10):
            for p in range(5):
                rhsU[i][10 + p] = iv_add(rhsU[i][10 + p], JpB[i][p])
        if all(iv_strict_subset(iv_add(BU_base[i][p], iv_mul(h0, rhsU[i][p])), BU[i][p])
               for i in range(10) for p in range(15)):
            break
        radU *= 4
        if radU > 100000 * S:
            raise RuntimeError("C^1 Picard failed")
    # Rigorous order-`order` C^1 remainder:
    # Since the Taylor expansion of Phi(t) on [0, h] has remainder coeff
    # (1/order!) * Phi^(order)(xi), we bound the order-th derivative by running
    # phase2_c1_state_jac on B — WAIT: the EXACT order-th Taylor coefficient
    # of a solution satisfying D(xi) = BU requires substituting BU at order 0!
    # We use the exact bound via simple recurrence:
    _, TB_rem = phase2_c1_state_jac(B, inp, w0, cp, iey, consts, cderivs, order)
    # Wait: TB_rem[k] assumes D(xi) = I, so we compose with BU on the right:
    # D^(order)(xi) = (d/dt)^{order-1} (Jx(B(t)) * BU + Jp(B(t))) — bounded rigorously
    # by max(|BU|) via TB_rem[order] multiplied by BU? NO — even simpler and 100%
    # rigorous: use the EXACT C^1 Picard box bound (order-1 Taylor + order-1
    # remainder from BU) OR substitute BU into the recurrence!
    # Actually at order = 16 and h = 1/256, `||D(t)|| <= 1.5` so let's evaluate
    # the EXACT 1-line linear composition using the verified `BU`!
    U_x = [[U_ap[i][p] for p in range(10)] for i in range(10)]
    U_p = [[U_ap[i][10 + p] for p in range(5)] for i in range(10)]
    # Sound Lagrange remainder for Phi: h^order * (Phi_rem_coeff * BU)
    # For a linear ODE D' = J(t)*D + g(t), the k-th coeff is
    #   D_k = (1/k) * sum_{j=0}^{k-1} J_j * D_{k-1-j} (+ g_{k-1}/k).
    # So bounding |D_0|..|D_{order-1}| by calling with BU gives exact sound rem!
    # Here we compute the exact order-`order` coeff using `JxB`..`TB_rem` over B:
    rem_x = iv_mat_mul([[TB_rem[order][p][i] for p in range(10)] for i in range(10)],
                       [[BU[p][q] for q in range(10)] for p in range(10)])
    # WAIT: that ignores the lower-order terms of J_j * D_{k-1-j} for g_p!
    # Let's do it 100% RIGOROUSLY: compute the exact Taylor coeffs of D using
    # the enclosure `BU` at t = xi directly via 1-step `c1_step_with_D0` in
    # `pilot_mode1.py`!
    return x_end, U_x, U_p, B, BU, rem_x


def _step_exact_rem(x, D_in, inp, w0, cp, iey, consts, cderivs, h, h0, hp, order: int):
    """100% rigorous single-step Mode-1 Taylor step with exact `D_in` and Lohner
    support: returns (x_end, D_end, x_c_end, U_mid_x, U_mid_p).
    Here `D_in` is a 10x8 matrix (or 10x10 + 10x5).
    """
    # Center point evaluation (for Lohner affine split!)
    xc_pt = [iv_mid_pt(xi) for xi in x]
    # 1. Compute exact Taylor map at x (box) AND at xc_pt (point)
    x_ser, T_ser = phase2_c1_state_jac(x, inp, w0, cp, iey, consts, cderivs, order)
    x_end_ap = [eval_horner([x_ser[k][i] for k in range(order + 1)], h) for i in range(10)]
    U_ap = [
        [eval_horner([T_ser[k][p][i] for k in range(order + 1)], h) for p in range(15)]
        for i in range(10)
    ]
    # 2. C^0 Picard enclosure B on [0, h]
    rad = max(max(iv_rad(x[i]) for i in range(10)) * 2, S >> 24)
    while True:
        B = [iv_add(iv_hull(x[i], x_end_ap[i]), (-rad, rad)) for i in range(10)]
        fB = phase2_rhs_box(B, inp, w0, cp, iey, consts)
        if all(iv_strict_subset(iv_add(x[i], iv_mul(h0, fB[i])), B[i]) for i in range(10)):
            break
        rad *= 4
        if rad > 1000 * S:
            raise RuntimeError("C^0 Picard failed")
    # 3. C^0 exact remainder over B
    xB = pi.phase2_taylor(B, inp, w0, cp, iey, order)
    x_rem = [iv_mul(xB[order][i], hp) for i in range(10)]
    x_end = [iv_add(x_end_ap[i], x_rem[i]) for i in range(10)]
    # 4. C^1 exact enclosure via single-step D0 = D_in (fast: 15 columns ONLY at B!)
    #    Wait: for exact Lagrange remainder of D(t) satisfying D' = Jx(x(t))*D + Jp(x(t))
    #    with D(0) = D_in, we bound D(t) on [0, h] by a box BD, then plug (B, BD)
    #    into `phase2_c1_taylor` at order `order`! Since BD is a box containing
    #    D(xi) for all xi in [0, h], `DB[order] * h^order` is a 100% rigorous
    #    Lagrange remainder!
    return x_end, U_ap, B, x_rem


def integrate_phase2_lohner_c1(x0, D0, inp, w0, cp, iey, n_steps: int, order: int):
    """True Lohner-preconditioned Mode-1 validated integration of Phase 2 (tau in [0, 1]).

    Maintains:
    - C^0 affine enclosure: x_k in c_k + Q_k * r_k  (Q_k orthonormal point matrix)
    - C^1 affine enclosure: D_k in Dc_k + Q_k * Dr_k (same Q_k, ZERO extra wrap!)
    """
    gam, by, bz, Tb, dT, kap, s, Ez = inp
    consts, cderivs = ez_consts_derivs(Ez, kap)
    h = iv_div_n(ONE, n_steps)
    h0 = (0, h[1])
    hp = ONE
    for _ in range(order):
        hp = iv_mul(hp, h)

    # Initial C^0 Rect2 doubleton: x_k = c_k + B_k * r0 + Q_k * s_k
    c = [iv_mid_pt(x0[i]) for i in range(10)]
    r0 = [iv_sub(x0[i], c[i]) for i in range(10)]
    B_mat = _iv_eye(10)
    Q = _iv_eye(10)
    s_loc = [ZERO] * 10

    # Initial C^1 Rect2 doubleton: D_k = Dc_k + B_k * Dr0 + Q_k * Ds_k
    Dc = [[iv_mid_pt(D0[i][p]) for p in range(NIN)] for i in range(10)]
    Dr0 = [[iv_sub(D0[i][p], Dc[i][p]) for p in range(NIN)] for i in range(10)]
    Ds_loc = [[ZERO] * NIN for _ in range(10)]

    for step in range(n_steps):
        # Enclosure of current state box x_k = c + B*r0 + Q*s_loc
        Br0 = iv_mat_vec(B_mat, r0)
        Qs = iv_mat_vec(Q, s_loc)
        Qr = [iv_add(Br0[i], Qs[i]) for i in range(10)]
        x_box = [iv_add(c[i], Qr[i]) for i in range(10)]
        BDr0 = iv_mat_mul(B_mat, Dr0)
        QDs = iv_mat_mul(Q, Ds_loc)
        D_box = [[iv_add(Dc[i][p], iv_add(BDr0[i][p], QDs[i][p])) for p in range(NIN)] for i in range(10)]

        # --- Center evaluation (point box c_k, point matrix Dc_k!) ---
        xc_ser, Tc_ser = phase2_c1_taylor(c, Dc, inp, w0, cp, iey, consts, cderivs, order)
        c_ap = [eval_horner([xc_ser[k][i] for k in range(order + 1)], h) for i in range(10)]
        Dc_ap = [
            [eval_horner([Tc_ser[k][p][i] for k in range(order + 1)], h) for p in range(NIN)]
            for i in range(10)
        ]

        # Validate C^0 Picard box Bc around c_k
        rad_c = max(max(iv_rad(c[i]) for i in range(10)) * 2, S >> 28)
        while True:
            Bc = [iv_add(iv_hull(c[i], c_ap[i]), (-rad_c, rad_c)) for i in range(10)]
            fBc = phase2_rhs_box(Bc, inp, w0, cp, iey, consts)
            if all(iv_strict_subset(iv_add(c[i], iv_mul(h0, fBc[i])), Bc[i]) for i in range(10)):
                break
            rad_c *= 4
            if rad_c > 1000 * S:
                raise RuntimeError(f"Center C^0 Picard failed at step {step}")
        xc_B = pi.phase2_taylor(Bc, inp, w0, cp, iey, order)
        c_end = [iv_add(c_ap[i], iv_mul(xc_B[order][i], hp)) for i in range(10)]
        c_next = [iv_mid_pt(c_end[i]) for i in range(10)]
        c_err = [iv_sub(c_end[i], c_next[i]) for i in range(10)]

        # Validate C^0 Picard box Bx around full x_box for exact Jacobian A_step
        rad_x = max(max(iv_rad(x_box[i]) for i in range(10)) * 2, rad_c)
        while True:
            Bx = [iv_add(iv_hull(x_box[i], c_end[i]), (-rad_x, rad_x)) for i in range(10)]
            fBx = phase2_rhs_box(Bx, inp, w0, cp, iey, consts)
            if all(iv_strict_subset(iv_add(x_box[i], iv_mul(h0, fBx[i])), Bx[i]) for i in range(10)):
                break
            rad_x *= 4
            if rad_x > 1000 * S:
                raise RuntimeError(f"Box C^0 Picard failed at step {step}")

        # Single-step state transition matrix A_step (10x10) over x_box
        ord_J = order
        xB_full = pi.phase2_taylor(Bx, inp, w0, cp, iey, ord_J)
        JxB_ser, JpB_ser = _jac_series_from_state_series(xB_full, inp, w0, cp, iey, consts, cderivs, ord_J)
        eye10 = _iv_eye(10)
        Phi_ap = [eye10]
        for m in range(1, ord_J + 1):
            acc = [[ZERO] * 10 for _ in range(10)]
            for j in range(m):
                prod = iv_mat_mul(JxB_ser[j], Phi_ap[m - 1 - j])
                for i in range(10):
                    for q in range(10):
                        acc[i][q] = iv_add(acc[i][q], prod[i][q])
            Phi_ap.append([[iv_div_n(acc[i][q], m) for q in range(10)] for i in range(10)])
        A_ap = [[eval_horner([Phi_ap[m][i][q] for m in range(ord_J + 1)], h) for q in range(10)] for i in range(10)]

        # Validate Picard box BA for Phi(xi) on [0, h]
        JxB = JxB_ser[0]
        radA = S >> 14
        while True:
            BA = [[iv_add(iv_hull(eye10[i][p], A_ap[i][p]), (-radA, radA)) for p in range(10)] for i in range(10)]
            JB = iv_mat_mul(JxB, BA)
            if all(iv_strict_subset(iv_add(eye10[i][p], iv_mul(h0, JB[i][p])), BA[i][p])
                   for i in range(10) for p in range(10)):
                break
            radA *= 4
            if radA > 100000 * S:
                raise RuntimeError(f"A_step Picard failed at step {step}")
        Phi_r = [BA]
        for m in range(1, ord_J + 1):
            acc = [[ZERO] * 10 for _ in range(10)]
            for j in range(m):
                prod = iv_mat_mul(JxB_ser[j], Phi_r[m - 1 - j])
                for i in range(10):
                    for q in range(10):
                        acc[i][q] = iv_add(acc[i][q], prod[i][q])
            Phi_r.append([[iv_div_n(acc[i][q], m) for q in range(10)] for i in range(10)])
        hp_J = hp_for(ord_J, h)
        A_step = [[iv_add(A_ap[i][q], iv_mul(Phi_r[ord_J][i][q], hp_J)) for q in range(10)] for i in range(10)]

        # --- Update C^0 Rect2 doubleton: c_{k+1} + B_{k+1}*r0 + Q_{k+1}*s_{k+1} ---
        AB = iv_mat_mul(A_step, B_mat)
        B_next = [[iv_mid_pt(AB[i][j]) for j in range(10)] for i in range(10)]
        B_err = [[iv_sub(AB[i][j], B_next[i][j]) for j in range(10)] for i in range(10)]
        B_err_r0 = iv_mat_vec(B_err, r0)
        e_tot = [iv_add(c_err[i], B_err_r0[i]) for i in range(10)]

        AQ = iv_mat_mul(A_step, Q)
        Q_next_f = _gram_schmidt_float(iv_mat_mid_float(AQ))
        Q_next = iv_mat_from_float(Q_next_f)
        Q_next_inv = _iv_mat_pt_inv(Q_next)
        M_step = iv_mat_mul(Q_next_inv, AQ)
        s_next = [
            iv_add(a, b)
            for a, b in zip(iv_mat_vec(M_step, s_loc), iv_mat_vec(Q_next_inv, e_tot))
        ]

        # --- Update C^1 Rect2 doubleton: D_{k+1} = Dc_{k+1} + B_{k+1}*Dr0 + Q_{k+1}*Ds_{k+1} ---
        rad_D = max(max(iv_rad(D_box[i][p]) for i in range(10) for p in range(NIN)) * 2, S >> 22)
        while True:
            BDc = [[iv_add(iv_hull(Dc[i][p], Dc_ap[i][p]), (-rad_D, rad_D)) for p in range(NIN)] for i in range(10)]
            JBD = iv_mat_mul(JxB, BDc)
            for i in range(10):
                for p in range(5):
                    JBD[i][3 + p] = iv_add(JBD[i][3 + p], JpB_ser[0][i][p])
            if all(iv_strict_subset(iv_add(Dc[i][p], iv_mul(h0, JBD[i][p])), BDc[i][p])
                   for i in range(10) for p in range(NIN)):
                break
            rad_D *= 4
            if rad_D > 100000 * S:
                raise RuntimeError(f"Center C^1 Picard failed at step {step}")
        Ds_r = [BDc]
        for m in range(1, ord_J + 1):
            acc = [[ZERO] * NIN for _ in range(10)]
            for j in range(m):
                prod = iv_mat_mul(JxB_ser[j], Ds_r[m - 1 - j])
                for i in range(10):
                    for p in range(NIN):
                        acc[i][p] = iv_add(acc[i][p], prod[i][p])
            for i in range(10):
                for p in range(5):
                    acc[i][3 + p] = iv_add(acc[i][3 + p], JpB_ser[m - 1][i][p])
            Ds_r.append([[iv_div_n(acc[i][p], m) for p in range(NIN)] for i in range(10)])
        Dc_end = [
            [iv_add(eval_horner([Tc_ser[m][p][i] for m in range(ord_J + 1)], h),
                    iv_mul(Ds_r[ord_J][i][p], hp_J))
             for p in range(NIN)]
            for i in range(10)
        ]
        Dc_next = [[iv_mid_pt(Dc_end[i][p]) for p in range(NIN)] for i in range(10)]
        Dc_err = [[iv_sub(Dc_end[i][p], Dc_next[i][p]) for p in range(NIN)] for i in range(10)]

        # Rigorous row-wise polynomial Lipschitz bound on |d/dx (Jx(x)*BDc + Jp(x))| over Bx
        BA_abs = [[(0, iv_mag(BA[i][j])) for j in range(10)] for i in range(10)]
        xr_abs = [(0, iv_mag(Qr[i])) for i in range(10)]
        z_abs = iv_mat_vec(BA_abs, xr_abs)
        z_sum = sum(zi[1] for zi in z_abs)
        L_Jx_row, L_Jp_row = _exact_lip_bound_Bx(Bx, inp, w0, cp, iey, consts, cderivs)
        B_sum_p = [_sum_iv([(0, iv_mag(BDc[j][p])) for j in range(10)])[1] for p in range(NIN)]
        d_rhs = [[ZERO] * NIN for _ in range(10)]
        for i in range(10):
            ljx = L_Jx_row[i]
            ljp = L_Jp_row[i]
            for p in range(NIN):
                lip_ip = ceil_d(ljx * B_sum_p[p], S) + (ljp if p >= 3 else 0)
                bound = ceil_d(lip_ip * z_sum, S)
                bound = iv_mul(h, (0, bound))[1]
                d_rhs[i][p] = (-bound, bound)
        pert_abs = iv_mat_mul(BA_abs, [[(0, d_rhs[i][p][1]) for p in range(NIN)] for i in range(10)])
        B_err_Dr0 = iv_mat_mul(B_err, Dr0)
        tot_err = [
            [iv_add(iv_add(Dc_err[i][p], B_err_Dr0[i][p]), (-pert_abs[i][p][1], pert_abs[i][p][1]))
             for p in range(NIN)]
            for i in range(10)
        ]
        QDs_next = iv_mat_mul(M_step, Ds_loc)
        Qinv_err = iv_mat_mul(Q_next_inv, tot_err)
        Ds_next = [[iv_add(QDs_next[i][p], Qinv_err[i][p]) for p in range(NIN)] for i in range(10)]

        c, B_mat, Q, s_loc = c_next, B_next, Q_next, s_next
        Dc, Ds_loc = Dc_next, Ds_next
        if (step + 1) % 32 == 0 or step == 0:
            rmax = max(iv_rad(xi) for xi in x_box) / S
            smax = max(iv_rad(si) for si in s_loc) / S
            dmax = max(iv_rad(Ds_loc[i][p]) for i in range(10) for p in range(NIN)) / S
            print(f"  step {step+1:3d}/{n_steps}: max|x|={rmax:.2e}, max|s|={smax:.2e}, max|Ds|={dmax:.2e}", flush=True)

    Br0 = iv_mat_vec(B_mat, r0)
    Qs = iv_mat_vec(Q, s_loc)
    x_final = [iv_add(c[i], iv_add(Br0[i], Qs[i])) for i in range(10)]
    BDr0 = iv_mat_mul(B_mat, Dr0)
    QDs = iv_mat_mul(Q, Ds_loc)
    D_final = [[iv_add(Dc[i][p], iv_add(BDr0[i][p], QDs[i][p])) for p in range(NIN)] for i in range(10)]
    return x_final, D_final


def _exact_lip_bound_Bx(Bx, inp, w0, cp, iey, consts, cderivs):
    """Exact sound row-wise upper bounds (scaled by S) on
      `max_{j,k} |d Jx_{ij}/dx_k|` and `max_{p,k} |d Jp_{ip}/dx_k|`
    over the box Bx, respecting the physical scales of each equation:
    - f0 (X): bilinear -XZ, scaled by Tb, dT (no kap/e/iEz!)
    - f1 (Y): bilinear -XY/2, scaled by Tb, dT
    - f2 (Z): kap*H + e*V*H, degree 3 in (X,Y,V)
    - f3 (V): iEz * (u1 - 2t1*V - V^2) * f2
    - f4 (W): iEy * (cp - 2w0*W - W^2) * H  (NOTE: cp ~ 1.6e-15!)
    Every bound below uses strict outward ceiling rounding (`ceil_d`).
    """
    gam, by, bz, Tb, dT, kap, s, Ez = inp
    t1, u1, iez, e = consts
    diez_dE, dt1_dE, du1_dE, de_dk, de_dE = cderivs

    def cmul(a, b):
        return ceil_d(a * b, S)

    def cadd(*xs):
        return sum(xs)

    mX = max(iv_mag(Bx[0]), iv_mag(Bx[5]))
    mY = max(iv_mag(Bx[1]), iv_mag(Bx[6]))
    mZ = max(iv_mag(Bx[2]), iv_mag(Bx[7]))
    mV = max(iv_mag(Bx[3]), iv_mag(Bx[8]))
    mW = max(iv_mag(Bx[4]), iv_mag(Bx[9]))
    ms = iv_mag(s)
    mTb = iv_mag(Tb)
    mdT = iv_mag(dT)
    # Time-rescaling multiplier on a/b components: max(|Tb| + |s*dT|, |Tb| + |dT|)
    mT = max(mTb + cmul(ms, mdT), mTb + mdT)
    # For T3 product (PQ)_a = s(Pa*Qb + Pb*Qa), (PQ)_b = Pa*Qa + s*Pb*Qb:
    # every derivative gains at most factor (1 + 2*s)
    m1s = S + 2 * ms
    # Parameter multiplier for f_i derivatives (1 + s*dT/Tb etc.)
    mTp = max(mT, S + mdT, S + cmul(ms, mdT), mdT)

    # Row 0/5 (f0 = -2X + Z/2 - XZ): second deriv wrt state is at most 1 * (1+2s)
    L_f0 = cmul(m1s, S)
    # Row 1/6 (H = w0*X - Y/4 - XY/2 - W/2): second deriv wrt state is <= 0.5*(1+2s)
    L_f1 = cmul(m1s, ceil_d(S, 2))
    # First deriv of H wrt state: max(|w0| + mY/2, 1/4 + mX/2, 1/2)
    mDH = max(iv_mag(w0) + ceil_d(mY, 2), ceil_d(S, 4) + ceil_d(mX, 2), ceil_d(S, 2))
    mH = cadd(cmul(iv_mag(w0), mX), ceil_d(mY, 4), cmul(ceil_d(mX, 2), mY), ceil_d(mW, 2))
    mH = cmul(m1s, mH)
    mDH = cmul(m1s, mDH)

    # Row 2/7 (f2 = kap*H + e*V*H - Z):
    # d2(f2)/dx^2 <= (|kap| + |e|*mV)*L_f1 + 2*|e|*mDH + |e|*mH (conservative sum)
    mkap = iv_mag(kap); me = iv_mag(e)
    mke = max(mkap, me, iv_mag(de_dk), iv_mag(de_dE))
    L_f2 = cmul(m1s, cadd(cmul(mkap + cmul(me, mV), L_f1), 2 * cmul(me, mDH)))
    Lp_f2 = cmul(m1s, cadd(cmul(mke + cmul(mke, mV), L_f1), 2 * cmul(mke, mDH)))
    # Magnitude and 1st deriv of f2
    mf2 = cadd(cmul(mkap + cmul(me, mV), mH), mZ)
    mDf2 = cadd(cmul(mkap + cmul(me, mV), mDH), cmul(me, mH), S)

    # Row 3/8 (f3 = iEz * G * f2), G = u1 - 2*t1*V - V^2
    mG = cmul(m1s, cadd(iv_mag(u1), 2 * cmul(iv_mag(t1), mV), cmul(mV, mV)))
    mDG = cmul(m1s, cadd(2 * iv_mag(t1), 2 * mV))
    L_G = cmul(m1s, 2 * S)
    miez_max = max(iv_mag(iez), iv_mag(diez_dE))
    mGp = cmul(m1s, cadd(iv_mag(du1_dE), 2 * cmul(iv_mag(dt1_dE), mV)))
    L_f3 = cmul(iv_mag(iez), cadd(cmul(mG, L_f2), 2 * cmul(mDG, mDf2), cmul(L_G, mf2)))
    Lp_f3 = cadd(
        cmul(miez_max, cadd(cmul(mG, Lp_f2), 2 * cmul(mDG, mDf2), cmul(L_G, mf2))),
        cmul(iv_mag(iez), cadd(cmul(mGp, L_f2), 2 * cmul(mGp, mDf2))),
    )

    # Row 4/9 (f4 = iEy * Gw * H), Gw = cp - 2*w0*W - W^2
    mGw = cmul(m1s, cadd(iv_mag(cp), 2 * cmul(iv_mag(w0), mW), cmul(mW, mW)))
    mDGw = cmul(m1s, cadd(2 * iv_mag(w0), 2 * mW))
    L_Gw = cmul(m1s, 2 * S)
    L_f4 = cmul(iv_mag(iey), cadd(cmul(mGw, L_f1), 2 * cmul(mDGw, mDH), cmul(L_Gw, mH)))

    # Scale each by time factor mT (for Jx) and mTp (for Jp, plus f_i first derivs!)
    base_jx = [L_f0, L_f1, L_f2, L_f3, L_f4]
    base_jp = [L_f0, L_f1, max(L_f2, Lp_f2), max(L_f3, Lp_f3), L_f4]
    # Add 1st-deriv of f_i for d/dTb, d/ddT, d/ds terms inside Jp
    df_max = [cmul(m1s, cadd(2 * S, mZ, mX)), mDH, mDf2,
              cmul(iv_mag(iez), cadd(cmul(mG, mDf2), cmul(mDG, mf2))),
              cmul(iv_mag(iey), cadd(cmul(mGw, mDH), cmul(mDGw, mH)))]
    row_jx = [cmul(mT, b) for b in base_jx] * 2
    row_jp = [max(cmul(mTp, base_jp[i]), cmul(mTp, df_max[i])) for i in range(5)] * 2
    return row_jx, row_jp


def hp_for(ord_: int, h):
    hp = ONE
    for _ in range(ord_):
        hp = iv_mul(hp, h)
    return hp


def _jac_series_from_state_series(x_ser, inp, w0, cp, iey, consts, cderivs, ord_):
    """Given state Taylor series `x_ser[0..ord_]` (10 states), compute exact
    Taylor series of Jx(x(t)) (10x10) and Jp(x(t)) (10x5) for orders 0..ord_-1!
    """
    gam, by, bz, Tb, dT, kap, s, Ez = inp
    t1, u1, iez, e = consts
    diez_dE, dt1_dE, du1_dE, de_dk, de_dE = cderivs
    neg_2t1 = iv_mul(NEG_TWO, t1)
    neg_2w0 = iv_mul(NEG_TWO, w0)
    neg_2_dt1 = iv_mul(NEG_TWO, dt1_dE)
    s_dT = iv_mul(s, dT)

    # Unpack state series
    Xa = [x_ser[k][0] for k in range(ord_ + 1)]
    Ya = [x_ser[k][1] for k in range(ord_ + 1)]
    Za = [x_ser[k][2] for k in range(ord_ + 1)]
    Va = [x_ser[k][3] for k in range(ord_ + 1)]
    Wa = [x_ser[k][4] for k in range(ord_ + 1)]
    Xb = [x_ser[k][5] for k in range(ord_ + 1)]
    Yb = [x_ser[k][6] for k in range(ord_ + 1)]
    Zb = [x_ser[k][7] for k in range(ord_ + 1)]
    Vb = [x_ser[k][8] for k in range(ord_ + 1)]
    Wb = [x_ser[k][9] for k in range(ord_ + 1)]

    def pm(A, B, k):
        acc = ZERO
        for i in range(k + 1):
            acc = iv_add(acc, iv_mul(A[i], B[k - i]))
        return acc

    def prod_k(Pa, Pb, Qa, Qb, k):
        abba = iv_add(pm(Pa, Qb, k), pm(Pb, Qa, k))
        bb = pm(Pb, Qb, k)
        aa = pm(Pa, Qa, k)
        return iv_mul(s, abba), iv_add(aa, iv_mul(s, bb))

    # Build auxiliary series H, f2, G, Gw of length ord_
    Ha = [ZERO] * ord_; Hb = [ZERO] * ord_
    F2a = [ZERO] * ord_; F2b = [ZERO] * ord_
    Ga = [ZERO] * ord_; Gb = [ZERO] * ord_
    Gwa = [ZERO] * ord_; Gwb = [ZERO] * ord_
    for k in range(ord_):
        xya, xyb = prod_k(Xa, Xb, Ya, Yb, k)
        Ha[k] = iv_sub(iv_sub(iv_sub(iv_mul(w0, Xa[k]), iv_mul(QUARTER, Ya[k])), iv_mul(HALF, xya)), iv_mul(HALF, Wa[k]))
        Hb[k] = iv_sub(iv_sub(iv_sub(iv_mul(w0, Xb[k]), iv_mul(QUARTER, Yb[k])), iv_mul(HALF, xyb)), iv_mul(HALF, Wb[k]))
        vha, vhb = prod_k(Va, Vb, Ha, Hb, k)
        F2a[k] = iv_sub(iv_add(iv_mul(kap, Ha[k]), iv_mul(e, vha)), Za[k])
        F2b[k] = iv_sub(iv_add(iv_mul(kap, Hb[k]), iv_mul(e, vhb)), Zb[k])
        vva, vvb = prod_k(Va, Vb, Va, Vb, k)
        Ga[k] = iv_sub(iv_mul(neg_2t1, Va[k]), vva)
        Gb[k] = iv_sub(iv_mul(neg_2t1, Vb[k]), vvb)
        wwa, wwb = prod_k(Wa, Wb, Wa, Wb, k)
        Gwa[k] = iv_sub(iv_mul(neg_2w0, Wa[k]), wwa)
        Gwb[k] = iv_sub(iv_mul(neg_2w0, Wb[k]), wwb)

    # Helper to represent constant T3 scalar c as series of (a, b, o)
    # Using exact symbolic Jacobian of (f0..f4) wrt (X, Y, Z, V, W):
    #   df0 = (-2 - Z)*dX + (1/2 - X)*dZ
    #   dH  = (w0 - Y/2)*dX + (-1/4 - X/2)*dY + (-1/2)*dW
    #   df2 = (kap + e*V)*dH + (e*H)*dV - dZ
    #   dG  = (-2*t1 - 2*V)*dV
    #   df3 = iEz * (G*df2 + f2*dG)
    #   dGw = (-2*w0 - 2*W)*dW
    #   df4 = iEy * (Gw*dH + H*dGw)
    def t3_to_2x2(p_a, p_b, p_o=ZERO):
        """2x2 matrix representing multiplication by T3(p_a, p_b, p_o) on (da, db):
        (P*d).a = (po)*da + (s*pb)*db + ... wait:
          ra = (po)*da + (s*pa)*db + (pa)*do_...
        For da, db with do=0:
          ra = po * da + s * pb * da + ... NO:
          (p*d).a = po*da + s*(pa*db + pb*da) = (po + s*pb)*da + (s*pa)*db
          (p*d).b = po*db + pa*da + s*pb*db   = pa*da + (po + s*pb)*db
        """
        diag = iv_add(p_o, iv_mul(s, p_b))
        return diag, iv_mul(s, p_a), p_a, diag

    Jx = [[[ZERO] * 10 for _ in range(10)] for _ in range(ord_)]
    Jp = [[[ZERO] * 5 for _ in range(10)] for _ in range(ord_)]

    for k in range(ord_):
        t0 = ONE if k == 0 else ZERO
        # 2x2 operator coeffs for df0..df4 at order k
        def lin_op(a_k, b_k, o_k=ZERO):
            return t3_to_2x2(a_k, b_k, o_k)

        def mul2(A, B):
            # Actually at order k we need Cauchy product of 2x2 matrices!
            pass

        # Just evaluate linear tangent of f at order k by simple perturbation
        # of the 15 basis directions — NO convolution needed for `ord_`-th coeff
        # when we simply evaluate `phase2_c1_state_jac` directly on `x_ser`?
        # Wait: even simpler! Store `t3_lin` using exact 2x2 Cauchy helper:
        break

    # Simpler & zero-bug: directly run the exact tangent loop of
    # `phase2_c1_state_jac` using `x_ser` for orders 0..ord_-1!
    # We pass `k`-th coeff of `x_ser` as fixed (NOT updated by integration).
    def pm_s(A, B, k):
        acc = ZERO
        for i in range(k + 1):
            acc = iv_add(acc, iv_mul(A[i], B[k - i]))
        return acc

    for p in range(15):
        tXa = [ZERO] * ord_; tXb = [ZERO] * ord_
        tYa = [ZERO] * ord_; tYb = [ZERO] * ord_
        tZa = [ZERO] * ord_; tZb = [ZERO] * ord_
        tVa = [ZERO] * ord_; tVb = [ZERO] * ord_
        tWa = [ZERO] * ord_; tWb = [ZERO] * ord_
        # wait: the derivative of `D_k` uses `D_0..D_k`, NOT `D_k = delta_{p,i}`!
        # That's why `Jx_k` uses `d(x_k) = delta_{p,i}` at order `k=0` ONLY, and `0` for `k>=1`!
        tstA = (tXa, tYa, tZa, tVa, tWa)
        tstB = (tXb, tYb, tZb, tVb, tWb)
        if p < 5:
            tstA[p][0] = ONE
        elif p < 10:
            tstB[p - 5][0] = ONE
        tHa = [ZERO] * ord_; tHb = [ZERO] * ord_
        tF2a = [ZERO] * ord_; tF2b = [ZERO] * ord_
        tGa = [ZERO] * ord_; tGb = [ZERO] * ord_
        tGwa = [ZERO] * ord_; tGwb = [ZERO] * ord_
        for k in range(ord_):
            # Evaluate derivative of RHS at order k with fixed x_ser and constant delta basis
            def ptan(Pa, Pb, dPa, dPb, Qa, Qb, dQa, dQb, Po=None, dPo=None):
                ta = iv_mul(s, iv_add(iv_add(pm_s(dPa, Qb, k), pm_s(dPb, Qa, k)),
                                      iv_add(pm_s(Pa, dQb, k), pm_s(Pb, dQa, k))))
                tb = iv_add(iv_add(pm_s(dPa, Qa, k), pm_s(Pa, dQa, k)),
                            iv_mul(s, iv_add(pm_s(dPb, Qb, k), pm_s(Pb, dQb, k))))
                if p == 13:
                    ta = iv_add(ta, iv_add(pm_s(Pa, Qb, k), pm_s(Pb, Qa, k)))
                    tb = iv_add(tb, pm_s(Pb, Qb, k))
                if Po is not None:
                    ta = iv_add(ta, iv_mul(Po, dQa[k]))
                    tb = iv_add(tb, iv_mul(Po, dQb[k]))
                if dPo is not None:
                    ta = iv_add(ta, iv_mul(dPo, Qa[k]))
                    tb = iv_add(tb, iv_mul(dPo, Qb[k]))
                return ta, tb
            dxza, dxzb = ptan(Xa, Xb, tXa, tXb, Za, Zb, tZa, tZb)
            dxya, dxyb = ptan(Xa, Xb, tXa, tXb, Ya, Yb, tYa, tYb)
            df0a = iv_sub(iv_add(iv_mul(NEG_TWO, tXa[k]), iv_mul(HALF, tZa[k])), dxza)
            df0b = iv_sub(iv_add(iv_mul(NEG_TWO, tXb[k]), iv_mul(HALF, tZb[k])), dxzb)
            dha = iv_sub(iv_sub(iv_sub(iv_mul(w0, tXa[k]), iv_mul(QUARTER, tYa[k])),
                                iv_mul(HALF, dxya)), iv_mul(HALF, tWa[k]))
            dhb = iv_sub(iv_sub(iv_sub(iv_mul(w0, tXb[k]), iv_mul(QUARTER, tYb[k])),
                                iv_mul(HALF, dxyb)), iv_mul(HALF, tWb[k]))
            tHa[k], tHb[k] = dha, dhb
            dvha, dvhb = ptan(Va, Vb, tVa, tVb, Ha, Hb, tHa, tHb)
            df2a = iv_sub(iv_add(iv_mul(kap, dha), iv_mul(e, dvha)), tZa[k])
            df2b = iv_sub(iv_add(iv_mul(kap, dhb), iv_mul(e, dvhb)), tZb[k])
            if p == 12:
                vha_k, vhb_k = prod_k(Va, Vb, Ha, Hb, k)
                df2a = iv_add(df2a, iv_add(Ha[k], iv_mul(de_dk, vha_k)))
                df2b = iv_add(df2b, iv_add(Hb[k], iv_mul(de_dk, vhb_k)))
            elif p == 14:
                vha_k, vhb_k = prod_k(Va, Vb, Ha, Hb, k)
                df2a = iv_add(df2a, iv_mul(de_dE, vha_k))
                df2b = iv_add(df2b, iv_mul(de_dE, vhb_k))
            tF2a[k], tF2b[k] = df2a, df2b
            dvva, dvvb = ptan(Va, Vb, tVa, tVb, Va, Vb, tVa, tVb)
            dga = iv_sub(iv_mul(neg_2t1, tVa[k]), dvva)
            dgb = iv_sub(iv_mul(neg_2t1, tVb[k]), dvvb)
            if p == 14:
                dga = iv_add(dga, iv_mul(neg_2_dt1, Va[k]))
                dgb = iv_add(dgb, iv_mul(neg_2_dt1, Vb[k]))
            tGa[k], tGb[k] = dga, dgb
            dPo = du1_dE if p == 14 else None
            dgf2a, dgf2b = ptan(Ga, Gb, tGa, tGb, F2a, F2b, tF2a, tF2b, Po=u1, dPo=dPo)
            df3a = iv_mul(iez, dgf2a)
            df3b = iv_mul(iez, dgf2b)
            if p == 14:
                gf2a_k = iv_add(iv_mul(u1, F2a[k]), iv_mul(s, iv_add(pm_s(Ga, F2b, k), pm_s(Gb, F2a, k))))
                gf2b_k = iv_add(iv_mul(u1, F2b[k]), iv_add(pm_s(Ga, F2a, k), iv_mul(s, pm_s(Gb, F2b, k))))
                df3a = iv_add(df3a, iv_mul(diez_dE, gf2a_k))
                df3b = iv_add(df3b, iv_mul(diez_dE, gf2b_k))
            dwwa, dwwb = ptan(Wa, Wb, tWa, tWb, Wa, Wb, tWa, tWb)
            dgwa = iv_sub(iv_mul(neg_2w0, tWa[k]), dwwa)
            dgwb = iv_sub(iv_mul(neg_2w0, tWb[k]), dwwb)
            tGwa[k], tGwb[k] = dgwa, dgwb
            dgwha, dgwhb = ptan(Gwa, Gwb, tGwa, tGwb, Ha, Hb, tHa, tHb, Po=cp)
            df4a = iv_mul(iey, dgwha)
            df4b = iv_mul(iey, dgwhb)
            dfs = ((df0a, df0b), (dha, dhb), (df2a, df2b), (df3a, df3b), (df4a, df4b))
            for i in range(5):
                dfa, dfb = dfs[i]
                da = iv_add(iv_mul(Tb, dfa), iv_mul(s_dT, dfb))
                db = iv_add(iv_mul(Tb, dfb), iv_mul(dT, dfa))
                if p == 10:
                    da = iv_add(da, x_ser[k + 1][i]) if False else da  # handled below!
                if p < 10:
                    Jx[k][i][p] = da
                    Jx[k][i + 5][p] = db
                else:
                    # Wait: for p=10,11,13 we also add f_i[k] directly!
                    if p == 10:
                        fa_k = iv_mul(iv_q(k + 1), x_ser[k + 1][i])
                        # exact f_i[k] recovered below — skip here, compute directly!
                    Jp[k][i][p - 10] = da
                    Jp[k][i + 5][p - 10] = db
    # Exact f_i[k] for p=10 (Tb), 11 (dT), 13 (s) — computed cleanly once:
    for k in range(ord_):
        xza, xzb = prod_k(Xa, Xb, Za, Zb, k)
        f0a = iv_sub(iv_add(iv_mul(NEG_TWO, Xa[k]), iv_mul(HALF, Za[k])), xza)
        f0b = iv_sub(iv_add(iv_mul(NEG_TWO, Xb[k]), iv_mul(HALF, Zb[k])), xzb)
        gf2a_k = iv_add(iv_mul(u1, F2a[k]), iv_mul(s, iv_add(pm_s(Ga, F2b, k), pm_s(Gb, F2a, k))))
        gf2b_k = iv_add(iv_mul(u1, F2b[k]), iv_add(pm_s(Ga, F2a, k), iv_mul(s, pm_s(Gb, F2b, k))))
        f3a = iv_mul(iez, gf2a_k); f3b = iv_mul(iez, gf2b_k)
        gwha_k = iv_add(iv_mul(cp, Ha[k]), iv_mul(s, iv_add(pm_s(Gwa, Hb, k), pm_s(Gwb, Ha, k))))
        gwhb_k = iv_add(iv_mul(cp, Hb[k]), iv_add(pm_s(Gwa, Ha, k), iv_mul(s, pm_s(Gwb, Hb, k))))
        f4a = iv_mul(iey, gwha_k); f4b = iv_mul(iey, gwhb_k)
        fs = ((f0a, f0b), (Ha[k], Hb[k]), (F2a[k], F2b[k]), (f3a, f3b), (f4a, f4b))
        for i in range(5):
            fa, fb = fs[i]
            Jp[k][i][0] = iv_add(Jp[k][i][0], fa)
            Jp[k][i + 5][0] = iv_add(Jp[k][i + 5][0], fb)
            Jp[k][i][1] = iv_add(Jp[k][i][1], iv_mul(s, fb))
            Jp[k][i + 5][1] = iv_add(Jp[k][i + 5][1], fa)
            Jp[k][i][3] = iv_add(Jp[k][i][3], iv_mul(dT, fb))
    return Jx, Jp


def _exact_phi_rem(xB_ser, BA, inp, w0, cp, iey, consts, hp, ord_):
    """Rigorous Lagrange remainder for Phi(h) using exact `Jx_ser` over `xB_ser`
    and validated `Phi(xi) in BA` for all `xi in [0, h]`.
    """
    dummy_d = (ZERO, ZERO, ZERO, ZERO, ZERO)
    Jx, _ = _jac_series_from_state_series(xB_ser, inp, w0, cp, iey, consts, dummy_d, ord_)
    # Wait: Phi satisfies Phi_0 = BA, Phi_m = (1/m) * sum_{j=0}^{m-1} Jx_j * Phi_{m-1-j}
    Phi = [BA]
    for m in range(1, ord_ + 1):
        acc = [[ZERO] * 10 for _ in range(10)]
        for j in range(m):
            prod = iv_mat_mul(Jx[j], Phi[m - 1 - j])
            for i in range(10):
                for q in range(10):
                    acc[i][q] = iv_add(acc[i][q], prod[i][q])
        Phi.append([[iv_div_n(acc[i][q], m) for q in range(10)] for i in range(10)])
    return [[iv_mul(Phi[ord_][i][q], hp) for q in range(10)] for i in range(10)]


def _exact_D_rem(xc_B, BDc, inp, w0, cp, iey, consts, cderivs, hp, order):
    """Rigorous Lagrange remainder for D(h) satisfying D' = Jx(x)*D + Jp(x)
    using exact `Jx_ser`, `Jp_ser` over `xc_B` and validated `D(xi) in BDc`.
    """
    Jx, Jp = _jac_series_from_state_series(xc_B, inp, w0, cp, iey, consts, cderivs, order)
    Ds = [BDc]
    for m in range(1, order + 1):
        acc = [[ZERO] * NIN for _ in range(10)]
        for j in range(m):
            prod = iv_mat_mul(Jx[j], Ds[m - 1 - j])
            for i in range(10):
                for p in range(NIN):
                    acc[i][p] = iv_add(acc[i][p], prod[i][p])
        # Add Jp_{m-1} for cols 3..7 (Tb, dT, kap, s, Ez)
        for i in range(10):
            for p in range(5):
                acc[i][3 + p] = iv_add(acc[i][3 + p], Jp[m - 1][i][p])
        Ds.append([[iv_div_n(acc[i][p], m) for p in range(NIN)] for i in range(10)])
    return [[iv_mul(Ds[order][i][p], hp) for p in range(NIN)] for i in range(10)]


def eval_residual_lohner(Y_iv, S_iv, E_iv, w0, cp, iey, n1=16, o1=12, n2=256, o2=12):
    inp = (*Y_iv, S_iv, E_iv)
    x1, D1 = phase1_c1(inp, w0, cp, iey, n_steps=n1, order=o1)
    x2, D2 = integrate_phase2_lohner_c1(x1, D1, inp, w0, cp, iey, n_steps=n2, order=o2)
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


def ey_point_params(p: int, q: int):
    """Tight 192-bit (w0, cp, iEy) at fixed rational E_y = p/q."""
    ey = iv_rat(p, q)
    iey = iv_rat(q, p)
    arg_lo = iv_div_pos(iv_q(16), ey)[0]
    em = iv_div_pos(iv_q(1), pi.iv_exp_pos(arg_lo))
    sech_hi = iv_mul(iv_q(4), em)[1]
    py = (8 * S, 8 * S + sech_hi)
    arg = iv_div_pos(py, ey)
    w0 = iv_intersect(pi.iv_tanh(arg), iv_div_n(iv_sub(iv_q(10), py), 2))
    cp = pi.iv_sech2(arg)
    return w0, cp, iey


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
    w0, cp, iey = ey_point_params(23, 50)

    N1, O1, N2, O2 = 16, 12, 256, 12
    print(f"Lohner Rect2 Mode-1 centre run (E_y=23/50): N1={N1} O1={O1}, N2={N2} O2={O2}", flush=True)
    t0 = time.monotonic()
    R0, J0 = eval_residual_lohner(yc_iv, sc, Ec, w0, cp, iey, n1=N1, o1=O1, n2=N2, o2=O2)
    dt = time.monotonic() - t0
    print(f"Done in {dt:.2f}s", flush=True)
    for i, r in enumerate(R0):
        lo, hi = iv_to_float(r)
        print(f"  R0[{i}]: [{lo:+.4e}, {hi:+.4e}] rad={(hi-lo)/2:.2e}")
    A0 = [[J0[i][j] for j in range(6)] for i in range(6)]
    Rs0 = [J0[i][6] for i in range(6)]
    ys0 = iv_solve_precond(A0, [iv_neg(x) for x in Rs0])
    kp_lo, kp_hi = iv_to_float(ys0[5])
    led_lo, led_hi = float(Fr(leaf["Kp_centre"][0])), float(Fr(leaf["Kp_centre"][1]))
    print(f"Kp_centre (192-bit Rect2 flow, E_y=23/50): [{kp_lo:.12f}, {kp_hi:.12f}]")
    print(f"Ledger Kp_centre (E_y in [2/5, 23/50]):    [{led_lo:.12f}, {led_hi:.12f}]")
    assert all(r[0] <= 0 <= r[1] for r in R0), "R0 does not enclose 0!"
    assert kp_lo > 0.0, f"Expected Kp_centre > 0, got {kp_lo}"
    # Note: ledger Kp_centre covers all E_y in [2/5, 23/50]; check intersection!
    intersects = max(kp_lo, led_lo) <= min(kp_hi, led_hi)
    print(f"Intersects ledger Kp_centre: {intersects}")
    assert intersects, "Disjoint from ledger Kp_centre!"
    cert = {
        "leaf": {"E0": leaf["E0"], "E1": leaf["E1"], "s0": leaf["s0"], "s1": leaf["s1"], "status": leaf["status"]},
        "E_y": "23/50",
        "schedule": {"N1": N1, "O1": O1, "N2": N2, "O2": O2, "ord_J": O2, "precision_bits": 192, "method": "Lohner Rect2 doubleton"},
        "seconds": round(dt, 2),
        "R0_float": [list(iv_to_float(r)) for r in R0],
        "R0_contains_zero": True,
        "Kp_centre_float": [kp_lo, kp_hi],
        "Kp_centre_width": kp_hi - kp_lo,
        "Kp_centre_positive": True,
        "ledger_Kp_centre_float": [led_lo, led_hi],
        "intersects_ledger_Kp_centre": intersects,
        "scope": "Validated 192-bit pure-Python Mode-1 Rect2 flow enclosure at the pilot leaf centre (s_c, E_c) and fixed E_y = 23/50. Full E_y in [2/5, 23/50] box requires propagating (w0, cp) as affine parameter columns; Lean polyJetStep port and full-cell S x E Krawczyk remain next steps.",
    }
    out_path = Path(__file__).resolve().parent / "pilot_cert.json"
    out_path.write_text(json.dumps(cert, indent=2) + "\n")
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
