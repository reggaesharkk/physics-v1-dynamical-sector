"""Trace and determinant of the return derivative on every S2 graph cell
(procedure of slab/floquet_slab.py with the gain ball S2): the physical
graph cells (DEC, CONVEX, INC) of cells_s2_ledger.json and the INC chart cells
of chain_ext_ledger.json.  For a chart cell [d0, d1] with Krawczyk box K the
physical box is chart_sigma(): y in [8 - d1, 8 + 10^-13 - d0] (p_y in
[8, 8 + 10^-13]), z = 1 + delta c in [1 + d0 c_lo, 1 + d1 c_hi] (c_lo > 0), e in K_e;
it contains every crossing of the cell's zero curve.
Usage: PROCS=4 python floquet_s2.py -> floquet_s2.json, prints FLOQUET_S2_PASS"""
import s2config as C
import json, os
from fractions import Fraction as Fr
from multiprocessing import Pool


def chart_sigma(r):
    from assemble_s2 import ball
    d0, d1 = Fr(r['d0']), Fr(r['d1'])
    clo, chi = ball(r['K'][0])
    elo, ehi = ball(r['K'][2])
    assert clo > 0
    return [str(v) for v in (8 - d1, 8 + Fr(1, 10**13) - d0, 1 + d0 * clo, 1 + d1 * chi, elo, ehi)]


def one(r):
    import slab_cells as SC
    s = [Fr(v) for v in r['stage1']['sigma']]
    out = SC.section(*s)
    if not out['ok']:
        return dict(y0=r['y0'], ok=False, why=out['why'])
    D = out['DP']
    tr = D[1, 1] + D[2, 2]
    det = D[1, 1] * D[2, 2] - D[1, 2] * D[2, 1]
    extra = dict(d0=r['d0']) if 'd0' in r else {}
    return dict(y0=r['y0'], y1=r['y1'], sigma=r['stage1']['sigma'], **extra, ok=bool(tr > 0 and det < 1),
                tr_lower=tr.lower().str(10, radius=False), det_upper=det.upper().str(10, radius=False),
                tr=tr.str(6, radius=True), det=det.str(6, radius=True))


if __name__ == '__main__':
    L = json.load(open(os.path.join(C.HERE, 'cells_s2_ledger.json')))['leaves']
    G = [r for r in L if r['status'] in ('DEC', 'CONVEX', 'INC')]
    X = json.load(open(os.path.join(C.HERE, 'chain_ext_ledger.json')))['leaves']
    G += [dict(y0=str(8 - Fr(r['d1'])), y1=str(8 + Fr(1, 10**13) - Fr(r['d0'])), d0=r['d0'],
               stage1=dict(sigma=chart_sigma(r))) for r in X if r['status'] == 'INC']
    with Pool(int(os.environ.get('PROCS', '4'))) as pool:
        out = pool.map(one, G, chunksize=1)
    out.sort(key=lambda d: Fr(d['y0']))
    json.dump(out, open(os.path.join(C.HERE, 'floquet_s2.json'), 'w'), indent=0)
    bad = [d for d in out if not d['ok']]
    print(len(out), 'graph cells; failing', len(bad))
    if out:
        print('tr min', min(float(d['tr_lower']) for d in out if 'tr_lower' in d),
              'det max', max(float(d['det_upper']) for d in out if 'det_upper' in d))
    print('FLOQUET_S2_PASS' if not bad else 'FLOQUET_S2_FAIL')
