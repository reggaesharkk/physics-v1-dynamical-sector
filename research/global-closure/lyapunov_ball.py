"""Lyapunov exclusion ball around the equilibrium p at e = 5292434/1000000.

In adapted coordinates w = Q (X - p), P = Q^{-1}, with P built from the real
Jordan basis of J(p), the mean-value identity f(p + P w) = Jbar(w) P w with
Jbar(w) = int_0^1 J(p + t P w) dt gives  d/dt |w|^2 = w^T (D + D^T) w,
D = Q Jbar P.  If every symmetric matrix in the interval hull of D + D^T over
the box p + [-rho, rho]^3, rho >= |P|_inf r, is negative definite (checked by
Gershgorin rows), then |w|^2 strictly decreases on the Euclidean w-ball of
radius r except at p, the ball is positively invariant, every orbit entering it
converges to p, and no periodic orbit meets it.  Points of the lower ray
(1/2, p_y - s, 1 + zeta) with zeta/s in [c_lo, c_up] and 0 < s <= s0 lie in
the ball when s0 * max |Q (0, -1, c)|_2 < r.

The computation is independent of research/sink_ball.py: different weights,
a Euclidean ball, a Gershgorin test, and its own Jacobian code."""
import json, sys, time
from fractions import Fraction as Fr
import mpmath as mp
from rigorous_return import *

GAIN = arb(5292434) / 1000000


def jac(X, e=GAIN):
    x, y, z = X
    ty, b = (y / E).tanh(), (z / E).tanh()
    H = (x * (10 - y) - ty) / 2
    Hx, Hy = (10 - y) / 2, -(x + (1 - ty * ty) / E) / 2
    return arb_mat([[-z - 1, 0, 1 - x],
                    [Hx, Hy, 0],
                    [e * b * Hx, e * b * Hy, e * (1 - b * b) / E * H - 1]])


def basis(digits=40):
    """Real Jordan basis of J(p) from a high-precision floating computation,
    rounded to exact decimals (P is exact; Q is its rigorous inverse)."""
    mp.mp.dps = 60
    J = jac([HALF, PY, ONE]).mid()
    A = mp.matrix([[mp.mpf(J[i, j].str(55, radius=False)) for j in range(3)] for i in range(3)])
    w, V = mp.eig(A)
    i = max(range(3), key=lambda k: mp.im(w[k]))      # eigenvalue -a + i omega
    k = min(range(3), key=lambda k: abs(mp.im(w[k])))  # real eigenvalue -S
    v, u = V[:, i], V[:, k]
    nv = mp.sqrt(sum(abs(t) ** 2 for t in v))
    v = v / nv
    nu = mp.sqrt(sum(mp.re(t) ** 2 for t in u))
    cols = [[mp.re(t) for t in v], [-mp.im(t) for t in v], [mp.re(t) / nu for t in u]]
    P = arb_mat([[arb(mp.nstr(cols[c][r], digits)) for c in range(3)] for r in range(3)])
    return P, P.inv(), w


def certify(r):
    P, Q, w = basis()
    normP = max(sum(abs(P[i, j]) for j in range(3)) for i in range(3))
    rho = arb(normP.upper()) * arb(r)
    box = [HALF + arb(0, 1) * rho, PY + arb(0, 1) * rho, ONE + arb(0, 1) * rho]
    D = Q * jac(box) * P
    S = D + D.transpose()
    rows = []
    for i in range(3):
        off = sum((abs(S[i, j]) for j in range(3) if j != i), arb(0))
        rows.append((S[i, i] + off))
    ok = all(v < 0 for v in rows)
    return ok, dict(r=str(r), rho=rho.str(5), eig=[mp.nstr(t, 12) for t in w],
                    gershgorin=[v.str(5) for v in rows], P=[[P[i, j].str(20) for j in range(3)] for i in range(3)]), Q


def ray_radius(Q, r, c_lo, c_up):
    """Largest rational s0 (from a fixed grid) with s0 |Q (0,-1,c)|_2 < r for c in [c_lo, c_up]."""
    c = arb(c_lo.numerator) / c_lo.denominator + (arb(c_up.numerator) / c_up.denominator - arb(c_lo.numerator) / c_lo.denominator) * (arb(0, 1) + 1) / 2
    v = Q * col([arb(0), arb(-1), c])
    n = (v[0, 0] ** 2 + v[1, 0] ** 2 + v[2, 0] ** 2).sqrt()
    q = arb(r) / n
    s0 = Fr(q.lower().str(6, radius=False)) * Fr(99, 100)
    s0 = Fr(int(s0 * 10**15), 10**15)
    need(F2(s0) * n < arb(r), 'ray radius')
    return s0, n.str(5)


def F2(q):
    return arb(q.numerator) / arb(q.denominator)


if __name__ == '__main__':
    for r in sys.argv[1:]:
        t0 = time.time()
        ok, info, Q = certify(r)
        print(ok, json.dumps(info), round(time.time() - t0, 2))
