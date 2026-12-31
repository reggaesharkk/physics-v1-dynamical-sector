"""Trace and determinant of the return derivative on every graph cell.

For each graph cell of cells_ledger.json, the gain-augmented validated return
(slab_cells.section, rr4) is computed on the stage-1 localisation box sigma,
which contains every fixed point of P_e (e in S) over the cell.  The (y, z)
block of the uniform derivative enclosure DP gives enclosures of tr DP_e and
det DP_e at every such fixed point.  The certificate requires tr > 0 and
det < 1 (with det > 0 from Liouville's formula), which together with the
sign of det(DP_e - I) fixes the stability type (SLAB.md, Theorem S (h)).

Usage: PROCS=4 python floquet_slab.py   -> floquet_slab.json, prints FLOQUET_SLAB_PASS
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import fpenv
fpenv.ensure()
import json, os, sys
from fractions import Fraction as Fr
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def one(r):
    import slab_cells as SC
    s = [Fr(v) for v in r['stage1']['sigma']]
    out = SC.section(*s)
    if not out['ok']:
        return dict(y0=r['y0'], ok=False, why=out['why'])
    D = out['DP']
    tr = D[1, 1] + D[2, 2]
    det = D[1, 1] * D[2, 2] - D[1, 2] * D[2, 1]
    return dict(y0=r['y0'], y1=r['y1'], sigma=r['stage1']['sigma'], ok=bool(tr > 0 and det < 1),
                tr_lower=tr.lower().str(10, radius=False), det_upper=det.upper().str(10, radius=False),
                tr=tr.str(6, radius=True), det=det.str(6, radius=True))


if __name__ == '__main__':
    L = json.load(open(os.path.join(HERE, 'cells_ledger.json')))['leaves']
    G = [r for r in L if r['status'] != 'EXCLUDED']
    with Pool(int(os.environ.get('PROCS', '4'))) as pool:
        out = pool.map(one, G, chunksize=4)
    out.sort(key=lambda d: Fr(d['y0']))
    json.dump(out, open(os.path.join(HERE, 'floquet_slab.json'), 'w'), indent=0)
    bad = [d for d in out if not d['ok']]
    print(len(out), 'graph cells; failing', len(bad))
    print('tr min', min(float(d['tr_lower']) for d in out if 'tr_lower' in d),
          'det max', max(float(d['det_upper']) for d in out if 'det_upper' in d))
    print('FLOQUET_SLAB_PASS' if not bad else 'FLOQUET_SLAB_FAIL')
