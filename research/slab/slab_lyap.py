"""Lyapunov exclusion ball at p for every gain in S (global-closure/lyapunov_ball.py
applied on a partition of S into gain pieces, each with its own adapted basis).

For a piece G = [e_i, e_{i+1}] the basis P_i is the real Jordan basis of J(p; mid G)
rounded to exact decimals and Q_i its enclosed inverse; the Gershgorin test is run
with the Jacobian evaluated on the box and on the gain ball G.  If every piece
passes with radius r, then for every e in S the Euclidean Q_i-ball of radius r
is positively invariant, contains no periodic orbit, and attracts to p.

Usage: python slab_lyap.py N R
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import fpenv
fpenv.ensure()
import json, os, sys
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'global-closure'))
import mpmath as mp
import lyapunov_ball as LB
from rigorous_return import arb, arb_mat, HALF, PY, ONE, col, need
import slab_exterior as SX


def basis_at(e, digits=40):
    mp.mp.dps = 60
    J = LB.jac([HALF, PY, ONE], e).mid()
    A = mp.matrix([[mp.mpf(J[i, j].str(55, radius=False)) for j in range(3)] for i in range(3)])
    w, V = mp.eig(A)
    i = max(range(3), key=lambda k: mp.im(w[k]))
    k = min(range(3), key=lambda k: abs(mp.im(w[k])))
    v, u = V[:, i], V[:, k]
    v = v / mp.sqrt(sum(abs(t) ** 2 for t in v))
    nu = mp.sqrt(sum(mp.re(t) ** 2 for t in u))
    cols = [[mp.re(t) for t in v], [-mp.im(t) for t in v], [mp.re(t) / nu for t in u]]
    P = arb_mat([[arb(mp.nstr(cols[c][r], digits)) for c in range(3)] for r in range(3)])
    return P, P.inv(), w


def certify_piece(elo, ehi, r):
    G = (arb(elo.numerator) / elo.denominator).union(arb(ehi.numerator) / ehi.denominator)
    P, Q, w = basis_at(((arb(elo.numerator) / elo.denominator) + (arb(ehi.numerator) / ehi.denominator)) / 2)
    normP = max(sum(abs(P[i, j]) for j in range(3)) for i in range(3))
    rho = arb(normP.upper()) * arb(r)
    box = [HALF + arb(0, 1) * rho, PY + arb(0, 1) * rho, ONE + arb(0, 1) * rho]
    D = Q * LB.jac(box, G) * P
    S = D + D.transpose()
    rows = [S[i, i] + sum((abs(S[i, j]) for j in range(3) if j != i), arb(0)) for i in range(3)]
    return all(v < 0 for v in rows), dict(e=[str(elo), str(ehi)], r=str(r), rho=rho.str(5),
                                          eig=[mp.nstr(t, 12) for t in w],
                                          gershgorin=[v.str(5) for v in rows],
                                          gershgorin_upper=[v.upper().str(8, radius=False) for v in rows]), Q


def certify(n, r):
    lo, hi = SX.E_MINUS, SX.E_PLUS
    out, Qs = [], []
    for i in range(n):
        a, b = lo + (hi - lo) * i / n, lo + (hi - lo) * (i + 1) / n
        ok, info, Q = certify_piece(a, b, r)
        out.append(dict(ok=ok, **info))
        Qs.append(Q)
    return all(o['ok'] for o in out), out, Qs


if __name__ == '__main__':
    n, r = int(sys.argv[1]), sys.argv[2]
    ok, out, Qs = certify(n, r)
    print(ok, sum(o['ok'] for o in out), '/', n)
    for o in out[:2] + out[-2:]:
        print(o['ok'], o['e'], o['gershgorin'])


def slab_ray_radius(n=20, r='3e-8'):
    """s0 such that every lower-ray point (1/2, p_y - s, 1 + zeta) with
    0 < s <= s0 and zeta/s in the first zone P- comparison piece lies in the
    certified ball of every gain piece."""
    import slab_pcells as PC
    ok, out, Qs = certify(n, r)
    need(ok, 'Lyapunov pieces')
    c_lo = PC.zeta('lower', PC.PIECE) / PC.PIECE
    c_up = PC.zeta('upper', PC.PIECE) / PC.PIECE
    s0s = [LB.ray_radius(Q, r, c_lo, c_up)[0] for Q in Qs]
    return min(s0s), out, (c_lo, c_up)


def write_ledger(path=os.path.join(HERE, 'lyapunov_slab.json'), n=20, r='3e-8'):
    s0, out, c = slab_ray_radius(n, r)
    json.dump(dict(n=n, r=r, s0=str(s0), c=[str(v) for v in c], pieces=out), open(path, 'w'), indent=1)
    return s0
