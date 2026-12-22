"""Trace and determinant of the return derivative on the attracting part of the
chart branch of the width box: every INC and CONVEX chart cell (and every
physical graph cell, if any) of box_<tag>, uniformly over the slab and the
width box (slab_cells.section with E_z a state, wext.install_cells).  For a
chart cell [d0, d1] with Krawczyk box K the physical box is
y in [8 - d1, 8 + 10^-13 - d0] (p_y in [8, 8 + 10^-14]),
z = 1 + delta c in [1 + d0 c_lo, 1 + d1 c_hi] (c_lo > 0), kappa in K_kappa;
it contains every crossing of the cell's zero curve.
Usage: PROCS=4 python wfloquet.py -> box_<tag>/floquet.json"""
import wconfig as C
import json, os
from fractions import Fraction as Fr
from multiprocessing import Pool


def chart_sigma(r):
    from wassemble import ball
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
        return dict(y0=r['y0'], y1=r['y1'], d0=r.get('d0'), ok=False, why=out['why'])
    D = out['DP']
    tr = D[1, 1] + D[2, 2]
    det = D[1, 1] * D[2, 2] - D[1, 2] * D[2, 1]
    extra = dict(d0=r['d0'], label=r['label']) if 'd0' in r else {}
    return dict(y0=r['y0'], y1=r['y1'], sigma=r['stage1']['sigma'], **extra, ok=bool(tr > 0 and det < 1),
                tr_lower=tr.lower().str(10, radius=False), det_upper=det.upper().str(10, radius=False),
                tr=tr.str(6, radius=True), det=det.str(6, radius=True))


def tasks():
    G = []
    pc = os.path.join(C.OUT, 'cells_ledger.json')
    if os.path.exists(pc):
        G += [r for r in json.load(open(pc))['leaves'] if r['status'] in ('DEC', 'CONVEX', 'INC')]
    X = json.load(open(os.path.join(C.OUT, 'chart_ledger.json')))['leaves']
    G += [dict(y0=str(8 - Fr(r['d1'])), y1=str(8 + Fr(1, 10**13) - Fr(r['d0'])), d0=r['d0'], label=r['status'],
               stage1=dict(sigma=chart_sigma(r))) for r in X if r['status'] in ('INC', 'CONVEX')]
    return G


if __name__ == '__main__':
    G = tasks()
    with Pool(int(os.environ.get('PROCS', '4'))) as pool:
        out = pool.map(one, G, chunksize=1)
    out.sort(key=lambda d: Fr(d['y0']))
    json.dump(out, open(os.path.join(C.OUT, 'floquet.json'), 'w'), indent=0)
    bad = [d for d in out if not d['ok']]
    print(len(out), 'cells; failing', len(bad))
    if out and len(bad) < len(out):
        print('tr min', min(float(d['tr_lower']) for d in out if 'tr_lower' in d),
              'det max', max(float(d['det_upper']) for d in out if 'det_upper' in d))
    print('W_FLOQUET_PASS' if not bad else 'W_FLOQUET_FAIL')
