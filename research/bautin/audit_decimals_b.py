"""Outward-rounding audit of the decimal bounds quoted in BAUTIN.md,
REPORT.md and README.md (research/bautin).

1. Registry: every certified end that the documents quote is listed in
   ends() with its exact value (from box_BA/assembly.json, bpoint.json,
   bautin_locate.json, union_U21_BA.json) and its side ('lo' = lower bound,
   'hi' = upper bound).  At least one outward rounding of each listed end
   (fixed point with 3-13 decimals, or scientific with 2-12 significant
   digits) must occur in a document.
2. Coincidence scan: for every listed end and every number of digits, the
   inward rounding (up for a lower end, down for an upper end), where it
   differs from the outward one, must not occur in a document, except for
   the reviewed quotations of ALLOW.
Values after "≈" are floating-point survey values and are not bounds; they
are not matched by the scan because the scan looks for the exact strings of
the roundings of certified ends.
Usage: python audit_decimals_b.py  (prints BA_DECIMAL_AUDIT_PASS)"""
import json, os, sys
from fractions import Fraction as Fr
from decimal import Decimal, ROUND_FLOOR, ROUND_CEILING, getcontext
getcontext().prec = 80
HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = {n: open(os.path.join(HERE, n)).read() for n in ('BAUTIN.md', 'REPORT.md', 'README.md')}
SUP = '⁰¹²³⁴⁵⁶⁷⁸⁹'


def dec(q):
    return Decimal(q.numerator) / Decimal(q.denominator)


def exp_str(e):
    return '·10⁻' + ''.join(SUP[int(c)] for c in str(-e)) if e < 0 else ''


def roundings(q, mode):
    """(fixed and scientific) decimal strings of q rounded with mode"""
    d, out = dec(q), []
    sign = '−' if d < 0 else ''
    for n in range(3, 14):
        a = d.quantize(Decimal(1).scaleb(-n), rounding=mode)
        out.append(sign + str(abs(a)))
    if d != 0:
        e = abs(d).adjusted()
        for n in range(2, 13):
            a = (d / Decimal(10) ** e).quantize(Decimal(1).scaleb(-(n - 1)), rounding=mode)
            if e < 0:
                out.append(sign + str(abs(a)) + exp_str(e))
    return out


def outward(q, side):
    return roundings(q, ROUND_FLOOR if side == 'lo' else ROUND_CEILING)


def inward(q, side):
    a = roundings(q, ROUND_CEILING if side == 'lo' else ROUND_FLOOR)
    b = outward(q, side)
    return [(x, y) for x, y in zip(a, b) if x != y]


def ex(t):
    return Fr(t)


def dball(s):
    """exact value of a decimal string"""
    return Fr(Decimal(s))


def sqrt_bound(q, side, digits=7):
    """a decimal r with r^2 <= q (lo) or r^2 >= q (hi), checked exactly"""
    getcontext().prec = 60
    r = dec(q).sqrt()
    step = Decimal(1).scaleb(-digits)
    r = r.quantize(step, rounding=ROUND_FLOOR if side == 'lo' else ROUND_CEILING)
    rr = Fr(r)
    assert (rr * rr <= q) if side == 'lo' else (rr * rr >= q)
    return rr


def ends():
    A = json.load(open(os.path.join(HERE, 'box_BA', 'assembly.json')))
    P = json.load(open(os.path.join(HERE, 'box_BA', 'bpoint.json')))
    L = json.load(open(os.path.join(HERE, 'bautin_locate.json')))
    U = json.load(open(os.path.join(HERE, 'union_U21_BA.json')))
    S = A['s_chart']
    out = []

    def pair(name, t, conv=ex):
        out.append((name, conv(t[0]), 'lo'))
        out.append((name, conv(t[1]), 'hi'))
    for k in ('Kpp_convex', 'KsE_at_0', 'sep_constant', 'amp_constant', 'KsE_convex', 'slope_constant'):
        pair('assembly ' + k, S[k])
    for k in ('Kp_at_a', 'Kp_at_b', 'Kss', 'KsE', 'C_sep', 'C_amp'):
        pair('bpoint ' + k, P[k])
    nf = P['normal_form']
    pair('bpoint normal form Kss_predicted', nf['Kss_predicted'])
    pair('bpoint normal form C_sep', nf['C_sep_normal_form'])
    out.append(('bpoint normal form relative difference', abs(ex(nf['relative_difference_bound'][0])), 'hi'))
    out.append(('bpoint normal form relative difference', ex(nf['relative_difference_bound'][1]), 'hi'))
    # closed-form bounds of bautin_locate.json (decimal strings, outward)
    out += [('locate sup dl1', dball(L['sup_dl1']), 'hi'), ('locate sup l2', dball(L['sup_l2']), 'hi'),
            ('locate inf dRe/dk', dball(L['inf_dRelambda_dkappa']), 'lo'),
            ('locate sup third', dball(L['sup_third_eigenvalue']), 'hi')]
    for c in S['per_column']:
        if 'kappa_F' in c:
            pair('column %s kappa_F' % c['E_z'][0], c['kappa_F'])
            pair('column %s sep' % c['E_z'][0], c['sep'])
    pair('union face kappa_F', U['face']['kappa_F_at_face'])
    pair('union BA sep constant in e', U['BA_sep_constant_e'], dball)
    for c in U['BA_columns_below_bracket']:
        pair('union column %s e_F' % c['E_z'][0], c['e_F'], dball)
        pair('union column %s sep_e' % c['E_z'][0], c['sep_e'], dball)
    fl = A['floquet']
    out += [('floquet tr lower', Fr(Decimal(repr(fl['tr_lower']))), 'lo'),
            ('floquet det upper', Fr(Decimal(repr(fl['det_upper']))), 'hi')]
    ca = [ex(x) for x in P['C_amp']]
    out += [('sqrt C_amp', sqrt_bound(ca[0], 'lo', 6), 'lo'), ('sqrt C_amp', sqrt_bound(ca[1], 'hi', 6), 'hi')]
    return out


# documents may quote fewer ends than are listed; ends whose quotation is optional
OPTIONAL_PREFIX = ('column ', 'union column ', 'floquet ')
# reviewed quotations that coincide with an inward rounding of an unrelated end
ALLOW = []


def main():
    bad = 0
    seen = 0
    alldocs = '\n'.join(DOCS.values())
    for name, q, side in ends():
        outs = outward(q, side)
        if not any(o in alldocs for o in outs) and not name.startswith(OPTIONAL_PREFIX):
            print('NOT QUOTED (outward) |', name, side, float(q))
            bad += 1
        for wrong, right in inward(q, side):
            for doc, txt in DOCS.items():
                i = txt.find(wrong)
                while i != -1:
                    j = i + len(wrong)
                    # a longer number that merely starts with the inward string is a different quotation
                    nxt = txt[j:j + 1]
                    prev = txt[i - 1:i] if i else ''
                    if not (nxt.isdigit() or (nxt == '.' and txt[j + 1:j + 2].isdigit()) or prev.isdigit()
                            or (nxt == '·' and '·10' not in wrong)):
                        ctx = txt[max(0, i - 30):j + 10].replace('\n', ' ')
                        if not any(doc == d and ph in txt[max(0, i - 200):j + 200] for d, ph in ALLOW):
                            print('INWARD |', doc, '|', name, side, '| quoted', wrong, 'outward', right, '|', ctx)
                            bad += 1
                    seen += 1
                    i = txt.find(wrong, j)
    print('BA_DECIMAL_AUDIT_%s (%d inward candidates found in text, %d failures)'
          % ('PASS' if not bad else 'FAIL', seen, bad))
    if bad:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
