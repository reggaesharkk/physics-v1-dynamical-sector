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
E_y-derivative (implicit differentiation of (10 - p_y)/2 = tanh(p_y/E_y)):
  p_y' = CP p_y/(E_y^2 (1/2 + CP/E_y)),  TP' = -p_y'/2,  CP' = TP p_y',
  m' = CP'/(2 E_y) - CP/(2 E_y^2),  a_H' = (3 - 6/(3+m)^2) m',
  d kappa_H/d E_y = 2 a_H'/TP + a_H p_y'/TP^2,
enclosed with CP in [0, CP+], TP in [1 - CP+, 1], p_y in [8, 8 + 1e-14].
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


def lo_str(x, n):
    """n-digit decimal <= the lower endpoint of the positive ball x (n-digit
    rounding has relative error <= 5e-n < 10^(1-n))."""
    assert x > 0
    return (x.lower() * (1 - arb(10) ** (1 - n))).lower().str(n, radius=False)


def hi_str(x, n):
    """n-digit decimal >= the upper endpoint of the positive ball x."""
    assert x > 0
    return (x.upper() * (1 + arb(10) ** (1 - n))).upper().str(n, radius=False)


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
    ey = F(ey_lo).union(F(ey_hi))
    CPb = arb(0).union(cp_hi)
    TPb = (1 - cp_hi).union(arb(1))
    pyb = arb(8).union(arb(8) + arb(1) / 10**14)
    mb = m_lo.union(m_hi)
    dp = CPb * pyb / (ey * ey * (arb(1) / 2 + CPb / ey))
    dcp = TPb * dp
    dm = dcp / (2 * ey) - CPb / (2 * ey * ey)
    daH = (3 - 6 / (3 + mb) ** 2) * dm
    dkh = 2 * daH / TPb + aH(mb) * dp / (TPb * TPb)
    dkh_abs = max(abs(dkh.lower()), abs(dkh.upper()))
    assert dkh_abs < arb(10) ** -11
    out = dict(box=C.describe()['box'], kappa_H=[str(lo), str(hi)], kappa_H_upper_arb=kh_hi.str(30),
               CP_upper=hi_str(cp_hi, 10), e_H=[lo_str(eh, 20), hi_str(eh, 20)],
               de_H_dEz=[lo_str(deh, 12), hi_str(deh, 12)],
               dkappa_H_dEy_abs_upper=hi_str(arb(dkh_abs), 6),
               third_eigenvalue_upper=(-(3 + m_lo)).str(10),
               nondegeneracy='Proposition W (hopf/NORMAL_FORM.md, nf_box.json) covers W = [2/5, 23/50] x '
                             '[429/1000, 431/1000], which contains this box: l1 > 0, l2 < 0, Re lambda\' > 0')
    # exact comparison of the rational box ends (arb balls of 429/1000 overlap, FAILED.md W17)
    assert Fr(2, 5) <= Fr(ey_lo) and Fr(ey_hi) <= Fr(23, 50)
    if not (Fr(429, 1000) <= Fr(ez_lo) and Fr(ez_hi) <= Fr(431, 1000)):
        # beyond W: the same nondegeneracy computation over the E_z range of nf_ext.json
        # (nf_box_ext.py, Proposition W-ext in WIDTHS.md)
        X = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'nf_ext.json')))
        assert X['failing'] == 0 and X['E_y'] == ['2/5', '23/50']
        assert Fr(X['E_z'][0]) <= Fr(ez_lo) and Fr(ez_hi) <= Fr(X['E_z'][1])
        out['nondegeneracy'] = ('Proposition W-ext (nf_box_ext.py, nf_ext.json) covers [2/5, 23/50] x [%s, %s], '
                                'which contains this box: l1 > 0, l2 < 0, Re lambda\' > 0' % tuple(X['E_z']))
    json.dump(out, open(os.path.join(C.OUT, 'hopf_surface.json'), 'w'), indent=1)
    print(json.dumps(out, indent=1))
    print('W_HOPF_SURFACE_PASS')


if __name__ == '__main__':
    main()
