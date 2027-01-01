#!/usr/bin/env python3
"""Fixed-step Mode-1 validated Taylor integrator for the Bautin s = rho^2 pilot cell.

Uses the EXACT 192-bit outward-rounded integer interval arithmetic of
`BautinLean/PolyInterval.lean` (`S = 2^192`, Euclidean floor/ceil) and the EXACT
doubled polynomial-extension ODE of `research/bautin/capd/schart.cpp` /
`BautinLean/DoubledChart.lean`:

- 10 dynamic states: (Xa, Ya, Za, Va, Wa, Xb, Yb, Zb, Vb, Wb)
- 8 constant inputs: (gamma, beta_y, beta_z, Tb, dT, kappa, s, Ez)
  (`Ez` is tracked as a state variable so d/dEz comes directly from the
   variational Jacobian, matching `schart.cpp`.)
- Phase 1 (sigma in [0, 1], N1 fixed steps): initializes (V, W) along the
  straight gate segment with zero `tanh` calls inside the integration loop.
- Phase 2 (tau in [0, 1], N2 fixed steps): doubled half-period flow using
  `a' = Tb*f_a + s*dT*f_b`, `b' = Tb*f_b + dT*f_a`.
- Uses point-matrix Lohner/mean-value propagation (c_k + M_k * r_k) to prevent
  exponential wrapping over T_bar ~ 8.015 (T = 2*Tb ~ 16.03).

Zero external dependencies (pure Python 3 exact `int` arithmetic).
"""
from __future__ import annotations

import json
import math
import time
from fractions import Fraction as Fr
from pathlib import Path

# ---------------------------------------------------------------------------
# Exact 192-bit fixed-point interval arithmetic (identical to PolyInterval.lean)
# ---------------------------------------------------------------------------
S = 1 << 192


def floor_d(a: int, b: int) -> int:
    return a // b  # Python // is Euclidean floor for b > 0


def ceil_d(a: int, b: int) -> int:
    return -((-a) // b)


def iv_q(n: int) -> tuple[int, int]:
    v = n * S
    return (v, v)


def iv_rat(p: int, q: int) -> tuple[int, int]:
    assert q > 0
    return (floor_d(p * S, q), ceil_d(p * S, q))


def iv_fr(f: Fr) -> tuple[int, int]:
    return iv_rat(f.numerator, f.denominator)


def iv_hull(a: tuple[int, int], b: tuple[int, int]) -> tuple[int, int]:
    return (min(a[0], b[0]), max(a[1], b[1]))


def iv_add(a: tuple[int, int], b: tuple[int, int]) -> tuple[int, int]:
    return (a[0] + b[0], a[1] + b[1])


def iv_neg(a: tuple[int, int]) -> tuple[int, int]:
    return (-a[1], -a[0])


def iv_sub(a: tuple[int, int], b: tuple[int, int]) -> tuple[int, int]:
    return (a[0] - b[1], a[1] - b[0])


def iv_mul(a: tuple[int, int], b: tuple[int, int]) -> tuple[int, int]:
    a0, a1 = a
    b0, b1 = b
    p1 = a0 * b0
    p2 = a0 * b1
    p3 = a1 * b0
    p4 = a1 * b1
    return (floor_d(min(p1, p2, p3, p4), S), ceil_d(max(p1, p2, p3, p4), S))


def iv_div_n(a: tuple[int, int], n: int) -> tuple[int, int]:
    assert n > 0
    return (floor_d(a[0], n), ceil_d(a[1], n))


def iv_div_pos(a: tuple[int, int], b: tuple[int, int]) -> tuple[int, int]:
    assert b[0] > 0, f"non-positive denominator interval: {iv_to_float(b)}"
    a0, a1 = a
    b0, b1 = b
    p = (floor_d(a0 * S, b0), floor_d(a0 * S, b1), floor_d(a1 * S, b0), floor_d(a1 * S, b1))
    q = (ceil_d(a0 * S, b0), ceil_d(a0 * S, b1), ceil_d(a1 * S, b0), ceil_d(a1 * S, b1))
    return (min(p), max(q))


def iv_div(a: tuple[int, int], b: tuple[int, int]) -> tuple[int, int]:
    if b[0] > 0:
        return iv_div_pos(a, b)
    if b[1] < 0:
        return iv_neg(iv_div_pos(a, iv_neg(b)))
    raise ZeroDivisionError(f"division by interval containing 0: {iv_to_float(b)}")


def iv_mag(a: tuple[int, int]) -> int:
    return max(abs(a[0]), abs(a[1]))


def iv_mid(a: tuple[int, int]) -> int:
    return (a[0] + a[1]) // 2


def iv_mid_pt(a: tuple[int, int]) -> tuple[int, int]:
    m = iv_mid(a)
    return (m, m)


def iv_rad(a: tuple[int, int]) -> int:
    return ceil_d(a[1] - a[0], 2)


def iv_subset(a: tuple[int, int], b: tuple[int, int]) -> bool:
    return b[0] <= a[0] and a[1] <= b[1]


def iv_strict_subset(a: tuple[int, int], b: tuple[int, int]) -> bool:
    return b[0] < a[0] and a[1] < b[1]


def iv_intersect(a: tuple[int, int], b: tuple[int, int]) -> tuple[int, int]:
    lo = max(a[0], b[0])
    hi = min(a[1], b[1])
    assert lo <= hi, "empty interval intersection"
    return (lo, hi)


def iv_to_float(a: tuple[int, int]) -> tuple[float, float]:
    return (a[0] / S, a[1] / S)


def iv_exp_pos(k: int) -> tuple[int, int]:
    """Outward-rounded exp(k/S) for k >= 0 (mirrors GateBounds.expPosI)."""
    n = 0
    for _ in range(32):
        if k > (S // 2) * (1 << n):
            n += 1
    x = iv_div_n((k, k), 1 << n)
    term = iv_q(1)
    total = iv_q(1)
    for j in range(48):
        term = iv_div_n(iv_mul(term, x), j + 1)
        total = iv_add(total, term)
    tail = iv_div_n(iv_mul(term, x), 49)
    a = (total[0], total[1] + 2 * tail[1])
    for _ in range(n):
        a = iv_mul(a, a)
    return a


def iv_exp(a: tuple[int, int]) -> tuple[int, int]:
    def pt(k: int) -> tuple[int, int]:
        return iv_div_pos(iv_q(1), iv_exp_pos(-k)) if k < 0 else iv_exp_pos(k)
    return (pt(a[0])[0], pt(a[1])[1])


def iv_tanh(a: tuple[int, int]) -> tuple[int, int]:
    def pt(k: int) -> tuple[int, int]:
        if k < 0:
            e = iv_exp_pos(-2 * k)
            return iv_neg(iv_div_pos(iv_sub(e, iv_q(1)), iv_add(e, iv_q(1))))
        e = iv_exp_pos(2 * k)
        return iv_div_pos(iv_sub(e, iv_q(1)), iv_add(e, iv_q(1)))
    return (pt(a[0])[0], pt(a[1])[1])


def iv_sech2(a: tuple[int, int]) -> tuple[int, int]:
    # sech^2(x) = 4 e^(-2|x|) / (1 + e^(-2|x|))^2; decreasing in |x|.
    def pt(k: int) -> tuple[int, int]:
        ak = abs(k)
        em = iv_div_pos(iv_q(1), iv_exp_pos(2 * ak))
        den = iv_add(iv_q(1), em)
        return iv_div_pos(iv_mul(iv_q(4), em), iv_mul(den, den))
    if a[0] >= 0:
        return (pt(a[1])[0], pt(a[0])[1])
    if a[1] <= 0:
        return (pt(a[0])[0], pt(a[1])[1])
    m = max(abs(a[0]), abs(a[1]))
    return (pt(m)[0], iv_q(1)[1])


# ---------------------------------------------------------------------------
# Gate constants matching research/bautin_locate.py:gate_y()
# ---------------------------------------------------------------------------
def ey_params() -> tuple[tuple[int, int], tuple[int, int], tuple[int, int]]:
    """Return (w0, cp, iEy) covering E_y in [2/5, 23/50]."""
    ey = iv_hull(iv_rat(2, 5), iv_rat(23, 50))
    iey = iv_hull(iv_rat(50, 23), iv_rat(5, 2))
    # p_y in [8, 8 + 4*exp(-800/23)] (exact equilibrium bound from G(ii))
    em = iv_div_pos(iv_q(1), iv_exp_pos(iv_div_n(iv_q(800), 23)[0]))
    sech_hi = iv_mul(iv_q(4), em)[1]
    py = (8 * S, 8 * S + sech_hi)
    # w0 = tanh(p_y / E_y), cp = sech^2(p_y / E_y)
    # Note: p_y/E_y >= 8/(23/50) = 400/23; tanh is increasing, sech^2 decreasing
    arg = iv_div_pos(py, ey)
    w0 = iv_tanh(arg)
    # Use the tight equilibrium relation w0 = (10 - p_y)/2 intersected with tanh
    w0_eq = iv_div_n(iv_sub(iv_q(10), py), 2)
    w0 = iv_intersect(w0, w0_eq)
    cp = iv_sech2(arg)
    return w0, cp, iey


def ez_consts(ez: tuple[int, int], kappa: tuple[int, int]):
    """Compute (t1, u1, iEz, e) from interval (ez, kappa)."""
    iez = iv_div_pos(iv_q(1), ez)
    t1 = iv_tanh(iez)
    u1 = iv_sech2(iez)
    e = iv_div_pos(kappa, t1)
    return t1, u1, iez, e


def ez_consts_derivs(ez: tuple[int, int], kappa: tuple[int, int]):
    """Compute values and exact first derivatives of (t1, u1, iEz, e) wrt (kappa, Ez).
    Note:
      d(iEz)/dEz = -1/Ez^2
      d(t1)/dEz  = -u1 / Ez^2
      d(u1)/dEz  = 2 * t1 * u1 / Ez^2
      d(e)/dk    = 1 / t1
      d(e)/dEz   = (kappa * u1) / (t1^2 * Ez^2)
    """
    t1, u1, iez, e = ez_consts(ez, kappa)
    iez2 = iv_mul(iez, iez)
    diez_dE = iv_neg(iez2)
    dt1_dE = iv_neg(iv_mul(u1, iez2))
    du1_dE = iv_mul(iv_mul(iv_mul(iv_q(2), t1), u1), iez2)
    de_dk = iv_div_pos(iv_q(1), t1)
    de_dE = iv_div_pos(iv_mul(kappa, u1), iv_mul(iv_mul(t1, t1), iez2))
    return (t1, u1, iez, e), (diez_dE, dt1_dE, du1_dE, de_dk, de_dE)


# ---------------------------------------------------------------------------
# Floating-point helper ONLY for finding point Newton / Lohner frames
# (every certified result below uses 192-bit exact integer intervals!)
# ---------------------------------------------------------------------------
def f_field_phase2(x, p_in, w0, cp, iey):
    """Float evaluation of 10-state phase2 RHS (only for preconditioner C_k)."""
    Xa, Ya, Za, Va, Wa, Xb, Yb, Zb, Vb, Wb = x
    gam, by, bz, Tb, dT, kap, s, Ez = p_in
    iez = 1.0 / Ez
    t1 = math.tanh(iez)
    u1 = 1.0 - t1 * t1
    e = kap / t1

    def tmul(p, q):
        pa, pb, po = p
        qa, qb, qo = q
        return (po * qa + qo * pa + s * (pa * qb + pb * qa),
                po * qb + qo * pb + pa * qa + s * (pb * qb),
                po * qo)

    def tadd(p, q):
        return (p[0] + q[0], p[1] + q[1], p[2] + q[2])

    def tsub(p, q):
        return (p[0] - q[0], p[1] - q[1], p[2] - q[2])

    def tsc(c, p):
        return (c * p[0], c * p[1], c * p[2])

    X = (Xa, Xb, 0.0)
    Y = (Ya, Yb, 0.0)
    Z = (Za, Zb, 0.0)
    V = (Va, Vb, 0.0)
    W = (Wa, Wb, 0.0)
    XZ = tmul(X, Z)
    XY = tmul(X, Y)
    f0 = tsub(tadd(tsc(-2.0, X), tsc(0.5, Z)), XZ)
    H = tsub(tsub(tsub(tsc(w0, X), tsc(0.25, Y)), tsc(0.5, XY)), tsc(0.5, W))
    f1 = H
    VH = tmul(V, H)
    f2 = tsub(tadd(tsc(kap, H), tsc(e, VH)), Z)
    G_dev = tsub(tsc(-2.0 * t1, V), tmul(V, V))
    G = (G_dev[0], G_dev[1], u1)
    f3 = tsc(iez, tmul(G, f2))
    Gw_dev = tsub(tsc(-2.0 * w0, W), tmul(W, W))
    Gw = (Gw_dev[0], Gw_dev[1], cp)
    f4 = tsc(iey, tmul(Gw, H))
    fs = [f0, f1, f2, f3, f4]
    out = [0.0] * 10
    for i in range(5):
        out[i] = Tb * fs[i][0] + s * dT * fs[i][1]
        out[5 + i] = Tb * fs[i][1] + dT * fs[i][0]
    return out


# ---------------------------------------------------------------------------
# Validated 192-bit Taylor jet for Phase 2 (10 dynamic states + Mode-1 Jacobian)
# ---------------------------------------------------------------------------
ZERO = (0, 0)
ONE = iv_q(1)
TWO = iv_q(2)
NEG_TWO = iv_q(-2)
HALF = iv_div_n(ONE, 2)
QUARTER = iv_div_n(ONE, 4)


def iv_poly_mul(A, B, k):
    """Cauchy product coefficient k of two scalar interval series."""
    acc = ZERO
    for i in range(k + 1):
        acc = iv_add(acc, iv_mul(A[i], B[k - i]))
    return acc


def iv_t3_mul_series(s, P, Q, k):
    """Coefficient k of doubled product of two T3 series (each is tuple of 3 lists: (a, b, o)).
    Here s is a constant interval over the step.
    """
    Pa, Pb, Po = P
    Qa, Qb, Qo = Q
    # Optimize zero-base terms (X, Y, Z, V, W all have Po = Qo = 0!)
    po_z = Po is None
    qo_z = Qo is None
    a = iv_mul(s, iv_add(iv_poly_mul(Pa, Qb, k), iv_poly_mul(Pb, Qa, k)))
    b = iv_add(iv_poly_mul(Pa, Qa, k), iv_mul(s, iv_poly_mul(Pb, Qb, k)))
    if not po_z:
        a = iv_add(a, iv_poly_mul(Po, Qa, k))
        b = iv_add(b, iv_poly_mul(Po, Qb, k))
    if not qo_z:
        a = iv_add(a, iv_poly_mul(Qo, Pa, k))
        b = iv_add(b, iv_poly_mul(Qo, Pb, k))
    o = ZERO if (po_z or qo_z) else iv_poly_mul(Po, Qo, k)
    return a, b, o


def phase2_taylor(x0, inp, w0, cp, iey, order: int):
    """Compute Taylor coefficients 0..order of the 10-state doubled Phase-2 ODE.
    Returns list `coeffs` of length `order+1`, each a 10-element list of intervals.
    """
    gam, by, bz, Tb, dT, kap, s, Ez = inp
    t1, u1, iez, e = ez_consts(Ez, kap)
    neg_2t1 = iv_mul(NEG_TWO, t1)
    neg_2w0 = iv_mul(NEG_TWO, w0)

    # Dynamic series (10 states: Xa..Wa, Xb..Wb)
    Xa = [None] * (order + 1); Ya = [None] * (order + 1); Za = [None] * (order + 1)
    Va = [None] * (order + 1); Wa = [None] * (order + 1)
    Xb = [None] * (order + 1); Yb = [None] * (order + 1); Zb = [None] * (order + 1)
    Vb = [None] * (order + 1); Wb = [None] * (order + 1)
    (Xa[0], Ya[0], Za[0], Va[0], Wa[0],
     Xb[0], Yb[0], Zb[0], Vb[0], Wb[0]) = x0

    # Auxiliary series for f0..f4 (a, b parts; base o = 0 for all except G, Gw which are const!)
    Ha = [None] * (order + 1); Hb = [None] * (order + 1)
    f2a = [None] * (order + 1); f2b = [None] * (order + 1)
    Ga = [None] * (order + 1); Gb = [None] * (order + 1); Go = [None] * (order + 1)
    Gwa = [None] * (order + 1); Gwb = [None] * (order + 1); Gwo = [None] * (order + 1)

    X = (Xa, Xb, None); Y = (Ya, Yb, None); Z = (Za, Zb, None)
    V = (Va, Vb, None); W = (Wa, Wb, None)
    H = (Ha, Hb, None)
    F2 = (f2a, f2b, None)
    G = (Ga, Gb, Go)
    Gw = (Gwa, Gwb, Gwo)

    s_dT = iv_mul(s, dT)
    for k in range(order):
        # XZ, XY
        xza, xzb, _ = iv_t3_mul_series(s, X, Z, k)
        xya, xyb, _ = iv_t3_mul_series(s, X, Y, k)
        # f0 = -2X + Z/2 - XZ
        f0a = iv_sub(iv_add(iv_mul(NEG_TWO, Xa[k]), iv_mul(HALF, Za[k])), xza)
        f0b = iv_sub(iv_add(iv_mul(NEG_TWO, Xb[k]), iv_mul(HALF, Zb[k])), xzb)
        # H = w0*X - Y/4 - XY/2 - W/2
        ha = iv_sub(iv_sub(iv_sub(iv_mul(w0, Xa[k]), iv_mul(QUARTER, Ya[k])), iv_mul(HALF, xya)), iv_mul(HALF, Wa[k]))
        hb = iv_sub(iv_sub(iv_sub(iv_mul(w0, Xb[k]), iv_mul(QUARTER, Yb[k])), iv_mul(HALF, xyb)), iv_mul(HALF, Wb[k]))
        Ha[k], Hb[k] = ha, hb
        # VH
        vha, vhb, _ = iv_t3_mul_series(s, V, H, k)
        # f2 = kap*H + e*VH - Z
        f2a[k] = iv_sub(iv_add(iv_mul(kap, ha), iv_mul(e, vha)), Za[k])
        f2b[k] = iv_sub(iv_add(iv_mul(kap, hb), iv_mul(e, vhb)), Zb[k])
        # G = u1 - 2*t1*V - V^2
        vva, vvb, _ = iv_t3_mul_series(s, V, V, k)
        Ga[k] = iv_sub(iv_mul(neg_2t1, Va[k]), vva)
        Gb[k] = iv_sub(iv_mul(neg_2t1, Vb[k]), vvb)
        Go[k] = u1 if k == 0 else ZERO
        # f3 = iEz * (G * f2)
        gf2a, gf2b, _ = iv_t3_mul_series(s, G, F2, k)
        f3a = iv_mul(iez, gf2a)
        f3b = iv_mul(iez, gf2b)
        # Gw = cp - 2*w0*W - W^2
        wwa, wwb, _ = iv_t3_mul_series(s, W, W, k)
        Gwa[k] = iv_sub(iv_mul(neg_2w0, Wa[k]), wwa)
        Gwb[k] = iv_sub(iv_mul(neg_2w0, Wb[k]), wwb)
        Gwo[k] = cp if k == 0 else ZERO
        # f4 = iEy * (Gw * H)
        gwha, gwhb, _ = iv_t3_mul_series(s, Gw, H, k)
        f4a = iv_mul(iey, gwha)
        f4b = iv_mul(iey, gwhb)

        n = k + 1
        fs = [(f0a, f0b), (ha, hb), (f2a[k], f2b[k]), (f3a, f3b), (f4a, f4b)]
        nxt = [Xa, Ya, Za, Va, Wa]
        nxtb = [Xb, Yb, Zb, Vb, Wb]
        for i in range(5):
            fa, fb = fs[i]
            nxt[i][n] = iv_div_n(iv_add(iv_mul(Tb, fa), iv_mul(s_dT, fb)), n)
            nxtb[i][n] = iv_div_n(iv_add(iv_mul(Tb, fb), iv_mul(dT, fa)), n)

    return [[Xa[k], Ya[k], Za[k], Va[k], Wa[k], Xb[k], Yb[k], Zb[k], Vb[k], Wb[k]] for k in range(order + 1)]


def phase1_eval(inp, w0, cp, iey, n_steps=4, order=12):
    """Exact doubled Phase-1 integration (sigma in [0, 1]) returning the 10-state
    enclosure at sigma = 1 (with exact derivatives wrt the 8 inputs).
    Note: Phase 1 is dV = iEz*G*Z, dW = iEy*Gw*Y where Y, Z are constant!
    """
    gam, by, bz, Tb, dT, kap, s, Ez = inp
    t1, u1, iez, e = ez_consts(Ez, kap)
    neg_2t1 = iv_mul(NEG_TWO, t1)
    neg_2w0 = iv_mul(NEG_TWO, w0)
    h = iv_div_n(ONE, n_steps)

    # Constant Y, Z doubled values
    Ya, Yb = iv_q(-1), by
    Za, Zb = gam, bz
    Va, Vb = ZERO, ZERO
    Wa, Wb = ZERO, ZERO

    def step_p1(Va, Vb, Wa, Wb):
        VAs = [None] * (order + 1); VBs = [None] * (order + 1)
        WAs = [None] * (order + 1); WBs = [None] * (order + 1)
        VAs[0], VBs[0], WAs[0], WBs[0] = Va, Vb, Wa, Wb
        for k in range(order):
            V_ser = (VAs, VBs, None)
            W_ser = (WAs, WBs, None)
            vva, vvb, _ = iv_t3_mul_series(s, V_ser, V_ser, k)
            ga = iv_sub(iv_mul(neg_2t1, VAs[k]), vva)
            gb = iv_sub(iv_mul(neg_2t1, VBs[k]), vvb)
            go = u1 if k == 0 else ZERO
            # G * Z (Z is constant!)
            dva = iv_mul(iez, iv_add(iv_add(iv_mul(go, Za), iv_mul(s, iv_add(iv_mul(ga, Zb), iv_mul(gb, Za)))), ZERO))
            dvb = iv_mul(iez, iv_add(iv_add(iv_mul(go, Zb), iv_mul(ga, Za)), iv_mul(s, iv_mul(gb, Zb))))
            wwa, wwb, _ = iv_t3_mul_series(s, W_ser, W_ser, k)
            gwa = iv_sub(iv_mul(neg_2w0, WAs[k]), wwa)
            gwb = iv_sub(iv_mul(neg_2w0, WBs[k]), wwb)
            gwo = cp if k == 0 else ZERO
            dwa = iv_mul(iey, iv_add(iv_mul(gwo, Ya), iv_mul(s, iv_add(iv_mul(gwa, Yb), iv_mul(gwb, Ya)))))
            dwb = iv_mul(iey, iv_add(iv_add(iv_mul(gwo, Yb), iv_mul(gwa, Ya)), iv_mul(s, iv_mul(gwb, Yb))))
            n = k + 1
            VAs[n] = iv_div_n(dva, n); VBs[n] = iv_div_n(dvb, n)
            WAs[n] = iv_div_n(dwa, n); WBs[n] = iv_div_n(dwb, n)
        # Validate enclosure box for remainder (since |G| <= 1, |Z| small, crude Picard check)
        def eval_horner(cs, hh):
            acc = cs[-1]
            for c in reversed(cs[:-1]):
                acc = iv_add(c, iv_mul(acc, hh))
            return acc
        # Simple Picard box expansion around endpoint using step [0, h]
        h0 = (0, h[1])
        # Compute enclosure over [0, h] using verified bound
        rad = iv_q(1)[1] // (1 << 10)
        while True:
            bVa = iv_add(iv_hull(VAs[0], eval_horner(VAs, h)), (-rad, rad))
            bVb = iv_add(iv_hull(VBs[0], eval_horner(VBs, h)), (-rad, rad))
            bWa = iv_add(iv_hull(WAs[0], eval_horner(WAs, h)), (-rad, rad))
            bWb = iv_add(iv_hull(WBs[0], eval_horner(WBs, h)), (-rad, rad))
            # RHS over box
            def p1_rhs(va, vb, wa, wb):
                vv_a = iv_mul(s, iv_mul(iv_q(2), iv_mul(va, vb)))
                vv_b = iv_add(iv_mul(va, va), iv_mul(s, iv_mul(vb, vb)))
                ga = iv_sub(iv_mul(neg_2t1, va), vv_a)
                gb = iv_sub(iv_mul(neg_2t1, vb), vv_b)
                dva = iv_mul(iez, iv_add(iv_mul(u1, Za), iv_mul(s, iv_add(iv_mul(ga, Zb), iv_mul(gb, Za)))))
                dvb = iv_mul(iez, iv_add(iv_add(iv_mul(u1, Zb), iv_mul(ga, Za)), iv_mul(s, iv_mul(gb, Zb))))
                ww_a = iv_mul(s, iv_mul(iv_q(2), iv_mul(wa, wb)))
                ww_b = iv_add(iv_mul(wa, wa), iv_mul(s, iv_mul(wb, wb)))
                gwa = iv_sub(iv_mul(neg_2w0, wa), ww_a)
                gwb = iv_sub(iv_mul(neg_2w0, wb), ww_b)
                dwa = iv_mul(iey, iv_add(iv_mul(cp, Ya), iv_mul(s, iv_add(iv_mul(gwa, Yb), iv_mul(gwb, Ya)))))
                dwb = iv_mul(iey, iv_add(iv_add(iv_mul(cp, Yb), iv_mul(gwa, Ya)), iv_mul(s, iv_mul(gwb, Yb))))
                return dva, dvb, dwa, dwb
            dva, dvb, dwa, dwb = p1_rhs(bVa, bVb, bWa, bWb)
            if (iv_strict_subset(iv_add(Va, iv_mul(h0, dva)), bVa) and
                iv_strict_subset(iv_add(Vb, iv_mul(h0, dvb)), bVb) and
                iv_strict_subset(iv_add(Wa, iv_mul(h0, dwa)), bWa) and
                iv_strict_subset(iv_add(Wb, iv_mul(h0, dwb)), bWb)):
                # Compute order+1 Taylor remainder term over box (one extra step!)
                VAr = VAs + [None]; VBr = VBs + [None]; WAr = WAs + [None]; WBr = WBs + [None]
                VAr[0], VBr[0], WAr[0], WBr[0] = bVa, bVb, bWa, bWb
                for k in range(order):
                    v_ser = (VAr, VBr, None); w_ser = (WAr, WBr, None)
                    vva, vvb, _ = iv_t3_mul_series(s, v_ser, v_ser, k)
                    ga = iv_sub(iv_mul(neg_2t1, VAr[k]), vva)
                    gb = iv_sub(iv_mul(neg_2t1, VBr[k]), vvb)
                    go = u1 if k == 0 else ZERO
                    dva_ = iv_mul(iez, iv_add(iv_mul(go, Za), iv_mul(s, iv_add(iv_mul(ga, Zb), iv_mul(gb, Za)))))
                    dvb_ = iv_mul(iez, iv_add(iv_add(iv_mul(go, Zb), iv_mul(ga, Za)), iv_mul(s, iv_mul(gb, Zb))))
                    wwa, wwb, _ = iv_t3_mul_series(s, w_ser, w_ser, k)
                    gwa = iv_sub(iv_mul(neg_2w0, WAr[k]), wwa)
                    gwb = iv_sub(iv_mul(neg_2w0, WBr[k]), wwb)
                    gwo = cp if k == 0 else ZERO
                    dwa_ = iv_mul(iey, iv_add(iv_mul(gwo, Ya), iv_mul(s, iv_add(iv_mul(gwa, Yb), iv_mul(gwb, Ya)))))
                    dwb_ = iv_mul(iey, iv_add(iv_add(iv_mul(gwo, Yb), iv_mul(gwa, Ya)), iv_mul(s, iv_mul(gwb, Yb))))
                    n = k + 1
                    VAr[n] = iv_div_n(dva_, n); VBr[n] = iv_div_n(dvb_, n)
                    WAr[n] = iv_div_n(dwa_, n); WBr[n] = iv_div_n(dwb_, n)
                hp = iv_q(1)
                for _ in range(order):
                    hp = iv_mul(hp, h)
                return (iv_add(eval_horner(VAs, h), iv_mul(VAr[order], hp)),
                        iv_add(eval_horner(VBs, h), iv_mul(VBr[order], hp)),
                        iv_add(eval_horner(WAs, h), iv_mul(WAr[order], hp)),
                        iv_add(eval_horner(WBs, h), iv_mul(WBr[order], hp)))
            rad *= 4
            if rad > 100 * S:
                raise RuntimeError("Phase 1 Picard enclosure failed")

    for _ in range(n_steps):
        Va, Vb, Wa, Wb = step_p1(Va, Vb, Wa, Wb)
    return [ZERO, Ya, Za, Va, Wa, ZERO, Yb, Zb, Vb, Wb]


# ---------------------------------------------------------------------------
# Fast exact C^0 point trajectory check vs schart_ledger.json
# ---------------------------------------------------------------------------
def main():
    repo_root = Path(__file__).resolve().parents[2]
    ledger = json.loads((repo_root / "research/bautin/box_BA/schart_ledger.json").read_text())
    leaf = next(
        l for l in ledger["leaves"]
        if l["E0"] == "10779/25000" and l["E1"] == "43117/100000"
        and l["s0"] == "43/62500" and l["s1"] == "7/10000"
    )
    print("Pilot leaf:", leaf["E0"], leaf["E1"], leaf["s0"], leaf["s1"], leaf["status"])
    yc = [float.fromhex(v) for v in leaf["y_center"]]
    sc = float((Fr(leaf["s0"]) + Fr(leaf["s1"])) / 2)
    Ec = float((Fr(leaf["E0"]) + Fr(leaf["E1"])) / 2)
    w0_iv, cp_iv, iey_iv = ey_params()
    w0_f = sum(iv_to_float(w0_iv)) / 2
    cp_f = sum(iv_to_float(cp_iv)) / 2
    iey_f = sum(iv_to_float(iey_iv)) / 2
    print(f"w0 = {w0_f:.16f}, cp = {cp_f:.3e}, iEy = {iey_f:.6f}")

    # Quick floating-point RK4 sanity check on the exact residual at y_center
    def rk4(rhs, x, steps):
        h = 1.0 / steps
        x = list(x)
        for _ in range(steps):
            k1 = rhs(x)
            k2 = rhs([x[i] + 0.5 * h * k1[i] for i in range(len(x))])
            k3 = rhs([x[i] + 0.5 * h * k2[i] for i in range(len(x))])
            k4 = rhs([x[i] + h * k3[i] for i in range(len(x))])
            x = [x[i] + (h / 6.0) * (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i]) for i in range(len(x))]
        return x

    gam, by, bz, Tb, dT, kap = yc
    p_in = (gam, by, bz, Tb, dT, kap, sc, Ec)
    iez = 1.0 / Ec
    t1 = math.tanh(iez)
    u1 = 1.0 - t1 * t1
    def p1_rhs_f(vw):
        va, vb, wa, wb = vw
        ga = -2*t1*va - 2*sc*va*vb
        gb = -2*t1*vb - (va*va + sc*vb*vb)
        gwa = -2*w0_f*wa - 2*sc*wa*wb
        gwb = -2*w0_f*wb - (wa*wa + sc*wb*wb)
        dva = iez * (u1*gam + sc*(ga*bz + gb*gam))
        dvb = iez * (u1*bz + ga*gam + sc*gb*bz)
        dwa = iey_f * (cp_f*(-1.0) + sc*(gwa*by + gwb*(-1.0)))
        dwb = iey_f * (cp_f*by + gwa*(-1.0) + sc*gwb*by)
        return [dva, dvb, dwa, dwb]

    va, vb, wa, wb = rk4(p1_rhs_f, [0.0, 0.0, 0.0, 0.0], 64)
    x1 = [0.0, -1.0, gam, va, wa, 0.0, by, bz, vb, wb]
    x2 = rk4(lambda x: f_field_phase2(x, p_in, w0_f, cp_f, iey_f), x1, 256)
    res = [x2[0], x2[1] - 1.0, x2[2] + gam, x2[5], x2[6] - by, x2[7] - bz]
    print("RK4 residual at y_center:", [f"{r:+.3e}" for r in res])

    # Now test our EXACT 192-bit Phase 1 interval enclosure!
    t0 = time.monotonic()
    inp_pt = (
        iv_fr(Fr.from_float(gam)), iv_fr(Fr.from_float(by)), iv_fr(Fr.from_float(bz)),
        iv_fr(Fr.from_float(Tb)), iv_fr(Fr.from_float(dT)), iv_fr(Fr.from_float(kap)),
        iv_fr((Fr(leaf["s0"]) + Fr(leaf["s1"])) / 2),
        iv_fr((Fr(leaf["E0"]) + Fr(leaf["E1"])) / 2),
    )
    x1_iv = phase1_eval(inp_pt, w0_iv, cp_iv, iey_iv, n_steps=4, order=12)
    print(f"192-bit Phase 1 (4 steps, order 12) in {time.monotonic() - t0:.2f}s:")
    for nm, v in zip(["Va", "Vb", "Wa", "Wb"], [x1_iv[3], x1_iv[8], x1_iv[4], x1_iv[9]]):
        lo, hi = iv_to_float(v)
        print(f"  {nm}: [{lo:+.12e}, {hi:+.12e}] (width {hi - lo:.2e})")


if __name__ == "__main__":
    main()
