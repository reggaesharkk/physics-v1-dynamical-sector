"""Trace and determinant of the return derivative on every UNIQUE delta-chart
cell of the Bautin box below DELTA_LINK (BAUTIN.md, Section 7): the routine of
research/widths/wfloquet.py (physical box of the cell built from its Krawczyk
box by wfloquet.chart_sigma, split into delta-pieces when needed), applied to
the cells of box_BA/bchart_ledger.json.  On the Bautin box every small cycle
can be attracting (above the Bautin surface the whole branch is), so all
UNIQUE cells of the run are covered, not only the cells right of the fold.
Usage: BOX_TAG=BA PROCS=4 python bfloquet.py -> box_BA/floquet_b.json
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wconfig as C                       # noqa: E402
import json                               # noqa: E402
from fractions import Fraction as Fr      # noqa: E402
from multiprocessing import Pool          # noqa: E402
import wfloquet as WF                     # noqa: E402  (research/widths, unchanged)


def tasks():
    L = json.load(open(os.path.join(C.OUT, 'bchart_ledger.json')))['leaves']
    L.sort(key=lambda r: Fr(r['d0']))
    out = []
    for r in L:
        if r['status'] != 'UNIQUE':
            continue
        out.append(dict(y0=str(8 - Fr(r['d1'])), y1=str(8 + Fr(1, 10**13) - Fr(r['d0'])), d0=r['d0'],
                        label='UNIQUE', stage1=dict(sigma=WF.chart_sigma(r))))
    return out


if __name__ == '__main__':
    G = tasks()
    with Pool(int(os.environ.get('PROCS', '4'))) as pool:
        out = pool.map(WF.one, G, chunksize=1)
    out.sort(key=lambda d: Fr(d['y0']))
    json.dump(out, open(os.path.join(C.OUT, 'floquet_b.json'), 'w'), indent=0)
    bad = [d for d in out if not d['ok']]
    print(len(out), 'cells; failing', len(bad))
    if out and len(bad) < len(out):
        print('tr min', min(float(d['tr_lower']) for d in out if 'tr_lower' in d),
              'det max', max(float(d['det_upper']) for d in out if 'det_upper' in d))
    print('BA_FLOQUET_PASS' if not bad else 'BA_FLOQUET_FAIL')
    if bad:
        raise SystemExit(1)
