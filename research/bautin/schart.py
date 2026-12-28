"""The symmetric half-period chart in s = rho^2 (BAUTIN.md, Section 3).

Unknowns y = (gamma, beta_y, beta_z, Tb, dT, kappa); a periodic orbit of gain
kappa through the two points
   W+ = p + rho (0, -1, gamma) + s (0, beta_y, beta_z)   in R  = {x = 1/2, y < p_y, z > 1},
   W- = p - rho (0, -1, gamma) + s (0, beta_y, beta_z)   in R' = {x = 1/2, y > p_y, z < 1},
with flight times T1 = Tb + rho dT (W+ -> W-) and T2 = Tb - rho dT (W- -> W+),
is a zero of the residual R(y; s, E_z) of the doubled system (capd/schart.cpp):
R = (a(1) + a(0), b(1) - b(0)) in the x, y, z components.  The problem is
regular at s = 0 (linear Hopf problem with the forced second harmonic), and
K(s; E_z) = kappa(s) is the reduced bifurcation function.

For a cell S x Ez (S = [s0, s1], Ez = [E0, E1]) this module certifies:
  (K)  parametric Krawczyk: K(Y) in int(Y); for every (s, E_z, E_y) in the cell
       exactly one zero y(s) in Y, and it lies in the Krawczyk image Kb;
  (D1) y_s = -R_y^{-1} R_s over Kb x cell; K'(s) = (y_s)_kappa;
  (D2) K''(s) = -(R_y^{-1}(R_yy[y_s, y_s] + 2 R_ys y_s + R_ss))_kappa over Kb x cell;
  (B)  the crossing data of the orbit with R: delta+ = rho - s beta_y,
       c+ = (rho gamma + s beta_z)/delta+, T = 2 Tb, and d delta+/d rho > 0.
E_y enters as balls (w0 = tanh(p_y/E_y), cp = sech^2(p_y/E_y), 1/E_y) over
[2/5, 23/50] (bautin_locate.gate_y).  All arithmetic in Arb; the CAPD data are
outward-rounded IEEE intervals read exactly.
"""
import json, math, os, subprocess, sys, time
from fractions import Fraction as Fr
from flint import arb, arb_mat, ctx
import bautin_locate as BL

ctx.prec = 128
HERE = os.path.dirname(os.path.abspath(__file__))
EXE = os.environ.get('SCHART_EXE', os.path.join(HERE, 'build', 'schart'))
ORDER = int(os.environ.get('SCHART_ORDER', '20'))
KAPPA_H = Fr(135, 26)
NY = 6
YNAMES = ['gamma', 'beta_y', 'beta_z', 'Tb', 'dT', 'kappa']


def qb(x):
    x = Fr(x)
    return arb(x.numerator) / x.denominator


def hull(lo, hi):
    return qb(lo).union(qb(hi))


def lohi(x):
    """Outward double bounds of an arb ball."""
    return math.nextafter(float(x.lower()), -math.inf), math.nextafter(float(x.upper()), math.inf)


def dbl_bounds(x):
    """Double bounds of an arb ball: exact for a double-representable point, else outward."""
    if x.rad() == 0:
        f = float(x.mid())
        if arb(f) == x:
            return f, f
    return lohi(x)


def ab(lo, hi):
    return arb(float.fromhex(lo)).union(arb(float.fromhex(hi)))


def s_str(x, n=17):
    return x.str(n, radius=True)


def bounds(x, n=12):
    return [x.lower().str(n, radius=False), x.upper().str(n, radius=False)]


_TV, _CP = BL.gate_y()
_IEY = (arb(50) / 23).union(arb(5) / 2)
PARAMS = [_TV, _CP, _IEY]


def capd(mode, Y, S, E):
    """Validated data of the residual over the box Y x S x E (lists/arb balls)."""
    box = [arb(0), arb(-1), Y[0], arb(0), arb(0), arb(0), Y[1], Y[2], arb(0), arb(0), S, Y[3], Y[4], Y[5], E]
    lines = ['%d %d' % (mode, ORDER)]
    for x in box + PARAMS:
        lo, hi = dbl_bounds(x)
        lines.append('%s %s' % (lo.hex(), hi.hex()))
    p = subprocess.run([EXE], input='\n'.join(lines) + '\n', capture_output=True, text=True)
    if p.returncode != 0 or not p.stdout.rstrip().endswith('END'):
        raise ArithmeticError('capd: ' + (p.stdout[-200:] + p.stderr[-200:]).replace('\n', ' '))
    V = [None] * 6
    J = [[None] * 8 for _ in range(6)]
    H = {}
    for line in p.stdout.split('\n'):
        t = line.split()
        if not t or t[0] == 'END':
            continue
        if t[0] == 'V':
            V[int(t[1])] = ab(t[2], t[3])
        elif t[0] == 'J':
            J[int(t[1])][int(t[2])] = ab(t[3], t[4])
        elif t[0] == 'H':
            i, j, k = int(t[1]), int(t[2]), int(t[3])
            H[i, j, k] = H[i, k, j] = ab(t[4], t[5])
    return V, J, H


def col(J, j):
    return arb_mat([[J[i][j]] for i in range(6)])


def jac_y(J):
    return arb_mat([[J[i][j] for j in range(6)] for i in range(6)])


def mid_inverse(A):
    M = arb_mat([[A[i, j].mid() for j in range(6)] for i in range(6)])
    return M.inv()


def psolve(A, b):
    """Enclosure of A^{-1} b for every matrix in the ball matrix A (midpoint-inverse
    preconditioning, then Gaussian elimination in Arb)."""
    C = mid_inverse(A)
    return (C * A).solve(C * b)


def newton(s, E, y, iters=8, tol=1e-15):
    """Floating-point Newton (CAPD point data, midpoints): approximate zero at (s, E)."""
    y = [float(v) for v in y]
    for _ in range(iters):
        V, J, _ = capd(1, [arb(v) for v in y], arb(s), arb(E))
        A = jac_y(J)
        C = mid_inverse(A)
        r = arb_mat([[V[i].mid()] for i in range(6)])
        d = C * r
        y = [y[i] - float(d[i, 0].mid()) for i in range(6)]
        if max(abs(float(d[i, 0].mid())) for i in range(6)) < tol:
            break
    return y


I6 = arb_mat([[int(i == j) for j in range(6)] for i in range(6)])


def vec(xs):
    return arb_mat([[x] for x in xs])


def point_krawczyk(sb, Eb, yc, r0=1e-10, Y_fixed=None):
    """Krawczyk at fixed s (a ball sb, possibly thin) and an E_z ball Eb, C^1 data only.
    Returns (Y, Kb, A, Rs, RE): Kb in int(Y) encloses the unique zero in Y for every
    (s, E_z) in sb x Eb; A, Rs, RE: R_y, R_s, R_E over Y x sb x Eb.  With Y_fixed
    (a recorded box, replay) only that box is tried."""
    yb = [arb(v) for v in yc]
    V0, J0, _ = capd(1, yb, arb(sb.mid()), arb(Eb.mid()))
    C = mid_inverse(jac_y(J0))
    Vc, Jc, _ = capd(1, yb, sb, Eb)                  # R(yc; sb, Eb), mean value in E
    # C R(yc; s, E) over sb x Eb by the mean value form of the scalar functions
    # (C R)_i in (s, E) (C is a point matrix), intersected with the direct enclosure
    CRd = C * vec(Vc)
    CRm = C * vec(V0) + (C * col(Jc, 6)) * arb(0, sb.rad()) + (C * col(Jc, 7)) * arb(0, Eb.rad())
    CR = vec([CRm[i, 0].intersection(CRd[i, 0]) for i in range(6)])
    rad = [r0] * 6
    for t in range(1 if Y_fixed is not None else 8):
        Y = list(Y_fixed) if Y_fixed is not None else [arb(yc[i], rad[i]) for i in range(6)]
        _, JY, _ = capd(1, Y, sb, Eb)
        A = jac_y(JY)
        Kv = vec(yb) - CR + (I6 - C * A) * vec([Y[i] - yb[i] for i in range(6)])
        Kb = [Kv[i, 0] for i in range(6)]
        if all(Kb[i].lower() > Y[i].lower() and Kb[i].upper() < Y[i].upper() for i in range(6)):
            return Y, Kb, A, col(JY, 6), col(JY, 7)
        rad = [2.0 * max(rad[i], float(abs(Kb[i] - yb[i]).upper())) for i in range(6)]
    raise ArithmeticError('point krawczyk did not contract')


def implicit_derivatives(A, Rs, RE, H, ys=None, yE=None):
    """Derivatives of the implicit function over a box from enclosures of R_y (A),
    R_s, R_E and the second derivatives H (columns 0..5 = y, 6 = s, 7 = E):
    y_s, y_E, and the kappa components of y_ss and y_sE."""
    if ys is None:
        ys = [x for x in (-psolve(A, Rs)).entries()]
    if yE is None:
        yE = [x for x in (-psolve(A, RE)).entries()]
    qss, qsE = [], []
    for i in range(6):
        a = H[i, 6, 6]
        b = H[i, 6, 7]
        for j in range(6):
            a += 2 * H[i, j, 6] * ys[j]
            b += H[i, j, 6] * yE[j] + H[i, j, 7] * ys[j]
            for k in range(6):
                a += H[i, j, k] * ys[j] * ys[k]
                b += H[i, j, k] * ys[j] * yE[k]
        qss.append(a)
        qsE.append(b)
    w = psolve(A, vec(qss))
    z = psolve(A, vec(qsE))
    return ys, yE, -w[5, 0], -z[5, 0]


def crossing(Kb, S, ys):
    """delta+ = rho (1 - rho beta_y), c+ = (gamma + rho beta_z)/(1 - rho beta_y), T = 2 Tb over
    the cell, and d delta+/d rho = 1 - 2 rho beta_y - 2 rho^3 (beta_y)_s."""
    rho = arb(0).union(S.upper().sqrt()) if S.lower() <= 0 else S.sqrt()
    g, by, bz = Kb[0], Kb[1], Kb[2]
    return dict(rho=rho, delta=rho * (1 - rho * by), c=(g + rho * bz) / (1 - rho * by), T=2 * Kb[3],
                ddelta_drho=1 - 2 * rho * by - 2 * rho ** 3 * ys[1])


def exact_box(t):
    """The Arb ball whose exact ends are the recorded t = [lo, hi] (inverse of
    bexact.exact): midpoint a double, radius a 30-bit magnitude, rebuilt as
    arb(mid, d) for the double d that reproduces the recorded radius."""
    import bexact
    lo, hi = Fr(t[0]), Fr(t[1])
    m, r = (lo + hi) / 2, (hi - lo) / 2
    mf = float(m)
    if Fr(mf) != m:
        raise ArithmeticError('recorded box midpoint is not a double')
    for d in (float(r), math.nextafter(float(r), 0.0), float(r - r / 2**30), float(r * (1 - Fr(1, 2**29)))):
        x = arb(mf, d)
        if bexact.exact(x) == [str(lo), str(hi)]:
            return x
    raise ArithmeticError('recorded box is not reproducible exactly')


def certify_cell_data(s0, s1, E0, E1, guess, grow=2.0, yc_fixed=None, Y_fixed=None):
    """One s-chart cell: Krawczyk over S x Ez (mean-value forms in s and E_z
    with the C^2 data over the box), K'' and K' (mean value about the centre).
    Returns the Arb data: yc (float centre), Y (Krawczyk box), Kb (its image,
    containing every zero of the cell), Kp_box and Kp_c (point box and K' at the
    centre), Kp, Kpp, KsE (K', K'', K_sE over the cell), ys, yE, X (crossing).
    Replay: yc_fixed (the recorded float centre) and Y_fixed (the recorded box,
    exact) reproduce the certificate with exactly that box (one attempt)."""
    S, E = hull(s0, s1), hull(E0, E1)
    sc, Ec = (s0 + s1) / 2, (E0 + E1) / 2
    hs, hE = qb((s1 - s0) / 2), qb((E1 - E0) / 2)
    scb, Ecb = qb(sc), qb(Ec)
    yc = list(yc_fixed) if yc_fixed is not None else newton(float(sc), float(Ec), guess)
    # (P) the zero at the centre (thin s, thin E): tight enclosure and K'(centre)
    Yp, Kp_box, Ap, Rsp, REp = point_krawczyk(scb, Ecb, yc)
    _, Jp, _ = capd(1, Kp_box, scb, Ecb)
    ysp = [x for x in (-psolve(jac_y(Jp), col(Jp, 6))).entries()]
    yEp = [x for x in (-psolve(jac_y(Jp), col(Jp, 7))).entries()]
    Kp_c = ysp[5]
    # (K) cell Krawczyk: R(yc; S, E) by the mean value form, R_y over the box by the
    # mean value form with the second derivatives over the box (C^2 data)
    yb = [arb(v) for v in yc]
    V0, J0, _ = capd(1, yb, scb, Ecb)
    C = mid_inverse(jac_y(J0))
    _, Jt, _ = capd(1, yb, S, E)                      # R_s, R_E over {yc} x S x E
    # C R(yc; s, E) over S x E: mean value form in (s, E) of (C R)_i, C a point matrix
    CR = C * vec(V0) + (C * col(Jt, 6)) * arb(0, hs) + (C * col(Jt, 7)) * arb(0, hE)
    rad = [grow * (abs(float(ysp[i].mid())) * float(hs) + abs(float(yEp[i].mid())) * float(hE)) + 1e-10
           for i in range(6)]
    for attempt in range(1 if Y_fixed is not None else 4):
        Y = list(Y_fixed) if Y_fixed is not None else [arb(yc[i], rad[i]) for i in range(6)]
        V2, J2, H2 = capd(2, Y, S, E)
        dlt = [Y[i] - yb[i] for i in range(6)] + [arb(0, hs), arb(0, hE)]
        A_mv = [[J0[i][j] + sum(H2[i, j, k] * dlt[k] for k in range(8)) for j in range(6)] for i in range(6)]
        A = arb_mat([[A_mv[i][j].intersection(J2[i][j]) for j in range(6)] for i in range(6)])
        Kv = vec(yb) - CR + (I6 - C * A) * vec(dlt[:6])
        Kb = [Kv[i, 0] for i in range(6)]
        if all(Kb[i].lower() > Y[i].lower() and Kb[i].upper() < Y[i].upper() for i in range(6)):
            break
        rad = [2.0 * max(rad[i], float(abs(Kb[i] - yb[i]).upper())) for i in range(6)]
    else:
        raise ArithmeticError('cell krawczyk did not contract')
    # (D) derivatives over the cell from the box data (R_s, R_E by mean value too)
    Rs_mv = [J0[i][6] + sum(H2[i, 6, k] * dlt[k] for k in range(8)) for i in range(6)]
    RE_mv = [J0[i][7] + sum(H2[i, 7, k] * dlt[k] for k in range(8)) for i in range(6)]
    Rs = vec([Rs_mv[i].intersection(J2[i][6]) for i in range(6)])
    RE = vec([RE_mv[i].intersection(J2[i][7]) for i in range(6)])
    ys, yE, Kpp, KsE = implicit_derivatives(A, Rs, RE, H2)
    Kp_mv = Kp_c + Kpp * arb(0, hs) + KsE * arb(0, hE)
    Kp = Kp_mv.intersection(ys[5])
    X = crossing(Kb, S, ys)
    return dict(yc=yc, Y=Y, Kb=Kb, Kp_box=Kp_box, Kp_c=Kp_c, Kp=Kp, Kpp=Kpp, KsE=KsE, ys=ys, yE=yE, X=X)


def certify_cell(s0, s1, E0, E1, guess, grow=2.0):
    """certify_cell_data with a printable record (tests)."""
    t0 = time.time()
    D = certify_cell_data(s0, s1, E0, E1, guess, grow)
    yc, Y, Kb, Kp_box, Kp_c, Kp, Kpp, KsE, ys, yE, X = (D[k] for k in (
        'yc', 'Y', 'Kb', 'Kp_box', 'Kp_c', 'Kp', 'Kpp', 'KsE', 'ys', 'yE', 'X'))
    rec = dict(s=[str(s0), str(s1)], E_z=[str(E0), str(E1)], status=None,
               y_center=[repr(v) for v in yc],
               Y=[s_str(x) for x in Y], K=[s_str(x) for x in Kb],
               K_centre=[s_str(x) for x in Kp_box], Kp_centre=s_str(Kp_c, 12),
               Kp=bounds(Kp), Kpp=bounds(Kpp), KsE=bounds(KsE),
               kappa=bounds(Kb[5]), kappa_minus_kH=bounds(Kb[5] - qb(KAPPA_H)),
               ys=[s_str(x, 8) for x in ys], yE=[s_str(x, 8) for x in yE],
               delta=bounds(X['delta']), c=bounds(X['c']), T=bounds(X['T']),
               ddelta_drho=bounds(X['ddelta_drho']))
    if Kp < 0:
        lab = 'DEC'
    elif Kp > 0:
        lab = 'INC'
    elif Kpp > 0:
        lab = 'CONVEX'
    else:
        lab = 'OPEN'
    rec['status'] = lab
    rec['sec'] = round(time.time() - t0, 1)
    return rec, yc


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'test'
    if mode == 'test':
        g = [0.43269168, -1.583906, 0.637930, 8.00955099, -3.105457, float(KAPPA_H)]
        rec, yc = certify_cell(Fr(0), Fr(1, 10**5), Fr(4311059, 10**7), Fr(4311062, 10**7), g)
        print(json.dumps(rec)[:1500])
