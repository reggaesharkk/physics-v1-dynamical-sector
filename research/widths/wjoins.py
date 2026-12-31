"""Join certificates between consecutive UNIQUE chart cells of the width box
(chart_ledger.json), as hopf/joins_s2.py, with the parametric Krawczyk step
of wchart.py (E_z column included): at the common scale d* a box V containing
both recorded end enclosures, K(V) in int V for every width in the box gives
exactly one zero in V at d* for each width, so the zero curves of the two
cells coincide there.  Output: box_<tag>/joins.json.
Usage: PROCS=4 python wjoins.py"""
import wconfig as C
import json, os
from fractions import Fraction as Fr
from multiprocessing import Pool
from flint import arb
import wchart as CH
from wassemble import ball


def one(task):
    ds, Ka, Kb = task['d'], task['Ka'], task['Kb']
    d = Fr(ds)
    V = []
    for i in range(3):
        a0, a1 = ball(Ka[i])
        b0, b1 = ball(Kb[i])
        lo, hi = min(a0, b0), max(a1, b1)
        pad = (hi - lo) / 10 + Fr(1, 10**15)
        V.append((lo - pad, hi + pad))
    dc = CH.F2a(d)
    dcm = dc.mid()
    rd = arb(abs(dc - dcm).upper())
    hist = []
    inside = False
    for k in range(7):
        Vb = [CH.F2a(a).union(CH.F2a(b)) for a, b in V]
        K = CH.krawczyk(dcm, rd, Vb, [])[0]
        inside = all(K[i, 0].lower() > Vb[i].lower() and K[i, 0].upper() < Vb[i].upper() for i in range(3))
        hist.append(dict(V=[[str(a), str(b)] for a, b in V], K=[CH.s(K[i, 0], 20) for i in range(3)], inside=inside))
        if inside:
            break
        V = [(a - (b - a) / 10, b + (b - a) / 10) for a, b in V]
    return dict(d=ds, V=[[str(a), str(b)] for a, b in V], inside=inside, steps=len(hist), hist=hist)


def tasks():
    Z = sorted(json.load(open(os.path.join(C.OUT, 'chart_ledger.json')))['leaves'], key=lambda r: Fr(r['d0']))
    out = []
    for a, b in zip(Z, Z[1:]):
        if a['status'] == 'EXCLUDED' or b['status'] == 'EXCLUDED':
            continue
        out.append(dict(d=a['d1'], Ka=a['K_ends'][1], Kb=b['K_ends'][0]))
    return out


if __name__ == '__main__':
    T = tasks()
    with Pool(int(os.environ.get('PROCS', '4'))) as pool:
        res = pool.map(one, T, chunksize=1)
    json.dump(res, open(os.path.join(C.OUT, 'joins.json'), 'w'), indent=0)
    bad = [r['d'] for r in res if not r['inside']]
    print(len(res), 'joins; failing', len(bad), bad)
    print('W_JOINS_PASS' if not bad else 'W_JOINS_FAIL')
