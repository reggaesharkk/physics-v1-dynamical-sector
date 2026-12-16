"""Negative controls for the slab classification.

Part A (exact, fast): each test copies the ledgers to a temporary directory,
applies one corruption, and requires assemble_slab.main to raise.
Part B (soundness probes, validated numerics): the cell and blow-up tests are
applied to boxes that contain a known periodic orbit and must NOT report
EXCLUDED.
Prints SLAB_NEGATIVE_PASS.
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import fpenv
fpenv.ensure()
import copy, json, os, shutil, sys, tempfile
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import assemble_slab as A

FILES = ['exterior_slab_ledger.json', 'cells_ledger.json', 'blowup5_ledger.json', 'blowup_ext_ledger.json', 'lyapunov_slab.json',
         'cone_slab_results.jsonl', 'floquet_slab.json']


def load(d):
    out = {}
    for f in FILES:
        p = os.path.join(d, f)
        out[f] = [json.loads(l) for l in open(p)] if f.endswith('.jsonl') else json.load(open(p))
    return out


def dump(data, d):
    for f, v in data.items():
        with open(os.path.join(d, f), 'w') as h:
            if f.endswith('.jsonl'):
                h.write(''.join(json.dumps(r) + '\n' for r in v))
            else:
                json.dump(v, h)


BASE = load(HERE)
CL = sorted(BASE['cells_ledger.json']['leaves'], key=lambda r: Fr(r['y0']))
G = [i for i, r in enumerate(CL) if r['status'] != 'EXCLUDED']
_f = [i for i in G if Fr(CL[i]['y0']) <= A.FOLD['y'] <= Fr(CL[i]['y1'])][0]
_a = _b = _f
while CL[_a - 1]['status'] != 'EXCLUDED':
    _a -= 1
while _b + 1 < len(CL) and CL[_b + 1]['status'] != 'EXCLUDED':
    _b += 1
BLK = list(range(_a, _b + 1))                      # the fold block


def cells(data):
    data['cells_ledger.json']['leaves'].sort(key=lambda r: Fr(r['y0']))
    return data['cells_ledger.json']['leaves']


def lab_index(data, lab):
    return [i for i, r in enumerate(cells(data)) if r['status'] == lab]


def c_gap(d):
    L = cells(d); L[5]['y1'] = str(Fr(L[5]['y1']) - Fr(1, 10**12))
def c_overlap(d):
    L = cells(d); L[5]['y1'] = str(Fr(L[5]['y1']) + Fr(1, 10**12))
def c_drop(d):
    L = cells(d); del L[G[len(G) // 2]]
def c_open(d):
    cells(d)[G[3]]['status'] = 'OPEN'
def c_excl_in_block(d):
    cells(d)[G[len(G) // 2]]['status'] = 'EXCLUDED'
def c_swap(d):
    L = cells(d); L[BLK[0]]['status'] = 'INC'
def c_swap2(d):
    L = cells(d); L[BLK[-1]]['status'] = 'DEC'
def c_outside_in_slab(d):
    L = cells(d)
    out = [i for i in G if i not in set(BLK)]
    L[out[-1]]['stage2']['K'][2] = '[5.29243 +/- 1.00e-6]'
def c_block_left(d):
    L = cells(d); L[BLK[0] - 1]['status'] = 'DEC'
    L[BLK[0] - 1]['stage2'] = copy.deepcopy(L[BLK[0]]['stage2'])
    L[BLK[0] - 1]['stage1'] = copy.deepcopy(L[BLK[0]]['stage1'])
def c_gain(d):
    d['exterior_slab_ledger.json']['gain'][1] = '5292435/1000000'
def c_cgain(d):
    d['cells_ledger.json']['gain'][0] = '52924240/10000000'
def c_join(d):
    L = cells(d)
    for i in G[len(G) // 2:len(G) // 2 + 1]:
        a, b = L[i]['stage2'], L[i + 1]['stage2']
        a['K_y1'][2] = [str(Fr(b['U'][2][1]) + Fr(1, 10**9)), str(Fr(b['U'][2][1]) + Fr(2, 10**9))]
        b['K_y0'][2] = [str(Fr(a['U'][2][1]) + Fr(1, 10**9)), str(Fr(a['U'][2][1]) + Fr(2, 10**9))]
def c_fold(d):
    L = cells(d)
    for r in L:
        if r['status'] != 'EXCLUDED' and Fr(r['y0']) <= A.FOLD['y'] <= Fr(r['y1']):
            r['stage2']['U'][2][1] = str(A.FOLD['e'] - Fr(1, 10**20))
def c_sigma(d):
    L = cells(d); s = L[G[2]]['stage1']['sigma']; s[3] = str(Fr(L[G[2]]['stage2']['U'][0][1]) + Fr(1, 10**9))
def c_sigma_gain(d):
    L = cells(d); L[G[2]]['stage1']['sigma'][5] = '5292435/1000000'
def c_u2(d):
    L = cells(d)
    for r in L:
        if r.get('stage2', {}).get('curv_box') == 'U2':
            r['stage2']['U2'][1][0] = str(Fr(r['stage2']['K_exact'][1][0]) + Fr(1, 10**15))
            return
    raise AssertionError('no U2 cell to corrupt')
def c_ext_status(d):
    d['exterior_slab_ledger.json']['leaves'][7]['status'] = 'OPEN'
def c_ext_gap(d):
    L = sorted(d['exterior_slab_ledger.json']['leaves'], key=lambda r: Fr(r['y0']))
    L[10]['y1'] = str(Fr(L[10]['y1']) - Fr(1, 10**9)); d['exterior_slab_ledger.json']['leaves'] = L
def c_YL(d):
    d['exterior_slab_ledger.json']['Y_L'] = '3034966122/1000000000'
def c_blow_status(d):
    d['blowup5_ledger.json'][4]['status'] = 'OPEN'
def c_blow_gap(d):
    d['blowup5_ledger.json'][4]['s'][1] = str(Fr(d['blowup5_ledger.json'][4]['s'][1]) - Fr(1, 10**12))
def c_blow_top(d):
    del d['blowup5_ledger.json'][-1]
def c_blowext_status(d):
    d['blowup_ext_ledger.json'][-1]['status'] = 'OPEN'
def c_blowext_top(d):
    d['blowup_ext_ledger.json'][-1]['s'][1] = str(Fr(155, 10**4))
def c_blowext_cone(d):
    d['blowup_ext_ledger.json'][-1]['cbounds'] = 'cone'
def c_cell_top(d):
    d['cells_ledger.json']['yhi'] = '7995/1000'
def c_s0(d):
    d['lyapunov_slab.json']['s0'] = '9/1000000000'
def c_lyap_piece(d):
    d['lyapunov_slab.json']['pieces'][3]['ok'] = False
def c_lyap_gersh(d):
    d['lyapunov_slab.json']['pieces'][3]['gershgorin_upper'][0] = '1e-9'
def c_lyap_tile(d):
    d['lyapunov_slab.json']['pieces'][3]['e'][1] = str(Fr(d['lyapunov_slab.json']['pieces'][3]['e'][1]) + Fr(1, 10**12))
def c_lyap_c(d):
    d['lyapunov_slab.json']['c'][1] = '434/1000'
def c_cone_m(d):
    d['cone_slab_results.jsonl'][0]['m'] = str(Fr(d['cone_slab_results.jsonl'][0]['m']) * Fr(99, 100))
def c_cone_status(d):
    d['cone_slab_results.jsonl'][3]['status'] = 'FAIL'
def _fq(d, i):
    y0 = CL[i]['y0']
    return [k for k, q in enumerate(d['floquet_slab.json']) if q['y0'] == y0][0]
def c_floquet_tr(d):
    d['floquet_slab.json'][_fq(d, BLK[5])]['tr_lower'] = '-1e-6'
def c_floquet_det(d):
    d['floquet_slab.json'][_fq(d, BLK[-3])]['det_upper'] = '1'
def c_floquet_missing(d):
    del d['floquet_slab.json'][_fq(d, _f)]
def c_cone_drop(d):
    del d['cone_slab_results.jsonl'][-1]


TESTS = [v for k, v in sorted(globals().items()) if k.startswith('c_')]


def part_a():
    tmp = tempfile.mkdtemp()
    try:
        dump(BASE, tmp)
        A.main(tmp)                      # the uncorrupted copy must pass
        bad = []
        for t in TESTS:
            data = copy.deepcopy(BASE)
            t(data)
            dump(data, tmp)
            try:
                A.main(tmp)
                bad.append(t.__name__)
                print('NOT REJECTED', t.__name__)
            except Exception as ex:      # any failure of the checker is a rejection
                print('rejected', t.__name__, '::', type(ex).__name__, str(ex)[:70])
        return bad
    finally:
        shutil.rmtree(tmp)


def part_b():
    import slab_cells as SC
    import blowup5 as B5
    import slab_exterior as SX
    from rr4 import arb
    bad = []
    # B1: a cell containing the attracting-cycle crossing y_a(b) ~ 7.95373387
    r = SC.test_cell(dict(y0='7.95372', y1='7.95375'))
    print('B1 cell at y_a:', r['status'], r.get('why', ''))
    if r['status'] == 'EXCLUDED':
        bad.append('B1')
    # B2: a cell containing the saddle-cycle crossing y_s(b) ~ 7.98253351
    r = SC.test_cell(dict(y0='7.98252', y1='7.98255'))
    print('B2 cell at y_s:', r['status'], r.get('why', ''))
    if r['status'] == 'EXCLUDED':
        bad.append('B2')
    # B3: blow-up cell around s = 1.92e-3 with gain [5.2924420, 5.2924421], beyond
    # the slab, where the saddle cycle crosses the ray (graphnum: e(7.9981) ~ 5.29244208)
    em, gh = SX.EM, SX.G_HALF
    try:
        SX.EM = arb('5.29244205')
        SX.G_HALF = arb('5e-8')
        B5.SX.EM, B5.SX.G_HALF = SX.EM, SX.G_HALF
        st, info = B5.cell(Fr(19, 10**4), Fr(195, 10**5))
    finally:
        SX.EM, SX.G_HALF = em, gh
    print('B3 blow-up cell with a cycle:', st)
    if st == 'EXCLUDED':
        bad.append('B3')
    return bad


if __name__ == '__main__':
    bad = part_a()
    if '--no-probes' not in sys.argv:
        bad += part_b()
    print(len(TESTS), 'corruptions;', 'failures:', bad)
    if bad:
        raise SystemExit(1)
    print('SLAB_NEGATIVE_PASS')
