"""Join certificates between consecutive UNIQUE chart cells (chain_ledger.json,
chain_ext_ledger.json).

At the common scale d* of cells a and b the zero of a's box lies in a's end
enclosure K_a(d*) and the zero of b's box in b's end enclosure K_b(d*) (Krawczyk
images at the end point: every zero of the box lies in them).  A box V with
exact rational endpoints containing both recorded end balls is formed, and an
interval Krawczyk step of the chart residual at the scales of the ball F2a(d*)
is computed on (an Arb ball enclosing) V.  K(V) in int V gives exactly one zero
in V at d*, so the two zeros coincide: the zero curves of a and b join.
V is enlarged (10 % of its radius per row) up to six times if needed.

Output: joins_s2.json (one record per consecutive pair: d*, V, K(V), inside).
The assembly checks exactly that V contains both recorded end balls and that
the join record says inside; the inclusion K(V) in int V itself is decided in
Arb here and re-established by the complete replay (verify_s2.py joins --all).
Usage: PROCS=4 python joins_s2.py
"""
import s2config as C
import json, os
from fractions import Fraction as Fr
from multiprocessing import Pool
from flint import arb
import chain as CH
from assemble_s2 import ball

HERE = C.HERE


def lo_hi(x):
    """Exact rational bounds of an Arb ball (outward, 30 significant digits)."""
    l = Fr(x.lower().str(30, radius=False).split(' ')[0])
    h = Fr(x.upper().str(30, radius=False).split(' ')[0])
    return l - abs(l) / 10**28 - Fr(1, 10**40), h + abs(h) / 10**28 + Fr(1, 10**40)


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
    for k in range(7):
        Vb = [CH.F2a(a).union(CH.F2a(b)) for a, b in V]
        K, _, _, _ = CH.krawczyk(dcm, rd, Vb, [])
        inside = all(K[i, 0].lower() > Vb[i].lower() and K[i, 0].upper() < Vb[i].upper() for i in range(3))
        hist.append(dict(V=[[str(a), str(b)] for a, b in V], K=[CH.s(K[i, 0], 20) for i in range(3)], inside=inside))
        if inside:
            break
        V = [(a - (b - a) / 10, b + (b - a) / 10) for a, b in V]
    return dict(d=ds, V=[[str(a), str(b)] for a, b in V], inside=inside, steps=len(hist), hist=hist)


def tasks():
    Z = sorted(json.load(open(os.path.join(HERE, 'chain_ledger.json')))['leaves'], key=lambda r: Fr(r['d0'])) + \
        sorted(json.load(open(os.path.join(HERE, 'chain_ext_ledger.json')))['leaves'], key=lambda r: Fr(r['d0']))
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
    json.dump(res, open(os.path.join(HERE, 'joins_s2.json'), 'w'), indent=0)
    bad = [r['d'] for r in res if not r['inside']]
    print(len(res), 'joins; failing', len(bad), bad)
    print('JOINS_S2_PASS' if not bad else 'JOINS_S2_FAIL')
