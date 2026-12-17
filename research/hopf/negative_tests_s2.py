"""Negative controls for the S2 assembly and soundness probes for the chart cells.

Each corruption is applied to a temporary copy of the ledgers; the exact
assembly (assemble_s2.main) must reject it.  The probes rerun the validated
chart-cell procedure with deliberately wrong inputs and must not certify a
branch where none exists.  Prints S2_NEGATIVE_PASS.
"""
import copy, json, os, shutil, sys, tempfile
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import assemble_s2 as A

FILES = ('exterior_s2_ledger.json', 'cells_s2_ledger.json', 'chain_ledger.json', 'floquet_s2.json')


def load():
    return {f: json.load(open(os.path.join(HERE, f))) for f in FILES}


def rejects(L):
    d = tempfile.mkdtemp()
    try:
        for f, v in L.items():
            json.dump(v, open(os.path.join(d, f), 'w'))
        try:
            A.main(d)
        except AssertionError as ex:
            return True, str(ex)[:70]
        return False, 'accepted'
    finally:
        shutil.rmtree(d)


def shift_ball(t, by):
    lo, hi = A.ball(t)
    m, r = (lo + hi) / 2 + by, (hi - lo) / 2
    return '[%s +/- %s]' % (format(float(m), '.17g'), format(float(r), '.3g'))


def rel_cells(L):
    ys = sorted(L['cells_s2_ledger.json']['leaves'], key=lambda r: Fr(r['y0']))
    return [r for r in ys if r['status'] != 'EXCLUDED' and A.meets(*A.ball(r['stage2']['K'][2]))]


def chain(L):
    return sorted(L['chain_ledger.json']['leaves'], key=lambda r: Fr(r['d0']))


def corruptions():
    out = []

    def add(name):
        def deco(f):
            out.append((name, f))
            return f
        return deco

    @add('exterior strip status OPEN')
    def _(L):
        L['exterior_s2_ledger.json']['leaves'][5]['status'] = 'OPEN'

    @add('exterior gap')
    def _(L):
        lv = sorted(L['exterior_s2_ledger.json']['leaves'], key=lambda r: Fr(r['y0']))
        lv[10]['y1'] = str(Fr(lv[10]['y1']) - Fr(1, 10**9))

    @add('exterior Y_L moved up')
    def _(L):
        L['exterior_s2_ledger.json']['Y_L'] = str(A.Y_L2 + Fr(1, 10**6))

    @add('gain slab altered in a ledger')
    def _(L):
        L['chain_ledger.json']['gain'][1] = '5292446/1000000'

    @add('cell leaf removed')
    def _(L):
        L['cells_s2_ledger.json']['leaves'].pop(3)

    @add('attracting cell relabelled INC')
    def _(L):
        rel_cells(L)[0]['status'] = 'INC'

    @add('attracting left-end gain below e_top')
    def _(L):
        r = rel_cells(L)[0]
        r['stage2']['K_y0'][2] = [str(A.B), str(A.E_TOP)]

    @add('Floquet determinant bound >= 1')
    def _(L):
        y0 = rel_cells(L)[0]['y0']
        for q in L['floquet_s2.json']:
            if q['y0'] == y0:
                q['det_upper'] = '1.0001'

    @add('attracting cell localisation box outside U')
    def _(L):
        r = rel_cells(L)[0]
        r['stage1']['sigma'][3] = str(Fr(r['stage2']['U'][0][1]) + 1)

    @add('OUTSIDE cell gain enclosure moved into S2')
    def _(L):
        ys = [r for r in L['cells_s2_ledger.json']['leaves'] if r['status'] == 'OUTSIDE']
        r = ys[0]
        r['stage2']['gain_cell'] = [str(A.B), str(A.B + Fr(1, 10**7))]

    @add('OUTSIDE cell derivative bound widened')
    def _(L):
        ys = [r for r in L['cells_s2_ledger.json']['leaves'] if r['status'] == 'OUTSIDE']
        ys[-1]['stage2']['de_box'] = [-1e3, 1e3]

    @add('non-excluded cell localisation box outside U')
    def _(L):
        ys = [r for r in L['cells_s2_ledger.json']['leaves'] if r['status'] != 'EXCLUDED' and r not in rel_cells(L)]
        r = ys[0]
        r['stage1']['sigma'][2] = str(Fr(r['stage2']['U'][0][0]) - Fr(1, 10**9))

    @add('Hopf cell relabelled DEC')
    def _(L):
        chain(L)[0]['status'] = 'DEC'

    @add('Hopf cell curvature bound positive')
    def _(L):
        chain(L)[0]['h2_cell_bounds'][1] = '0.001'

    @add('chart slope bound positive')
    def _(L):
        chain(L)[3]['h1_cell_bounds'][1] = '1e-9'

    @add('chart det B negative')
    def _(L):
        chain(L)[2]['detB'] = '[-0.25 +/- 0.01]'

    @add('chart U0 misses part of S2')
    def _(L):
        r = chain(L)[1]
        r['U0'][2] = '[5.29244 +/- 1.0e-6]'

    @add('chart c-window outside cone/fence bounds')
    def _(L):
        r = chain(L)[1]
        r['window'][0] = str(Fr(r['c_bounds'][0]) - Fr(1, 10**6))

    @add('chart join broken')
    def _(L):
        z = chain(L)
        for r in (z[4], z[5]):
            r['K_ends'][0][2] = shift_ball(r['K_ends'][0][2], Fr(1, 10**4))
            r['K_ends'][1][2] = shift_ball(r['K_ends'][1][2], Fr(1, 10**4))

    @add('chart gap')
    def _(L):
        chain(L)[6]['d1'] = str(Fr(chain(L)[6]['d1']) - Fr(1, 10**12))

    @add('e_H outside the delta = 0 enclosure')
    def _(L):
        r = chain(L)[0]
        r['K_ends'][0][2] = shift_ball(r['K_ends'][0][2], Fr(1, 10**6))

    @add('chart cell relabelled OPEN')
    def _(L):
        chain(L)[8]['status'] = 'OPEN'

    @add('chart direction box not verified')
    def _(L):
        chain(L)[2]['u2_valid'] = False

    @add('chart K outside U')
    def _(L):
        r = chain(L)[2]
        r['K'][0] = '[0.5 +/- 0.1]'
    return out


def probes():
    """Validated procedure with wrong inputs: must not certify."""
    import s2config as C
    import chain as CH
    from flint import arb
    res = []
    # gain range entirely above e_H: no small cycle exists there
    lo, hi = arb(52924423) / 10**7, C.SX.hi
    saved = CH.GAIN
    CH.GAIN = lo.union(hi)
    old = (C.SX.EM, C.SX.G_HALF)
    C.SX.EM = ((lo + hi) / 2).mid()
    C.SX.G_HALF = max(abs(CH.GAIN.upper() - C.SX.EM).upper(), abs(C.SX.EM - CH.GAIN.lower()).upper())
    try:
        r = CH.cell(dict(d0='1/1000', d1='11/10000'))
        if r['status'] == 'DEC':
            e = A.ball(r['K'][2])
            ok = not (e[1] >= Fr(52924423, 10**7))
        else:
            ok = r['status'] in ('EXCLUDED', 'OPEN')
        res.append(('chart cell with gains above e_H finds no cycle in that range', ok, r['status']))
    finally:
        CH.GAIN = saved
        C.SX.EM, C.SX.G_HALF = old
    return res


if __name__ == '__main__':
    base = load()
    A.main(HERE)
    bad = 0
    for name, f in corruptions():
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
    print('S2_NEGATIVE_PASS')
