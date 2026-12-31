"""Negative controls for the width-box assembly and soundness probes for the
chart cells.

Each corruption is applied to a temporary copy of the ledgers (and of the
cone part files and the Hopf-surface certificate); the exact assembly
(wassemble.main) must reject it.  The probes rerun the validated chart-cell
procedure with deliberately wrong inputs (gain slab where no cycle exists) and
must not certify a cycle there.  Prints W_NEGATIVE_PASS.
Usage: BOX_TAG=B1 python negative_tests_w.py [--no-probes]
"""
import wconfig as C
import copy, json, os, shutil, sys, tempfile
from fractions import Fraction as Fr
import wassemble as A
from wslab import K_LO, K_TOP, CONE_PARTS, NCONE

JSON = ('exterior_ledger.json', 'cells_ledger.json', 'chart_ledger.json', 'floquet.json', 'joins.json',
        'hopf_surface.json')
CONE = tuple(os.path.basename(C.cone_part_path(k)) for k in range(NCONE))


def load():
    L = {f: json.load(open(os.path.join(C.OUT, f))) for f in JSON}
    for f in CONE:
        L[f] = [json.loads(l) for l in open(os.path.join(C.OUT, f))]
    return L


def rejects(L):
    d = tempfile.mkdtemp()
    try:
        for f, v in L.items():
            if f in CONE:
                with open(os.path.join(d, f), 'w') as h:
                    h.write(''.join(json.dumps(q) + '\n' for q in v))
            else:
                json.dump(v, open(os.path.join(d, f), 'w'))
        try:
            A.main(d)
        except AssertionError as ex:
            return True, str(ex)[:70]
        except (KeyError, OSError) as ex:
            return True, 'missing entry: %s' % str(ex)[:50]
        return False, 'accepted'
    finally:
        shutil.rmtree(d)


def ball_str(lo, hi):
    return '[%s +/- %s]' % (format(float((lo + hi) / 2), '.17g'), format(float((hi - lo) / 2), '.3g'))


def shift_ball(t, by):
    lo, hi = A.ball(t)
    return ball_str(lo + by, hi + by)


def chart(L):
    return sorted(L['chart_ledger.json']['leaves'], key=lambda r: Fr(r['d0']))


def lab(L, s):
    return [r for r in chart(L) if r['status'] == s]


def corruptions(base=None):
    out = []

    def add(name):
        def deco(f):
            out.append((name, f))
            return f
        return deco

    @add('exterior strip status OPEN')
    def _(L):
        L['exterior_ledger.json']['leaves'][5]['status'] = 'OPEN'

    @add('exterior gap')
    def _(L):
        lv = sorted(L['exterior_ledger.json']['leaves'], key=lambda r: Fr(r['y0']))
        lv[10]['y1'] = str(Fr(lv[10]['y1']) - Fr(1, 10**9))

    @add('exterior Y_L moved up')
    def _(L):
        L['exterior_ledger.json']['Y_L'] = str(Fr(L['exterior_ledger.json']['Y_L']) + Fr(1, 10**6))

    @add('width box altered in a ledger')
    def _(L):
        L['chart_ledger.json']['box']['box']['E_z'] = ['21499/50000', '43001/100000']

    @add('kappa slab altered in a ledger')
    def _(L):
        L['cells_ledger.json']['box']['kappa'][1] = str(K_TOP + Fr(1, 10**7))

    @add('cell leaf removed')
    def _(L):
        L['cells_ledger.json']['leaves'].pop(3)

    @add('cell relabelled OPEN')
    def _(L):
        L['cells_ledger.json']['leaves'][-1]['status'] = 'OPEN'

    @add('cell ledger top raised (chart gap)')
    def _(L):
        L['cells_ledger.json']['yhi'] = str(A.Y_STAR + Fr(1, 10**6))

    @add('Hopf cell relabelled DEC')
    def _(L):
        chart(L)[0]['status'] = 'DEC'

    @add('Hopf cell curvature bound positive')
    def _(L):
        chart(L)[0]['h2_cell_bounds'][1] = '0.001'

    @add('kappa_H outside the delta = 0 enclosure')
    def _(L):
        r = chart(L)[0]
        r['K_ends'][0][2] = shift_ball(r['K_ends'][0][2], Fr(1, 10**6))

    @add('Hopf surface certificate altered')
    def _(L):
        L['hopf_surface.json']['kappa_H'][1] = str(Fr(135, 26) + Fr(1, 10**9))

    @add('saddle chart cell slope at the centre positive')
    def _(L):
        lab(L, 'DEC')[3]['u1_centre'][2] = '[1e-6 +/- 1e-9]'

    @add('saddle chart cell curvature bound widened')
    def _(L):
        lab(L, 'DEC')[12]['u2_cell'][2] = '[+/- 1e3]'

    @add('saddle cell inside the DEC block relabelled CONCAVE (pattern)')
    def _(L):
        lab(L, 'DEC')[20]['status'] = 'CONCAVE'

    @add('CONCAVE cell next to the Hopf cell with curvature not negative')
    def _(L):
        r = lab(L, 'DEC')[0]
        r['status'] = 'CONCAVE'
        r['u2_cell'][2] = '[+/- 1e-2]'
        r['h2_cell_bounds'] = ['-1.00000000000e-2', '1.00000000000e-2']

    @add('fold-block cell curvature lower bound not positive')
    def _(L):
        r = lab(L, 'CONVEX')[0]
        lo, hi = A.ball(r['u2_cell'][2])
        r['u2_cell'][2] = ball_str(-abs(hi), hi)

    @add('fold-block cell moved after the attracting run (pattern)')
    def _(L):
        lab(L, 'INC')[2]['status'] = 'CONVEX'

    @add('attracting chart cell relabelled DEC')
    def _(L):
        lab(L, 'INC')[0]['status'] = 'DEC'

    @add('attracting chart cell slope at the centre negative')
    def _(L):
        lab(L, 'INC')[1]['u1_centre'][2] = '[-0.001 +/- 1e-6]'

    @add('attracting run end gain moved into the slab')
    def _(L):
        r = [q for q in lab(L, 'INC') if A.meets_slab(A.chart_slope(q)[2])][-1]
        r['K_centre'][2] = ball_str(K_TOP - Fr(3, 10**6), K_TOP - Fr(2, 10**6))

    @add('fold value moved below K_LO')
    def _(L):
        r = lab(L, 'CONVEX')[len(lab(L, 'CONVEX')) // 2]
        r['K_centre'][2] = ball_str(K_LO - Fr(2, 10**7), K_LO - Fr(1, 10**7))

    @add('OUTSIDE chart cell gain moved into the slab')
    def _(L):
        r = lab(L, 'OUTSIDE')[-1]
        r['K'][2] = ball_str(K_TOP - Fr(1, 10**7), K_TOP + Fr(1, 10**7))

    @add('Floquet determinant bound >= 1 on the attracting run')
    def _(L):
        d0 = lab(L, 'INC')[1]['d0']
        for q in L['floquet.json']:
            if q.get('d0') == d0:
                q['det_upper'] = '1.0001'

    @add('Floquet trace bound not positive on the fold block')
    def _(L):
        d0 = lab(L, 'CONVEX')[0]['d0']
        for q in L['floquet.json']:
            if q.get('d0') == d0:
                q['tr_lower'] = '-0.01'

    @add('Floquet box differs from the chart box')
    def _(L):
        d0 = lab(L, 'INC')[2]['d0']
        for q in L['floquet.json']:
            if q.get('d0') == d0:
                q['sigma'][4] = str(Fr(q['sigma'][4]) + Fr(1, 10**9))

    @add('Floquet entry removed')
    def _(L):
        d0 = lab(L, 'CONVEX')[-1]['d0']
        L['floquet.json'] = [q for q in L['floquet.json'] if q.get('d0') != d0]

    @add('chart det B negative')
    def _(L):
        chart(L)[2]['detB'] = '[-0.25 +/- 0.01]'

    @add('join certificate not inside')
    def _(L):
        L['joins.json'][5]['inside'] = False

    @add('join box beyond the run shrunk below an end ball')
    def _(L):
        q = L['joins.json'][-3]
        a, b = (Fr(v) for v in q['V'][2])
        q['V'][2] = [str((a + b) / 2), str(b)]

    @add('join box inside the run shrunk below an end ball')
    def _(L):
        q = L['joins.json'][100]
        a, b = (Fr(v) for v in q['V'][2])
        q['V'][2] = [str((a + b) / 2), str(b)]

    @add('join certificate removed')
    def _(L):
        L['joins.json'].pop(40)

    @add('chart join broken')
    def _(L):
        z = chart(L)
        for r in (z[4], z[5]):
            r['K_ends'][0][2] = shift_ball(r['K_ends'][0][2], Fr(1, 10**4))
            r['K_ends'][1][2] = shift_ball(r['K_ends'][1][2], Fr(1, 10**4))

    @add('chart c-window outside cone/fence bounds')
    def _(L):
        r = chart(L)[1]
        r['window'][0] = str(Fr(r['c_bounds'][0]) - Fr(1, 10**6))

    @add('chart gap')
    def _(L):
        z = chart(L)
        z[6]['d1'] = str(Fr(z[6]['d1']) - Fr(1, 10**12))

    @add('chart leaf removed')
    def _(L):
        L['chart_ledger.json']['leaves'].pop(7)

    @add('chart top lowered')
    def _(L):
        L['chart_ledger.json']['top'] = str(A.D_TOP - Fr(1, 10**4))

    @add('chart cell relabelled OPEN')
    def _(L):
        chart(L)[8]['status'] = 'OPEN'

    @add('chart direction box not verified')
    def _(L):
        chart(L)[2]['u2_valid'] = False

    @add('cone part file removed')
    def _(L):
        L.pop(CONE[min(2, NCONE - 1)])          # boxes with fewer than four cone parts (B13, B14)

    @add('cone piece of another width box')
    def _(L):
        L[CONE[1]][10]['wbox'] = '2/5,23/50,43/100,43/100'

    @add('cone piece of another kappa sub-slab')
    def _(L):
        L[CONE[min(3, NCONE - 1)]][0]['kslab'] = L[CONE[min(2, NCONE - 2)]][0]['kslab']

    @add('cone piece not PASS')
    def _(L):
        L[CONE[0]][100]['status'] = 'NOSIGN'

    # boxes whose Floquet ledger cuts a chart box into delta-pieces (FAILED.md W25)
    if base is not None and any('pieces' in q for q in base['floquet.json']):
        def pieced(L):
            return [q for q in L['floquet.json'] if 'pieces' in q][0]

        @add('Floquet piece removed (gap in the cell)')
        def _(L):
            del pieced(L)['pieces'][1]

        @add('Floquet piece trace bound not positive')
        def _(L):
            pieced(L)['pieces'][0]['tr_lower'] = '-0.01'

        @add('Floquet piece box moved off the chart box')
        def _(L):
            q = pieced(L)['pieces'][-1]
            q['sigma'][2] = str(Fr(q['sigma'][2]) + Fr(1, 10**9))

        @add('Floquet pieces dropped, whole-box trace bound not positive')
        def _(L):
            q = pieced(L)
            q['tr_lower'] = q['whole_box_tr_lower']
            del q['pieces']
    return out


def probes():
    """Validated chart procedure with wrong inputs: must not certify."""
    import wchart as CH
    from flint import arb
    SX = C.SX
    res = []

    def with_slab(lo, hi, d0, d1, name, bad_lo, bad_hi):
        saved, old = CH.GAIN, (SX.EM, SX.G_HALF)
        g = C.F2a(lo).union(C.F2a(hi))
        CH.GAIN = g
        SX.EM = g.mid()
        SX.G_HALF = max(abs(g.upper() - SX.EM).upper(), abs(SX.EM - g.lower()).upper())
        try:
            r = CH.cell(dict(d0=str(d0), d1=str(d1)))
            if r['status'] in ('EXCLUDED', 'OPEN', 'OUTSIDE'):
                ok = True
            else:
                e = A.ball(r['K'][2])
                ok = e[1] < bad_lo or e[0] > bad_hi
            res.append((name, ok, r['status']))
        finally:
            CH.GAIN = saved
            SX.EM, SX.G_HALF = old
    # gains strictly above kappa_H at a small scale: the small cycle has gain below kappa_H there
    with_slab(Fr(51923080, 10**7), K_TOP, Fr(1, 1000), Fr(11, 10000),
              'small-scale chart cell with gains above kappa_H certifies no cycle there',
              Fr(51923080, 10**7), K_TOP)
    # gains strictly below the certified fold value of this box, at fold scales:
    # no cycle at all (the slab is taken from the box's assembly, since the fold
    # surface moves with E_z; a fixed slab chosen for B1 meets the B2 fold range)
    asm = json.load(open(os.path.join(C.OUT, 'assembly.json')))
    kf_lo = Fr(asm['kappa_F'][0])
    hi_b = Fr(int(kf_lo * 10**9) - 100, 10**9)          # kappa_F_lo - 1e-7, rounded down
    lo_b = hi_b - Fr(9, 10**6)
    with_slab(lo_b, hi_b, Fr(3445, 10**5), Fr(34475, 10**6),
              'fold-scale chart cell with gains below the fold value certifies no cycle there',
              lo_b, hi_b)
    return res


if __name__ == '__main__':
    base = load()
    A.main()
    bad = 0
    for name, f in corruptions(base):
        L = copy.deepcopy(base)
        f(L)
        ok, why = rejects(L)
        print('rejected' if ok else 'ACCEPTED', '|', name, '|', why, flush=True)
        bad += not ok
    if '--no-probes' not in sys.argv:
        for name, ok, st in probes():
            print('probe ok' if ok else 'PROBE FAILED', '|', name, '|', st, flush=True)
            bad += not ok
    if bad:
        raise SystemExit('%d negative controls failed' % bad)
    print('W_NEGATIVE_PASS')
