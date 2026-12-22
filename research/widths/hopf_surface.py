"""The Hopf surface in the coordinate kappa = e tanh(1/E_z) over a width box
(Lemma H-kappa, WIDTHS.md), certified in Arb.

Lemma W (hopf/NORMAL_FORM.md): characteristic polynomial at the unique
equilibrium p = (1/2, p_y, 1): lambda^3 + (3+m) lambda^2 + (2+3m-a) lambda + 2m,
m = 1/4 + CP/(2 E_y), CP = sech^2(p_y/E_y), a = kappa TP/2, TP = tanh(p_y/E_y);
p is a hyperbolic sink iff kappa < kappa_H(E_y) = 2 a_H/TP, a_H = 2+3m-2m/(3+m),
and has a two-dimensional unstable manifold for kappa > kappa_H(E_y).
kappa_H does not depend on E_z.

Bounds used (exact in meaning, no float): p_y >= 8 (rigorous_return bracket),
0 < CP <= 4 exp(-2 p_y/E_y) <= 4 exp(-16/E_y^+), TP = sqrt(1 - CP) in
[1 - CP^+, 1), a_H increasing in m (d a_H/dm = 3 - 6/(3+m)^2 > 0).  Hence
kappa_H in [2 a_H(1/4), 2 a_H(m^+)/(1 - CP^+)] with 2 a_H(1/4) = 135/26.
Also: e_H = kappa_H/t, t = tanh(1/E_z), and
d e_H/d E_z = kappa_H sech^2(1/E_z)/(E_z^2 t^2) > 0, enclosed over the box.
Usage: BOX_TAG=B1 python hopf_surface.py  -> box_<tag>/hopf_surface.json
"""
import wconfig as C
import json, os
from fractions import Fraction as Fr
from flint import arb, ctx
import widths as W
import rigorous_return as R

ctx.prec = 200


def F(q):
    return arb(q.numerator) / arb(q.denominator)


def main():
    ey_lo, ey_hi, ez_lo, ez_hi = W.BOX
    assert R.PY_LO.lower() >= 8
    cp_hi = (4 * (-16 / F(ey_hi)).exp()).upper()           # CP <= 4 exp(-2 p_y/E_y), p_y >= 8
    cp_hi = arb(cp_hi)
    m_lo = F(Fr(1, 4))
    m_hi = m_lo + cp_hi / (2 * F(ey_lo))
    aH = lambda m: 2 + 3 * m - 2 * m / (3 + m)
    assert (3 - 6 / (3 + m_lo) ** 2) > 0                     # a_H increasing for m >= 1/4
    q = Fr(1, 4)
    assert 2 * (2 + 3 * q - 2 * q / (3 + q)) == Fr(135, 26)      # exact: 2 a_H(1/4) = 135/26
    kh_hi = 2 * aH(m_hi) / (1 - cp_hi)
    lo = Fr(135, 26)
    hi = Fr(135, 26) + Fr(1, 10**13)
    assert kh_hi < F(hi), 'kappa_H upper bound'
    t_lo, t_hi = (1 / F(ez_hi)).tanh(), (1 / F(ez_lo)).tanh()   # t decreasing in E_z
    eh = arb(F(lo)).union(arb(kh_hi)) / t_lo.union(t_hi)
    ez = F(ez_lo).union(F(ez_hi))
    t = (1 / ez).tanh()
    deh = arb(F(lo)).union(kh_hi) * (1 - t * t) / (ez * ez * t * t)
    assert deh > 0
    out = dict(box=C.describe()['box'], kappa_H=[str(lo), str(hi)], kappa_H_upper_arb=kh_hi.str(30),
               CP_upper=cp_hi.str(10), e_H=[eh.lower().str(20, radius=False), eh.upper().str(20, radius=False)],
               de_H_dEz=[deh.lower().str(12, radius=False), deh.upper().str(12, radius=False)],
               third_eigenvalue_upper=(-(3 + m_lo)).str(10),
               nondegeneracy='Proposition W (hopf/NORMAL_FORM.md, nf_box.json) covers W = [2/5, 23/50] x '
                             '[429/1000, 431/1000], which contains this box: l1 > 0, l2 < 0, Re lambda\' > 0')
    assert F(Fr(429, 1000)) <= F(ez_lo) and F(ez_hi) <= F(Fr(431, 1000)) and Fr(2, 5) <= ey_lo and ey_hi <= Fr(23, 50)
    json.dump(out, open(os.path.join(C.OUT, 'hopf_surface.json'), 'w'), indent=1)
    print(json.dumps(out, indent=1))
    print('W_HOPF_SURFACE_PASS')


if __name__ == '__main__':
    main()
