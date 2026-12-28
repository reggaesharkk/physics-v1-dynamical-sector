"""Proposition G (BAUTIN.md, Section 3a): the first Lyapunov coefficient on
the Hopf surface is a polynomial in the two derivatives of the z-gate, and
its sign is classified for every gate width E_z > 0.

On the Hopf surface kappa = kappa_H(E_y) the equilibrium p = (1/2, p_y, 1)
and the linearization A = Df(p) do not depend on E_z (f2(p) = 0 removes the
gate value from Df3, and e*tanh(1/E_z) = kappa).  E_z enters the second and
third derivatives at p only through

    a = e g'(1)  = kappa_H * 2u/sinh(2u),    b = e g''(1) = -2 kappa_H u^2 sech^2(u),

g(z) = tanh(z/E_z), u = 1/E_z: the bilinear form is B0 + a B1 and the
trilinear form C0 + a Ca + b Cb.  The invariant formula for the first
Lyapunov coefficient (Kuznetsov, Elements of Applied Bifurcation Theory,
3rd ed., Section 3.5, formula (3.20)),

    l1 = Re[<p, C(q,q,qb)> - 2 <p, B(q, A^-1 B(q,qb))> + <p, B(qb, (2iw - A)^-1 B(q,q))>] / (2w),

with Aq = iwq, A^T p = -iwp, <q,q> = <p,q> = 1, is affine in C and quadratic
in B, hence

    l1(E_y, E_z) = c0 + c1 a + c2 a^2 + c3 b,     c_i = c_i(E_y).

E_y enters only through p_y and the derivatives T1, T2, T3 of
T(y) = tanh(y/E_y) at p_y.  For every E_y in (0, 23/50]: p_y lies in
[8, 8 + 2(1 - tanh(8/E_max))] and |Tk| <= 4 sech^2(8/E_max)/E_max^k
(sech^2(8/E) E^-k is increasing in E there), so one evaluation with these
balls covers the whole range.  At the idealized data (p_y = 8, Tk = 0,
kappa_H = 135/26, w = sqrt(2/13)) the coefficients are the exact numbers

    (c0, c1, c2, c3) = 78 sqrt(26)/1498181485 * (1957236, -958723, 80652, 721215)

(symbolic computation, l1_structure_sym.py); the Arb enclosures at the
idealized data are checked to contain them.

Certificates (Arb, 256 bits), for every E_y in (0, 23/50]:
 G0  w > 0, third eigenvalue a22 - 3 < 0 and crossing rate
     Re dlambda/dkappa = a21 (3 - a22)/(4 (w^2 + (3 - a22)^2)) > 0 (these do not
     depend on E_z; the signs also follow from a21 > 0 > a22 by hand).
 G1  c3 > 0, c2 > 0 and c1 + 2 c2 kappa_H < 0; since 0 < a < kappa_H, the
     factor c1 + 2 c2 a of dl1/da is negative for every E_z.
 G2  u tanh(u) > 1 at u = 6/5, so u^2 sech^2(u) is decreasing for u >= 6/5;
     with G1, l1 is strictly increasing in u (decreasing in E_z) for
     u >= 6/5, i.e. for 0 < E_z <= 5/6.
 G3  l1 > 0 at E_z = E_lo and l1 < 0 at E_z = E_hi (the bracket of
     bautin_locate.json), by the mean value form in the data (p_y, T1, T2,
     T3) around the idealized data, with dual numbers for the derivatives.
 G5  the idealized Bautin width E_B* = 1/u*, u* the root of
     1957236 - 958723 a + 80652 a^2 + 721215 b with kappa_H = 135/26 (interval
     Newton), and |E_B(E_y) - E_B*| <= sech^2(8/E_y) (A0 + A1/E_y + A2/E_y^2 +
     A3/E_y^3) for every E_y in (0, 23/50] (mean value form in the data).
 G4  l1 < 0 for every u in (0, 6/5] (E_z >= 5/6): 120 pieces of width
     1/100, with a from the monotonicity of x/sinh(x), b from the
     monotonicity of u^2 sech^2(u) below 119/100 (u tanh u < 1 there) and by
     direct enclosure on [119/100, 6/5], and on (0, 1/100] from
     u^2 sech^2(u) <= u^2.
Hence l1 > 0 for 0 < E_z < E_B(E_y), l1 < 0 for E_z > E_B(E_y), and the
unique zero lies in (E_lo, E_hi).  Cross-check: the enclosures overlap those
of bautin_locate.json (a different method, the normal-form recursion of
research/bautin.py) at its three check points.
Usage: python l1_structure.py  -> l1_structure.json, prints BA_L1_STRUCTURE_PASS"""
import json, os, sys, time
from fractions import Fraction as Fr
from flint import arb, acb, acb_series as D, ctx
ctx.prec = 256
ctx.cap = 2
HERE = os.path.dirname(os.path.abspath(__file__))
EY_MAX = Fr(23, 50)
U_SPLIT = Fr(6, 5)
DEN = 1498181485
NUM = (1957236, -958723, 80652, 721215)


def qb(x):
    x = Fr(x)
    return arb(x.numerator) / x.denominator


def need(c, *m):
    if not c:
        raise AssertionError(' '.join(str(x) for x in m))


def hull(*xs):
    out = xs[0]
    for x in xs[1:]:
        out = out.union(x)
    return out


def ydata(ideal=False):
    """balls of (p_y, T1, T2, T3) over E_y in (0, EY_MAX]"""
    if ideal:
        return arb(8), arb(0), arb(0), arb(0)
    E = qb(EY_MAX)
    v = qb(8) / E
    tau = 1 / v.cosh() ** 2                       # >= sech^2(p_y/E_y)
    py = hull(arb(8), arb(8) + 2 * (1 - v.tanh()))
    T1 = hull(arb(0), tau / E)                    # sech^2/E
    T2 = hull(arb(0), -2 * tau / E ** 2)          # -2 sech^2 tanh/E^2
    T3 = hull(arb(0), 4 * tau / E ** 3, -4 * tau / E ** 3)
    return py, T1, T2, T3


def conj(x):
    return D([x[k].conjugate() for k in range(2)]) if isinstance(x, D) else x.conjugate()


def re(x):
    return D([acb(x[k].real) for k in range(2)]) if isinstance(x, D) else acb(x.real)


def solve3(M, r):
    """Cramer's rule for a 3 x 3 system (entries acb balls or dual numbers)"""
    def det(m):
        return (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
                + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))
    d = det(M)
    return [det([[r[i] if j == k else M[i][j] for j in range(3)] for i in range(3)]) / d for k in range(3)]


def generic(py, T1, T2, T3):
    """(c0, c1, c2, c3), kappa_H, omega and two eigen-residuals from the data;
    entries acb balls, or dual numbers (acb_series with ctx.cap = 2) for the
    derivative in one datum"""
    one = py * 0 + 1
    zero = py * 0
    a21 = (10 - py) / 2
    a22 = -(one / 2 + T1) / 2
    kH = (2 / a21) * (2 - 3 * a22 + 2 * a22 / (3 - a22))
    w = (-2 * a22 / (3 - a22)).sqrt()
    iw = w * acb(0, 1)
    A = [[-2 * one, zero, one / 2], [a21, a22, zero], [kH * a21, kH * a22, -one]]
    R = [[(2 * iw if r == c else zero) - A[r][c] for c in range(3)] for r in range(3)]
    q = [one, a21 / (iw - a22), 2 * (2 + iw)]
    nq = sum(re(x * conj(x)) for x in q).sqrt()
    q = [x / nq for x in q]
    p3 = 1 / (2 * (1 - iw))
    p2 = -kH * a22 * p3 / (a22 + iw)
    p = [one, p2, p3]
    cpq = sum(conj(p[k]) * q[k] for k in range(3))
    p = [x / conj(cpq) for x in p]
    qc = [conj(x) for x in q]

    def ip(u, v):
        return sum(conj(u[k]) * v[k] for k in range(3))

    def df2(v):
        return a21 * v[0] + a22 * v[1]

    def b2(u, v):
        return -(u[0] * v[1] + u[1] * v[0]) / 2 - T2 * u[1] * v[1] / 2

    def B0(u, v):
        return [-(u[0] * v[2] + u[2] * v[0]), b2(u, v), kH * b2(u, v)]

    def B1(u, v):
        return [zero, zero, u[2] * df2(v) + v[2] * df2(u)]

    def C0(u, v, x):
        t = -T3 * u[1] * v[1] * x[1] / 2
        return [zero, t, kH * t]

    def Ca(u, v, x):
        return [zero, zero, u[2] * b2(v, x) + v[2] * b2(u, x) + x[2] * b2(u, v)]

    def Cb(u, v, x):
        return [zero, zero, u[2] * v[2] * df2(x) + u[2] * x[2] * df2(v) + v[2] * x[2] * df2(u)]
    h0, h1 = solve3(A, B0(q, qc)), solve3(A, B1(q, qc))
    g0, g1 = solve3(R, B0(q, q)), solve3(R, B1(q, q))
    t = [ip(p, C0(q, q, qc)) - 2 * ip(p, B0(q, h0)) + ip(p, B0(qc, g0)),
         ip(p, Ca(q, q, qc)) - 2 * (ip(p, B1(q, h0)) + ip(p, B0(q, h1))) + ip(p, B1(qc, g0)) + ip(p, B0(qc, g1)),
         -2 * ip(p, B1(q, h1)) + ip(p, B1(qc, g1)),
         ip(p, Cb(q, q, qc))]
    cs = [re(x) / (2 * w) for x in t]
    r3 = kH * a21 * q[0] + kH * a22 * q[1] + (-1 - iw) * q[2]      # row 3 of (A - iw) q
    r1 = (-2 + iw) * p[0] + a21 * p[1] + kH * a21 * p[2]          # row 1 of (A^T + iw) p
    return cs, kH, w, (r3, r1)


def coefficients(ideal=False):
    py, T1, T2, T3 = ydata(ideal)
    cs, kH, w, res = generic(acb(py), acb(T1), acb(T2), acb(T3))
    return dict(c=[x.real for x in cs], kH=kH.real, w=w.real, py=py, eig_residuals=res)


def l1_generic(data, al, be):
    cs, kH, w, _ = generic(*data)
    a, b = kH * al, -2 * kH * be
    return cs[0] + cs[1] * a + cs[2] * a * a + cs[3] * b


def l1_tight(u):
    """l1 at u = 1/E_z for every E_y in (0, EY_MAX], by the mean value form
    l1(d) in l1(d0) + sum_j [dl1/dd_j over the data box] (d_j - d0_j),
    d = (p_y, T1, T2, T3), d0 = (8, 0, 0, 0)"""
    al, be = acb(2 * u / (2 * u).sinh()), acb(u * u / u.cosh() ** 2)
    d0 = [acb(x) for x in ydata(ideal=True)]
    box = [acb(x) for x in ydata()]
    val = l1_generic(d0, al, be).real
    for j in range(4):
        data = [D([box[k], 1 if k == j else 0]) for k in range(4)]
        der = l1_generic(data, D([al, 0]), D([be, 0]))[1].real
        val = val + der * (box[j] - d0[j]).real
    return val


def ab(u, kH):
    """a, b at a ball u > 0"""
    return kH * 2 * u / (2 * u).sinh(), -2 * kH * u * u / u.cosh() ** 2


def L(c, a, b):
    return c[0] + c[1] * a + c[2] * a * a + c[3] * b


def dadu(u, kH):
    x = 2 * u
    return kH * 2 * (x.sinh() - x * x.cosh()) / x.sinh() ** 2


def dbdu(u, kH):
    return -2 * kH * 2 * u / u.cosh() ** 2 * (1 - u * u.tanh())


def s(x, n=12):
    return x.str(n, radius=True)


KAPPA_STAR = Fr(135, 26)


def F_ideal(u, num=NUM):
    """the idealized Bautin function in integer form: l1 = 78 sqrt(26)/DEN * F at the idealized data"""
    a, b = ab(u, qb(KAPPA_STAR))
    return num[0] + num[1] * a + num[2] * a * a + num[3] * b


def dF_ideal(u, num=NUM):
    k = qb(KAPPA_STAR)
    a = k * 2 * u / (2 * u).sinh()
    return (num[1] + 2 * num[2] * a) * dadu(u, k) + num[3] * dbdu(u, k)


def bautin_ideal(num=NUM, offset=0):
    """the root u* of F_ideal near 1/0.43110600924 by the interval Newton operator:
    N(U) = m - F(m)/F'(U) inside U proves a unique root of F in U, lying in N(U).
    offset: displaces the ball (hostile controls only)"""
    u = arb(1) / arb('0.4311060092439291')
    for _ in range(10):
        m = arb(u.mid())
        u = arb((m - F_ideal(m, num) / dF_ideal(m, num)).mid())
    U = arb((u + offset).mid(), arb('1e-70'))
    m = arb(U.mid())
    N = m - F_ideal(m, num) / dF_ideal(U, num)
    need(U.contains_interior(N), 'interval Newton for the idealized Bautin width')
    return N


def ey_shift(N, eps_u):
    """G5: for every E_y in (0, EY_MAX], |E_B(E_y) - E_B*| <= sech^2(8/E_y) * sum_k A_k E_y^-k.
    Mean value form in the data d = (p_y, T1, T2, T3) around d0 = (8, 0, 0, 0) with
    |p_y - 8| <= 2 sech^2(8/E_y), |T1| <= sech^2(8/E_y)/E_y, |T2| <= 2 sech^2(8/E_y)/E_y^2,
    |T3| <= 4 sech^2(8/E_y)/E_y^3 (p_y >= 8; 1 - tanh v <= sech^2 v), and
    D_j = sup |dl1/dd_j| over the data box times U* = [u* - eps_u, u* + eps_u]."""
    U = arb(N.mid(), (N.rad() + eps_u))
    al, be = acb(2 * U / (2 * U).sinh()), acb(U * U / U.cosh() ** 2)
    box = [acb(x) for x in ydata()]
    Dj = []
    for j in range(4):
        data = [D([box[k], 1 if k == j else 0]) for k in range(4)]
        der = l1_generic(data, D([al, 0]), D([be, 0]))[1].real
        Dj.append(abs(der).upper())
    r26 = arb(26).sqrt()
    m_u = (78 * r26 / DEN * dF_ideal(U)).lower()            # inf of dl1*/du on U*
    need(m_u > 0, 'G5: the idealized l1 is not increasing in u on U*')
    den = m_u * (N - eps_u).lower() * N.lower()
    A = [arb(c * d / den).upper() for c, d in zip((2, 1, 2, 4), Dj)]

    def bound(Ey):
        E = qb(Ey)
        v = qb(8) / E
        M = 1 / v.cosh() ** 2 * sum(arb(A[k]) / E ** k for k in range(4))
        return arb(M.upper())
    # the shift must stay inside U*: M(E_max)/m_u < eps_u (M is increasing in E_y)
    Mmax = 1 / (qb(8) / qb(EY_MAX)).cosh() ** 2 * sum(arb(c * d) / qb(EY_MAX) ** k for k, (c, d) in enumerate(zip((2, 1, 2, 4), Dj)))
    need(Mmax / m_u < eps_u, 'G5: the shift leaves U*')
    return dict(D=[arb(d) for d in Dj], m_u=arb(m_u), A=[arb(a) for a in A], bound=bound)


def main(num=NUM, bracket=None):
    """num, bracket: replaced only by the hostile controls of negative_tests_b.py"""
    out = dict(E_y=['0', str(EY_MAX)], prec=ctx.prec)
    # idealized data: the exact algebraic coefficients
    I = coefficients(ideal=True)
    r26 = arb(26).sqrt()
    exact = [78 * n * r26 / DEN for n in num]
    for k in range(4):
        need(I['c'][k].overlaps(exact[k]), 'idealized c%d does not contain the algebraic value' % k)
    need(I['kH'].overlaps(qb(Fr(135, 26))) and I['w'].overlaps((qb(Fr(2, 13))).sqrt()), 'idealized Hopf data')
    out['exact_coefficients'] = dict(factor='78*sqrt(26)/%d' % DEN, integers=list(NUM),
                                     values=[s(x, 20) for x in exact],
                                     idealized_enclosures=[s(x, 20) for x in I['c']])
    # every E_y in (0, 23/50]
    G = coefficients()
    c, kH = G['c'], G['kH']
    for r in G['eig_residuals']:
        need(abs(r.real) < arb('1e-12') and abs(r.imag) < arb('1e-12'), 'eigen-data inconsistent')
    py, T1, T2, T3 = ydata()
    out['data'] = dict(p_y=s(py, 18), T1=s(T1, 3), T2=s(T2, 3), T3=s(T3, 3))
    out['coefficients'] = [s(x) for x in c]
    out['perturbation'] = [s(c[k] - exact[k], 3) for k in range(4)]
    out['kappa_H'] = s(kH, 16)
    # G0: Hopf nondegeneracy, independent of E_z: omega > 0, third eigenvalue
    # a22 - 3 < 0, crossing rate Re dlambda/dkappa = a21 (3 - a22)/(4 (w^2 + (3 - a22)^2)) > 0
    a21 = (10 - py) / 2
    a22 = -(arb(1) / 2 + T1) / 2
    w = G['w']
    cross = a21 * (3 - a22) / (4 * (w * w + (3 - a22) ** 2))
    need(w > 0 and a22 - 3 < 0 and cross > 0, 'G0')
    out['G0'] = dict(omega=s(w), third_eigenvalue=s(a22 - 3), crossing_rate=s(cross))
    # G1
    need(c[3] > 0 and c[2] > 0 and c[1] + 2 * c[2] * kH < 0, 'G1')
    out['G1'] = dict(c3=s(c[3]), c2=s(c[2]), c1_plus_2c2kH=s(c[1] + 2 * c[2] * kH))
    # G2
    us = qb(U_SPLIT)
    need(us * us.tanh() > 1, 'G2')
    out['G2'] = dict(u=str(U_SPLIT), u_tanh_u=s(us * us.tanh()))
    # G3: the bracket of bautin_locate.json
    loc = json.load(open(os.path.join(HERE, 'bautin_locate.json')))
    El, Eh = (Fr(loc['bracket']['E_lo']), Fr(loc['bracket']['E_hi'])) if bracket is None else bracket
    l_lo = l1_tight(1 / qb(El))
    l_hi = l1_tight(1 / qb(Eh))
    need(l_lo > 0 and l_hi < 0, 'G3: no certified sign change on the bracket', s(l_lo), s(l_hi))
    out['G3'] = dict(E_lo=str(El), E_hi=str(Eh), l1_at_E_lo=s(l_lo, 6), l1_at_E_hi=s(l_hi, 6))
    # G4: l1 < 0 on (0, 6/5]
    dd = qb(Fr(1, 100))
    alpha = hull(2 * dd / (2 * dd).sinh(), arb(1))          # x/sinh x is decreasing, limit 1
    beta = hull(arb(0), dd * dd)                              # 0 <= u^2 sech^2 u <= u^2
    worst = L(c, kH * alpha, -2 * kH * beta)
    need(worst < 0, 'G4 near u = 0', s(worst))
    sup = worst.upper()
    # on [1/100, 119/100]: x/sinh(x) decreasing, u^2 sech^2(u) increasing (u tanh u < 1 there)
    u119 = qb(Fr(119, 100))
    need(u119 * u119.tanh() < 1, 'G4: u tanh u < 1 at 119/100')

    def al(x):
        return 2 * x / (2 * x).sinh()

    def be(x):
        return x * x / x.cosh() ** 2
    n = 1
    k = 1
    while Fr(k, 100) < U_SPLIT:
        u0, u1 = qb(Fr(k, 100)), qb(Fr(k + 1, 100))
        A_ = hull(al(u0), al(u1))
        B_ = hull(be(u0), be(u1)) if k + 1 <= 119 else be(u0.union(u1))
        v = L(c, kH * A_, -2 * kH * B_)
        need(v < 0, 'G4 at u in', k, k + 1, s(v))
        sup = max(sup, v.upper())
        n += 1
        k += 1
    out['G4'] = dict(pieces=n, sup_l1=arb(sup).str(6))
    # the mechanism at the Bautin bracket
    uB = (1 / qb(Eh)).union(1 / qb(El))
    aB, bB = ab(uB, kH)
    out['at_E_B'] = dict(a=s(aB), b=s(bB), c0=s(c[0]), slope_terms=s(c[1] * aB + c[2] * aB * aB),
                         curvature_term=s(c[3] * bB),
                         dl1_dEz=s(-(uB * uB) * ((c[1] + 2 * c[2] * aB) * dadu(uB, kH) + c[3] * dbdu(uB, kH))))
    # cross-checks against the normal-form recursion (bautin_locate.json)
    cc = {}
    for E, rec in loc['cross_checks'].items():
        if not (isinstance(rec, dict) and 'this' in rec):
            continue
        v = L(c, *ab(1 / qb(Fr(E)), kH))
        other = arb(rec['this'])
        need(v.overlaps(other), 'cross-check failed at', E, s(v), rec['this'])
        cc[E] = dict(invariant=s(v), recursion=rec['this'])
    out['cross_checks'] = cc
    out['l1_at_43_100'] = s(L(c, *ab(1 / qb(Fr(43, 100)), kH)), 16)
    # the remark of BAUTIN.md 3a: at the idealized data dl1/dp_y = rho*l1, rho independent of E_z
    ratios = {}
    d0 = [acb(x) for x in ydata(ideal=True)]
    for Ez in (Fr(43, 100), Fr(1, 2)):
        u = 1 / qb(Ez)
        data = [D([d0[k], 1 if k == 0 else 0]) for k in range(4)]
        r = l1_generic(data, D([acb(2 * u / (2 * u).sinh()), 0]), D([acb(u * u / u.cosh() ** 2), 0]))
        ratios[str(Ez)] = s(r[1].real / r[0].real, 8)
    out['p_y_ratio_idealized'] = ratios
    # G5: the idealized Bautin width and the exponentially small E_y-shift
    Nu = bautin_ideal(num)
    EBs = 1 / Nu
    eps_u = qb(Fr(1, 10**11))
    S5 = ey_shift(Nu, eps_u)
    r_max, r_43 = S5['bound'](EY_MAX), S5['bound'](Fr(43, 100))
    need((EBs - r_max).lower() > qb(El) and (EBs + r_max).upper() < qb(Eh),
         'G5: [E_B* - r, E_B* + r] is not inside the bracket of bautin_locate.json')
    out['G5'] = dict(u_star=s(Nu, 40), E_B_star=s(EBs, 40), eps_u='1/10^11',
                     D=[d.str(4) for d in S5['D']], m_u=S5['m_u'].str(8),
                     A=[a.str(4) for a in S5['A']],
                     shift_bound_at_23_50=r_max.str(3), shift_bound_at_43_100=r_43.str(3),
                     inside_bracket=True)
    return out


if __name__ == '__main__':
    t0 = time.time()
    o = main()
    print('time %.1f s' % (time.time() - t0))
    json.dump(o, open(os.path.join(HERE, 'l1_structure.json'), 'w'), indent=1)
    print(json.dumps(dict((k, o[k]) for k in o if k not in ('cross_checks',)), indent=1))
    print(json.dumps(o['cross_checks'], indent=1))
    print('BA_L1_STRUCTURE_PASS')
