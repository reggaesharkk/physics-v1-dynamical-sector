"""Outward-rounding audit of the decimal bounds quoted in BAUTIN.md,
REPORT.md and README.md (research/bautin).

1. Registry: every certified end that the documents quote is listed in
   ends() with its exact value (from box_BA/assembly.json, bpoint.json,
   bautin_locate.json, union_U21_BA.json) and its side ('lo' = lower bound,
   'hi' = upper bound; for l1_structure.json the exact ends of its Arb
   decimal balls).  At least one outward rounding of each listed end
   (fixed point with 3-13 decimals, or scientific with 2-12 significant
   digits) must occur in a document.
2. Coincidence scan: for every listed end and every number of digits, the
   inward rounding (up for a lower end, down for an upper end), where it
   differs from the outward one, must not occur in a document, except for
   the reviewed quotations of ALLOW.
3. Quoted balls: every quotation "m ± r" of an Arb enclosure listed in
   balls() must occur and contain the recorded ball.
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
    mode = ROUND_FLOOR if side == 'lo' else ROUND_CEILING
    d = dec(q)
    short = []
    if d != 0 and abs(d).adjusted() >= 0:          # also two decimals, e.g. lambda_3 <= -3.25
        a = d.quantize(Decimal('0.01'), rounding=mode)
        short = [('−' if a < 0 else '') + str(abs(a))]
    return roundings(q, mode) + short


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
    out += [('floquet tr lower', Fr(fl['tr_lo']), 'lo'), ('floquet det upper', Fr(fl['det_hi']), 'hi'),
            ('assembly gain floor', Fr(A['gain_floor']['value']), 'lo')]
    ca = [ex(x) for x in P['C_amp']]
    out += [('sqrt C_amp', sqrt_bound(ca[0], 'lo', 6), 'lo'), ('sqrt C_amp', sqrt_bound(ca[1], 'hi', 6), 'hi')]
    # Proposition G (l1_structure.json; Arb strings, exact ends of the printed balls)
    G = json.load(open(os.path.join(HERE, 'l1_structure.json')))
    out += [('G1 c1 + 2 c2 kappa_H', arb_ends(G['G1']['c1_plus_2c2kH'])[1], 'hi'),
            ('G4 sup l1', arb_ends(G['G4']['sup_l1'])[1], 'hi'),
            ('G5 slope m', arb_ends(G['G5']['m_u'])[0], 'lo'),
            ('G5 shift bound at 23/50', arb_ends(G['G5']['shift_bound_at_23_50'])[1], 'hi'),
            ('G5 shift bound at 43/100', arb_ends(G['G5']['shift_bound_at_43_100'])[1], 'hi'),
            ('G perturbation of c_i', max(max(abs(x) for x in arb_ends(t)) for t in G['perturbation']), 'hi'),
            ('G data p_y - 8', arb_ends(G['data']['p_y'])[1] - 8, 'hi')]
    out += [('G5 A%d' % k, arb_ends(t)[1], 'hi') for k, t in enumerate(G['G5']['A'])]
    out += [('G data %s' % k, max(abs(x) for x in arb_ends(G['data'][k])), 'hi') for k in ('T1', 'T2', 'T3')]
    for k in ('l1_at_E_lo', 'l1_at_E_hi'):
        lo, hi = arb_ends(G['G3'][k])
        out += [('G3 ' + k, lo, 'lo'), ('G3 ' + k, hi, 'hi')]
    # Corollary G (bautin_curve.json)
    BC = json.load(open(os.path.join(HERE, 'bautin_curve.json')))
    out += [('curve sup l2', arb_ends(BC['sup_l2'])[1], 'hi'), ('curve sup dl1', arb_ends(BC['sup_dl1'])[1], 'hi'),
            ('curve y Taylor', max(max(abs(x) for x in arb_ends(t)) for t in BC['y_data']['Taylor']), 'hi')]
    return out


def arb_ends(t):
    """exact ends of an Arb decimal string '[m +/- r]' (the printed ball contains the computed one)"""
    t = t.strip()
    assert t[0] == '[' and t[-1] == ']', t
    body = t[1:-1]
    if '+/-' in body:
        m, r = (x.strip() for x in body.split('+/-'))
        mq, rq = (Fr(Decimal(m)) if m else Fr(0)), Fr(Decimal(r))
    else:
        mq, rq = Fr(Decimal(body)), Fr(0)
    return mq - rq, mq + rq


def quoted_number(t):
    """exact value of a quoted decimal such as '−3.3225', '3.5·10⁻¹¹' or '10⁻³⁸'"""
    t = t.replace('−', '-')
    if '10⁻' in t:
        head, e = t.split('10⁻')
        e = -int(''.join(str(SUP.index(c)) for c in e))
        head = head.rstrip('·')
        m = Fr(Decimal(head)) if head not in ('', '-') else Fr(-1 if head == '-' else 1)
        return m * Fr(10) ** e
    return Fr(Decimal(t))


def balls():
    """quotations 'm ± r' of Arb enclosures: the quoted ball must occur and contain the record"""
    G = json.load(open(os.path.join(HERE, 'l1_structure.json')))
    L = json.load(open(os.path.join(HERE, 'bautin_locate.json')))
    return [('BAUTIN.md', '0.00367466184 ± 3.3·10⁻¹²', G['l1_at_43_100']),
            ('BAUTIN.md', '0.519589117351 ± 7.0·10⁻¹³', G['at_E_B']['c0']),
            ('BAUTIN.md', '−0.113877841917 ± 8.7·10⁻¹³', G['at_E_B']['slope_terms']),
            ('BAUTIN.md', '−0.40571127543 ± 6.2·10⁻¹²', G['at_E_B']['curvature_term']),
            ('BAUTIN.md', '0.43110600924392969877958459124938234377 ± 10⁻³⁸', G['G5']['E_B_star']),
            ('BAUTIN.md', '−3.3225141482 ± 3.5·10⁻¹¹', G['at_E_B']['dl1_dEz']),
            ('BAUTIN.md', '−3.322514148 ± 3.4·10⁻¹⁰', L['at_E_B']['dl1']),
            ('BAUTIN.md', '0.20785610 ± 3.8·10⁻¹⁰', G['p_y_ratio_idealized']['43/100']),
            ('BAUTIN.md', '0.20785610 ± 3.8·10⁻¹⁰', G['p_y_ratio_idealized']['1/2']),
            ('BAUTIN.md', '−1.00967494 ± 5.4·10⁻⁹', L['at_E_B']['l2']),
            ('BAUTIN.md', '0.075818752803948 ± 3.6·10⁻¹⁶', L['at_E_B']['cross']),
            ('BAUTIN.md', '0.39223227027637 ± 2.2·10⁻¹⁵', L['at_E_B']['omega'])]


# documents may quote fewer ends than are listed; ends whose quotation is optional
OPTIONAL_PREFIX = ('column ', 'union column ', 'floquet ')
# reviewed quotations that coincide with an inward rounding of an unrelated end
# (doc, phrase): an inward-looking match lying inside the phrase is a different
# quantity (checked as a quoted ball in balls(), or unrelated to the listed end)
ALLOW = [('BAUTIN.md', 'ρ ∈ 0.20785610 ± 3.8·10⁻¹⁰'),       # radius of rho, not a column separation
         ('BAUTIN.md', 'l2 = −1.00967494 ± 5.4·10⁻⁹')]     # ball of l2 at E_B, not the sup along the curve


def allowed(doc, txt, i, j):
    for d, ph in ALLOW:
        if d != doc:
            continue
        k = txt.find(ph)
        while k != -1:
            if k <= i and j <= k + len(ph):
                return True
            k = txt.find(ph, k + 1)
    return False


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
                        if not allowed(doc, txt, i, j):
                            print('INWARD |', doc, '|', name, side, '| quoted', wrong, 'outward', right, '|', ctx)
                            bad += 1
                    seen += 1
                    i = txt.find(wrong, j)
    nb = 0
    for doc, q, rec in balls():
        m, r = q.split(' ± ')
        qm, qr = quoted_number(m), quoted_number(r)
        lo, hi = arb_ends(rec)
        if q not in DOCS[doc]:
            print('BALL NOT QUOTED |', doc, '|', q)
            bad += 1
        elif not (qm - qr <= lo and hi <= qm + qr):
            print('BALL NOT CONTAINING THE RECORD |', doc, '|', q, '|', rec)
            bad += 1
        nb += 1
    print('BA_DECIMAL_AUDIT_%s (%d inward candidates found in text, %d quoted balls, %d failures)'
          % ('PASS' if not bad else 'FAIL', seen, nb, bad))
    if bad:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
