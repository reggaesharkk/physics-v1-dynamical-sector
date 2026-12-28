"""Corollary BA-U: the union of Corollary W-U21 (research/widths) and the
Bautin box BA across the face E_z = 431041/10^6 (BAUTIN.md, Section 11).

Exact rational checks on the recorded certificates:
  * the union file of W-U21 (boxes B12 ... B25, widths/union/) covers
    [2/5, 23/50] x [429/1000, 431041/10^6]; BA covers [2/5, 23/50] x
    [431041/10^6, 4312/10^4]: same E_y range, common face, no gap or overlap;
  * the gain slab of the top box B25 and of BA coincide;
  * on the face the fold enclosures of B25 and of the first s-chart column of
    BA intersect (both contain the fold value of the face widths);
and composes, in the gain e = kappa/tanh(1/E_z) as well (Arb, outward):
  * per BA column below the Bautin bracket: e_F and e_H - e_F;
  * the uniform scaling bounds of BA in e: for E_z < E_B,
    e_H - e_F in [C_lo, C_hi] (E_B - E_z)^2 / t with t = tanh(1/E_z).
Usage: python bunion.py  -> union_U21_BA.json, prints BA_UNION_PASS
"""
import json, os, sys
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
WU = os.path.join(HERE, '..', 'widths', 'union',
                  'union_B12_B11_B10_B9_B8_B2_B3_B4_B13_B14_B15_B16_B17_B18_B19_B20_B21_B22_B23_B24_B25.json')
from flint import arb, ctx                # noqa: E402
ctx.prec = 256


def need(c, *m):
    if not c:
        raise AssertionError(' '.join(str(x) for x in m))


def F2a(q):
    return arb(q.numerator) / q.denominator


def lo_str(x):
    return x.lower().str(12, radius=False)


def hi_str(x):
    return x.upper().str(12, radius=False)


def exact(a):
    m, e = a.man_exp()
    m, e = int(m), int(e)
    return Fr(m * 2 ** e) if e >= 0 else Fr(m, 2 ** (-e))


def dec_round(q, up, digits=12):
    """q rounded to `digits` significant decimal digits, down (up=False) or up,
    by exact integer arithmetic; returned as a decimal string."""
    if q == 0:
        return '0'
    e = 0
    a = abs(q)
    while a >= 10:
        a /= 10
        e += 1
    while a < 1:
        a *= 10
        e -= 1
    scale = Fr(10) ** (digits - 1 - e)
    v = q * scale
    n = v.numerator // v.denominator                  # floor
    if up and n != v:
        n += 1
    r = Fr(n) / scale
    assert (r <= q) if not up else (r >= q)
    k = digits - 1 - e                                # number of decimals
    if k > 0:
        sgn = '-' if n < 0 else ''
        t = str(abs(n)).rjust(k + 1, '0')
        return '%s%s.%s' % (sgn, t[:-k], t[-k:])
    return str(n * 10 ** (-k))


def out_lo(x):
    """Decimal lower bound of the ball x (exact: <= its lower end)."""
    return dec_round(exact(x.lower()), False)


def out_hi(x):
    return dec_round(exact(x.upper()), True)


def main(U=None, A=None, log=None):
    """The three inputs default to the committed files; negative_tests_b.py
    passes corrupted copies."""
    U = U if U is not None else json.load(open(WU))
    A = A if A is not None else json.load(open(os.path.join(HERE, 'box_BA', 'assembly.json')))
    log = log if log is not None else open(os.path.join(HERE, 'box_BA', 'logs', 'assembly.log')).read()
    need('BA_ASSEMBLY_PASS' in log, 'BA assembly log without BA_ASSEMBLY_PASS')
    need(U['boxes'][-1] == 'B25' and U['E_z'] == ['429/1000', '431041/1000000'], 'W-U21 union file')
    need(U['E_y'] == A['box']['E_y'] == ['2/5', '23/50'], 'E_y ranges differ')
    need(A['box']['E_z'] == ['431041/1000000', '539/1250'], 'BA box record')
    need(Fr(U['E_z'][1]) == Fr(A['box']['E_z'][0]), 'no common face')
    b25 = U['per_box'][-1]
    need(b25['tag'] == 'B25' and b25['E_z'][1] == '431041/1000000', 'B25 entry')
    need(b25['kappa_slab'] == A['kappa'], 'slabs of B25 and BA differ')
    col0 = A['s_chart']['per_column'][0]
    need(col0['E_z'][0] == '431041/1000000' and 'kappa_F' in col0, 'first BA column')
    kb = [Fr(x) for x in b25['kappa_F']]
    ka = [Fr(x) for x in col0['kappa_F']]
    lo, hi = max(kb[0], ka[0]), min(kb[1], ka[1])
    need(lo <= hi, 'fold enclosures disjoint on the face')
    El, Eh = (Fr(x) for x in A['bautin']['E_B_closed_form'])
    a, b = (Fr(x) for x in A['bautin']['E_B_direct'])
    kH = (Fr(135, 26), Fr(135, 26) + Fr(1, 10**13))
    cols = []
    for c in A['s_chart']['per_column']:
        if 'kappa_F' not in c:
            continue
        E0, E1 = (Fr(x) for x in c['E_z'])
        t = (1 / F2a(E1)).tanh().union((1 / F2a(E0)).tanh())          # t decreasing in E_z
        kF = [Fr(x) for x in c['kappa_F']]
        sep = [Fr(x) for x in c['sep']]
        need(sep[0] > 0, 'separation not positive in column', c['E_z'])
        eF = F2a(kF[0]).union(F2a(kF[1])) / t
        se = F2a(sep[0]).union(F2a(sep[1])) / t
        cols.append(dict(E_z=c['E_z'], kappa_F=c['kappa_F'], sep_kappa=c['sep'],
                         e_F=[out_lo(eF), out_hi(eF)], sep_e=[out_lo(se), out_hi(se)]))
    cs = [Fr(x) for x in A['s_chart']['sep_constant']]
    t_all = (1 / F2a(Fr(4312, 10**4))).tanh().union((1 / F2a(Fr(431041, 10**6))).tanh())
    ce = F2a(cs[0]).union(F2a(cs[1])) / t_all
    out = dict(boxes=U['boxes'] + ['BA'], E_y=U['E_y'], E_z=[U['E_z'][0], A['box']['E_z'][1]],
               face=dict(E_z='431041/1000000', boxes=['B25', 'BA'], kappa_F_at_face=[str(lo), str(hi)],
                         kappa_F_at_face_float=[float(lo), float(hi)]),
               kappa_top=U['kappa_top'], kappa_low_BA=A['kappa'][0],
               bautin_bracket_closed_form=[str(El), str(Eh)], bautin_bracket_direct=[str(a), str(b)],
               W_U21=dict(kappa_F=U['kappa_F'], sep_kappa=U['sep_kappa'], sep_e=U['sep_e'],
                          dkappaF_dEz=U['dkappaF_dEz']),
               BA_columns_below_bracket=cols,
               BA_sep_constant_kappa=A['s_chart']['sep_constant'],
               BA_sep_constant_e=[out_lo(ce), out_hi(ce)],
               BA_amp_constant=A['s_chart']['amp_constant'])
    return out


if __name__ == '__main__':
    out = main()
    json.dump(out, open(os.path.join(HERE, 'union_U21_BA.json'), 'w'), indent=1)
    print(json.dumps(dict((k, out[k]) for k in ('E_z', 'face', 'bautin_bracket_direct', 'BA_sep_constant_e')),
                     indent=1))
    print('BA_UNION_PASS')
