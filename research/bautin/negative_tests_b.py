"""Hostile controls for the Bautin-box assembly and soundness probes for the
new certificate mechanisms (REPORT.md, Section 9).

Each corruption is applied to a temporary copy of every ledger the assembly
reads (exterior strips, physical cells, cone parts, delta-chart, s-chart
cells, s-joins, E-joins, point jets, Floquet bounds, the closed-form Bautin
bracket); bassemble.main must reject it.  The union corruptions alter the
inputs of bunion.py; bunion.main must reject each.  The probes rerun the validated
procedures with deliberately wrong inputs and must not certify the false
statement.  Prints BA_NEGATIVE_PASS.
Usage: BOX_TAG=BA python negative_tests_b.py [--no-probes]
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wconfig as C                       # noqa: E402
import copy, json, shutil, tempfile       # noqa: E402
from fractions import Fraction as Fr      # noqa: E402
import bassemble as A                     # noqa: E402
from wslab import NCONE, K_LO, K_TOP      # noqa: E402

JSON = ('exterior_ledger.json', 'cells_ledger.json', 'bchart_ledger.json', 'schart_ledger.json',
        'bpoint.json', 'floquet_b.json')
JSONL = ('schart_joins.jsonl', 'schart_ejoins.jsonl') + tuple(
    os.path.basename(C.cone_part_path(k)) for k in range(NCONE))
LOC = 'bautin_locate.json'


def load():
    L = {f: json.load(open(os.path.join(C.OUT, f))) for f in JSON}
    for f in JSONL:
        L[f] = [json.loads(l) for l in open(os.path.join(C.OUT, f))]
    L[LOC] = json.load(open(os.path.join(HERE, LOC)))
    return L


def rejects(L):
    d = tempfile.mkdtemp()
    try:
        for f, v in L.items():
            with open(os.path.join(d, f), 'w') as h:
                if f in JSONL:
                    h.write(''.join(json.dumps(q) + '\n' for q in v))
                else:
                    json.dump(v, h)
        try:
            A.main(d, loc_path=os.path.join(d, LOC))
        except AssertionError as ex:
            return True, str(ex)[:80]
        except (KeyError, OSError, ValueError, ZeroDivisionError, ArithmeticError, IndexError) as ex:
            return True, 'unreadable or missing entry: %s %s' % (type(ex).__name__, str(ex)[:50])
        return False, 'accepted'
    finally:
        shutil.rmtree(d)


def dz(L):
    return sorted(L['bchart_ledger.json']['leaves'], key=lambda r: Fr(r['d0']))


def uniq(L):
    return [r for r in dz(L) if r['status'] == 'UNIQUE']


def link_index(L):
    z = dz(L)
    return max(i for i, r in enumerate(z) if r['status'] == 'UNIQUE') + 1


def cols(L):
    out = {}
    for r in L['schart_ledger.json']['leaves']:
        out.setdefault(r['E0'], []).append(r)
    for k in out:
        out[k].sort(key=lambda r: Fr(r['s0']))
    return [out[k] for k in sorted(out, key=Fr)]


def widen(t, by):
    """[lo, hi] -> [lo - by, hi + by] (recorded pairs)."""
    return [str(Fr(t[0]) - by), str(Fr(t[1]) + by)]


def shift(t, by):
    return [str(Fr(t[0]) + by), str(Fr(t[1]) + by)]


def corruptions():
    out = []

    def add(name):
        def deco(f):
            out.append((name, f))
            return f
        return deco

    # ---- global pieces
    @add('exterior strip status OPEN')
    def _(L):
        L['exterior_ledger.json']['leaves'][7]['status'] = 'OPEN'

    @add('exterior gap')
    def _(L):
        lv = sorted(L['exterior_ledger.json']['leaves'], key=lambda r: Fr(r['y0']))
        lv[11]['y1'] = str(Fr(lv[11]['y1']) - Fr(1, 10**9))

    @add('kappa slab altered in the exterior ledger')
    def _(L):
        L['exterior_ledger.json']['box']['kappa'][1] = str(K_TOP + Fr(1, 10**7))

    @add('physical cell relabelled OPEN')
    def _(L):
        L['cells_ledger.json']['leaves'][-1]['status'] = 'OPEN'

    @add('physical cell removed')
    def _(L):
        L['cells_ledger.json']['leaves'].pop(4)

    @add('cone part truncated')
    def _(L):
        f = os.path.basename(C.cone_part_path(0))
        L[f] = L[f][:-1]

    # ---- delta-chart
    @add('delta leaf relabelled OPEN')
    def _(L):
        uniq(L)[5]['status'] = 'OPEN'

    @add('delta leaf removed (gap)')
    def _(L):
        z = dz(L)
        L['bchart_ledger.json']['leaves'] = [r for r in z if r is not z[9]]

    @add('delta-chart top lowered')
    def _(L):
        L['bchart_ledger.json']['top'] = str(Fr(L['bchart_ledger.json']['top']) - Fr(1, 10**6))

    @add('delta Krawczyk image not inside U')
    def _(L):
        r = uniq(L)[3]
        r['K_out'][2] = widen(r['U_exact'][2], Fr(1, 10**12))

    @add('delta end enclosure outside U')
    def _(L):
        r = uniq(L)[4]
        r['K_ends_out'][0][0] = widen(r['U_exact'][0], Fr(1, 10**12))

    @add('delta join broken (right end enclosure outside the next U0)')
    def _(L):
        z = dz(L)
        i = link_index(L) // 2
        nxt = z[i + 1]
        z[i]['K_ends_out'][1][1] = shift(nxt['U0_exact'][1], Fr(1, 10**3))

    @add('EXCLUDED leaf before DELTA_LINK')
    def _(L):
        r = uniq(L)[2]
        r['status'] = 'EXCLUDED'

    @add('UNIQUE leaf far beyond the s-chart reach (DELTA_LINK moved out)')
    def _(L):
        z = dz(L)
        r = [q for q in z if q['status'] == 'OUTSIDE' and Fr(q['d0']) > Fr(4, 100)][0]
        r['status'] = 'UNIQUE'

    @add('OUTSIDE leaf gain moved into the slab')
    def _(L):
        r = [q for q in dz(L) if q['status'] == 'OUTSIDE'][-1]
        r['K_out'][2] = [str(K_LO), str(K_TOP)]

    @add('det B not positive')
    def _(L):
        uniq(L)[6]['detB_out'] = ['-1/1000', '1/1000']

    @add('slab not inside U0')
    def _(L):
        r = uniq(L)[7]
        r['U0_exact'][2] = [str(K_LO + Fr(1, 10**8)), r['U0_exact'][2][1]]

    @add('return window outside U0')
    def _(L):
        r = uniq(L)[8]
        r['U0_exact'][1] = [r['U0_exact'][1][1], str(Fr(r['U0_exact'][1][1]) + 1)]

    # ---- s-chart cells
    @add('CONVEX cell with K\'\' lower bound negative')
    def _(L):
        r = [q for q in cols(L)[0] if q['status'] == 'CONVEX'][3]
        r['Kpp'] = ['-1/1000', r['Kpp'][1]]

    @add('INC cell with K\' lower bound negative')
    def _(L):
        r = [q for q in cols(L)[2] if q['status'] == 'INC'][2]
        r['Kp'] = ['-1/10000000', r['Kp'][1]]

    @add('s-cell removed (gap in a column)')
    def _(L):
        r = cols(L)[1][5]
        L['schart_ledger.json']['leaves'] = [q for q in L['schart_ledger.json']['leaves'] if q is not r]

    @add('s-cell OPEN')
    def _(L):
        cols(L)[3][2]['status'] = 'OPEN'

    @add('column word CONVEX after INC')
    def _(L):
        r = [q for q in cols(L)[4] if q['status'] == 'INC'][3]
        r['status'] = 'CONVEX'

    @add('d delta/d rho not positive')
    def _(L):
        cols(L)[5][1]['ddelta_drho'] = ['-1/1000', '1']

    @add('crossing slope not positive')
    def _(L):
        cols(L)[6][2]['c'] = ['-1/1000', '1']

    @add('flight time not positive (Delta T too large)')
    def _(L):
        r = cols(L)[7][3]
        r['K'][4] = ['-1000', '1000']

    @add("fold-gain floor below K_LO (a CONVEX K'' lower bound reduced to 10^-7)")
    def _(L):
        r = [q for q in cols(L)[8] if q['status'] == 'CONVEX'][1]
        r['Kpp'] = ['1/10000000', r['Kpp'][1]]

    @add('fold-gain floor below K_LO (a K_sE(0) upper bound raised to 10^4)')
    def _(L):
        r = cols(L)[8][0]
        r['KsE'] = [r['KsE'][0], '10000']

    @add('s-cell Krawczyk image not inside its box')
    def _(L):
        r = cols(L)[9][4]
        r['K'][0] = widen(r['Y'][0], Fr(1, 10**15))

    @add('centre zero not inside the cell box')
    def _(L):
        r = cols(L)[10][2]
        r['K_centre'][3] = widen(r['Y'][3], Fr(1, 10**15))

    @add('s-cell box record not rational')
    def _(L):
        cols(L)[11][1]['Y'][2] = ['0.5x', '1']

    @add('columns do not start at the face 431041/10^6')
    def _(L):
        L['schart_ledger.json']['E_cols'][0] = '431042/1000000'

    @add('kappa_H not in the s = 0 gain enclosure (narrowed inside the cell box)')
    def _(L):
        r = cols(L)[12][0]
        k = Fr(135, 26)
        r['K'][5] = [str(k + Fr(1, 10**9)), str(k + Fr(2, 10**9))]

    @add('K_sE not positive at s = 0')
    def _(L):
        cols(L)[13][0]['KsE'] = ['-1/100', '30']

    @add('K_sE not positive on a CONVEX cell away from s = 0')
    def _(L):
        r = [q for q in cols(L)[15] if q['status'] == 'CONVEX'][2]
        r['KsE'] = ['-1/1000', r['KsE'][1]]

    @add('s-chart does not reach DELTA_LINK')
    def _(L):
        c = cols(L)[14]
        c[-1]['K'][1] = [c[-1]['K'][1][0], '1']

    # ---- joins
    @add('s-join removed')
    def _(L):
        L['schart_joins.jsonl'].pop(17)

    @add('s-join box differs from the cell box')
    def _(L):
        q = L['schart_joins.jsonl'][23]
        q['Ya'] = q['Yb']

    @add('s-join image not inside the cell boxes')
    def _(L):
        q = L['schart_joins.jsonl'][31]
        q['K'][1] = widen(q['Y'][1], Fr(1, 10**15))

    @add('E-join removed')
    def _(L):
        L['schart_ejoins.jsonl'].pop(4)

    @add('E-join image outside the first cell of the column below')
    def _(L):
        q = L['schart_ejoins.jsonl'][6]
        q['K'][0] = widen(q['Ya'][0], Fr(1, 10**15))

    # ---- anchor and Bautin bracket
    @add('anchor: first s-cell slope outside the first U0')
    def _(L):
        r = cols(L)[0][0]
        r['c'] = shift(r['c'], Fr(1, 10))

    @add('K\'(0; a) not negative')
    def _(L):
        L['bpoint.json']['Kp_at_a'] = ['-1/10000000000', '1/10000000000']

    @add('K\'(0; b) not positive')
    def _(L):
        L['bpoint.json']['Kp_at_b'] = ['-1/10000000000', '1/10000000000']

    @add('direct bracket does not contain the closed-form bracket')
    def _(L):
        L[LOC]['bracket']['E_lo'] = str(Fr(L['bpoint.json']['a']) - Fr(1, 10**12))

    @add('bpoint zero at a outside the first s-cell box')
    def _(L):
        bp = L['bpoint.json']
        bp['K_box_a'][3] = shift(bp['K_box_a'][3], Fr(1, 10))
        bp['Y_a'][3] = widen(bp['K_box_a'][3], Fr(1, 10**6))

    @add('bpoint jet zeros outside the first s-cell box')
    def _(L):
        bp = L['bpoint.json']
        bp['K_box_ab'][5] = shift(bp['K_box_ab'][5], Fr(1, 10**4))
        bp['Y_ab'][5] = widen(bp['K_box_ab'][5], Fr(1, 10**6))

    # ---- Floquet
    @add('Floquet entry removed')
    def _(L):
        L['floquet_b.json'].pop(3)

    @add('Floquet determinant bound not below 1 (piece and entry consistent)')
    def _(L):
        q = L['floquet_b.json'][5]
        q['pieces'][0]['det_out'][1] = '1000000001/1000000000'
        q['det_hi'] = str(max(Fr(u['det_out'][1]) for u in q['pieces']))

    @add('Floquet trace bound not positive (piece and entry consistent)')
    def _(L):
        q = L['floquet_b.json'][6]
        q['pieces'][0]['tr_out'][0] = '-1/1000'
        q['tr_lo'] = str(min(Fr(u['tr_out'][0]) for u in q['pieces']))

    @add('Floquet c-range differs from the Krawczyk image of the leaf')
    def _(L):
        q = L['floquet_b.json'][7]
        lo, hi = (Fr(v) for v in q['c'])
        q['c'] = [str(lo + (hi - lo) / 4), str(hi)]

    @add('Floquet pieces do not tile the leaf')
    def _(L):
        q = L['floquet_b.json'][8]
        u = q['pieces'][-1]
        u['b'] = str((Fr(u['a']) + Fr(u['b'])) / 2)

    @add('Floquet entry attached to the wrong leaf end')
    def _(L):
        q = L['floquet_b.json'][9]
        q['d1'] = str((Fr(q['d0']) + Fr(q['d1'])) / 2)
    return out


def union_corruptions():
    """Corruptions of the inputs of bunion.py (W-U21 union file, BA assembly,
    assembly log): bunion.main must reject each."""
    out = []

    def add(name):
        def deco(f):
            out.append((name, f))
            return f
        return deco

    @add('W-U21 union file does not end with B25')
    def _(U, A, g):
        U['boxes'][-1] = 'B24'
        return U, A, g

    @add('gap between W-U21 and BA (BA starts above the face)')
    def _(U, A, g):
        A['box']['E_z'][0] = '431042/1000000'
        return U, A, g

    @add('E_y ranges differ')
    def _(U, A, g):
        A['box']['E_y'] = ['2/5', '11/25']
        return U, A, g

    @add('slab of B25 differs from the BA slab')
    def _(U, A, g):
        U['per_box'][-1]['kappa_slab'] = [U['per_box'][-1]['kappa_slab'][0], '51923105/10000000']
        return U, A, g

    @add('fold enclosures of B25 and of the first BA column disjoint on the face')
    def _(U, A, g):
        c = A['s_chart']['per_column'][0]
        c['kappa_F'] = shift(c['kappa_F'], Fr(1, 10**6))
        return U, A, g

    @add('first BA column without a fold enclosure')
    def _(U, A, g):
        A['s_chart']['per_column'][0].pop('kappa_F')
        return U, A, g

    @add('separation not positive in a BA column')
    def _(U, A, g):
        c = [q for q in A['s_chart']['per_column'] if 'sep' in q][-1]
        c['sep'] = ['-1/1000000000', c['sep'][1]]
        return U, A, g

    @add('assembly log without BA_ASSEMBLY_PASS')
    def _(U, A, g):
        return U, A, g.replace('BA_ASSEMBLY_PASS', '')
    return out


def union_rejects(U, A, g):
    import bunion as BU
    try:
        BU.main(U, A, g)
    except AssertionError as ex:
        return True, str(ex)[:80]
    except (KeyError, ValueError, IndexError, ZeroDivisionError) as ex:
        return True, 'unreadable or missing entry: %s %s' % (type(ex).__name__, str(ex)[:50])
    return False, 'accepted'


def probes():
    """Validated procedures with wrong inputs: must not certify the false claim."""
    import schart as SC
    import schart_run as R
    import bpoint as BP
    res = []
    # P1: an INC label claimed below the Bautin surface at s = 0 (there K' < 0)
    rec = R.cell(dict(E0='431041/1000000', E1='431050/1000000', s0='0', s1='1/500000', kind='I'))
    res.append(('INC label claimed where K\'(0) < 0 is not certified', rec['status'] == 'OPEN', rec['status']))
    # P2: a Bautin bracket placed entirely below E_B: K'(0; b') > 0 must fail
    loc = json.load(open(os.path.join(HERE, LOC)))
    bq = Fr(loc['bracket']['E_lo']) - Fr(1, 10**7)
    P = BP.point_jets(bq, bq)
    res.append(('bracket end below E_B does not certify K\'(0) > 0', not bool(P['Ks'] > 0),
                SC.bounds(P['Ks'])))
    # P3: replay of an s-cell with its recorded box displaced: rejected
    r = json.load(open(os.path.join(C.OUT, 'schart_ledger.json')))['leaves'][40]
    q = copy.deepcopy(r)
    q['Y'][1] = shift(q['Y'][1], Fr(1, 10**3))
    ok, info = R.replay_cell(q)
    res.append(('replay with a displaced recorded box is rejected', not ok, str(info)[:60]))
    # P5: the closed-form locator does not certify a zero of l1 in a bracket
    # placed below E_B (l1 > 0 at both ends there)
    import bautin_locate as BL
    Ey = BL.ball(*BL.EY)
    E1 = Fr(loc['bracket']['E_lo']) - Fr(2, 10**9)
    E2 = Fr(loc['bracket']['E_lo']) - Fr(1, 10**9)
    c1, c2 = BL.coefficients(Ey, BL.qb(E1)), BL.coefficients(Ey, BL.qb(E2))
    res.append(('closed-form sign change not certified on a bracket below E_B',
                not (c1['l1'] > 0 and c2['l1'] < 0), 'l1 > 0 at both ends: %s' % bool(c1['l1'] > 0 and c2['l1'] > 0)))
    # P6-P8: Proposition G with wrong inputs
    import l1_structure as G
    for name, kw in (('exact coefficient c0 changed by one unit is not confirmed',
                      dict(num=(G.NUM[0] + 1,) + tuple(G.NUM[1:]))),
                     ('sign change of the invariant l1 not certified on a bracket below E_B',
                      dict(bracket=(Fr(loc['bracket']['E_lo']) - Fr(2, 10**9), Fr(loc['bracket']['E_lo']) - Fr(1, 10**9)))),
                     ('sign change of the invariant l1 not certified on a bracket above E_B',
                      dict(bracket=(Fr(loc['bracket']['E_hi']) + Fr(1, 10**9), Fr(loc['bracket']['E_hi']) + Fr(2, 10**9))))):
        try:
            G.main(**kw)
            res.append((name, False, 'certified'))
        except AssertionError as ex:
            res.append((name, True, str(ex)[:60]))
    import bautin_curve as BCV
    from flint import arb as _arb
    Eh = Fr(loc['bracket']['E_hi'])
    for name, kw in (('Bautin curve evaluated on a bracket 10^-9 above E_hi (no zero of l1) is rejected',
                      dict(bracket=(Eh + Fr(1, 10**9), Eh + Fr(2, 10**9)))),
                     ('Bautin curve with a wrong y-gate slope T\' = 1/100 is rejected',
                      dict(yc_override=[_arb(Fr(1, 100).numerator) / 100] + BCV.ydata5()[1][1:]))):
        try:
            BCV.main(**kw)
            res.append((name, False, 'certified'))
        except AssertionError as ex:
            res.append((name, True, str(ex)[:60]))
    try:
        G.bautin_ideal(offset=G.qb(Fr(1, 10**50)))
        res.append(('interval Newton ball displaced by 10^-50 from the idealized Bautin root is rejected', False, 'certified'))
    except AssertionError as ex:
        res.append(('interval Newton ball displaced by 10^-50 from the idealized Bautin root is rejected', True, str(ex)[:60]))
    # P4: a delta-chart cell given a slab of gains strictly below the fold
    # surface (kappa_F >= kappa_H - 9.2e-8 on the box, BAUTIN.md Section 9), where
    # no cycle exists.  The gain enclosures of the delta-chart over a leaf x BA
    # are about +-1.3e-6 wide around kappa_H (FAILED.md B24), so
    # (a) a slab more than that below kappa_H must be excluded (OUTSIDE or
    #     EXCLUDED), and
    # (b) a slab inside that resolution (2e-7 below kappa_H) may stay
    #     inconclusive, but the cell must not certify a zero with its gain
    #     enclosure inside the slab.
    import bchart as BC
    import wchart as CH
    SX = C.SX
    kH = Fr(135, 26)
    for name, (lo_b, hi_b), strict in (
            ('delta cell with gains 2.5e-6 to 4e-6 below kappa_H (below the fold surface) is excluded',
             (kH - Fr(4, 10**6), kH - Fr(25, 10**7)), True),
            ('delta cell with gains from K_LO to 2e-7 below kappa_H certifies no cycle inside that slab',
             (K_LO, kH - Fr(2, 10**7)), False)):
        saved, old = CH.GAIN, (SX.EM, SX.G_HALF)
        g = C.F2a(lo_b).union(C.F2a(hi_b))
        CH.GAIN = BC.GAIN = g
        SX.EM = g.mid()
        SX.G_HALF = max(abs(g.upper() - SX.EM).upper(), abs(SX.EM - g.lower()).upper())
        try:
            rr = BC.cell(dict(d0='1/200', d1='11/2000'))
            if strict:
                ok = rr['status'] in ('EXCLUDED', 'OUTSIDE')
            elif rr['status'] != 'UNIQUE':
                ok = True
            else:
                e = A.iv(rr['K_out'][2])
                ok = not (lo_b <= e[0] and e[1] <= hi_b)
            res.append((name, ok, rr['status']))
        finally:
            CH.GAIN = BC.GAIN = saved
            SX.EM, SX.G_HALF = old
    return res


if __name__ == '__main__':
    base = load()
    A.main()
    bad = 0
    names = set()
    for name, f in corruptions():
        assert name not in names
        names.add(name)
        L = copy.deepcopy(base)
        f(L)
        ok, why = rejects(L)
        print('rejected' if ok else 'ACCEPTED', '|', name, '|', why, flush=True)
        bad += not ok
    print(len(names), 'corruptions')
    import bunion as BU
    U0 = json.load(open(BU.WU))
    A0 = json.load(open(os.path.join(C.OUT, 'assembly.json')))
    g0 = open(os.path.join(C.OUT, 'logs', 'assembly.log')).read()
    ok, why = union_rejects(copy.deepcopy(U0), copy.deepcopy(A0), g0)
    assert not ok, 'the committed union inputs are rejected: ' + why
    nu = 0
    for name, f in union_corruptions():
        ok, why = union_rejects(*f(copy.deepcopy(U0), copy.deepcopy(A0), g0))
        print('rejected' if ok else 'ACCEPTED', '| union:', name, '|', why, flush=True)
        bad += not ok
        nu += 1
    print(nu, 'union corruptions')
    if '--no-probes' not in sys.argv:
        for name, ok, st in probes():
            print('probe ok' if ok else 'PROBE FAILED', '|', name, '|', st, flush=True)
            bad += not ok
    if bad:
        raise SystemExit('%d negative controls failed' % bad)
    print('BA_NEGATIVE_PASS')
