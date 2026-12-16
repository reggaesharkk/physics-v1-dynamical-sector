"""Lower-ray cells near the equilibrium, uniformly over the gain slab S.

Attractor points on R with y = p_y - s, 0 < s <= t2, satisfy
1 + zeta_lo(s) < z < 1 + zeta_up(s), where zeta_up, zeta_lo are the piecewise-linear
comparison curves of zone P- certified for every e in S (slab_cone.py).  Each
cell is then treated by Stage 1 of slab_cells.py (thinning and (z, e) Krawczyk
contraction with the gain-augmented return map) and must be EXCLUDED.  The
innermost cell 0 < p_y - y <= s0 lies in the Lyapunov ball of slab_lyap.py.

Usage: PROCS=4 python slab_pcells.py
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import fpenv
fpenv.ensure()
import json, os, sys, time
from fractions import Fraction as Fr
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import slab_cells as SC
X = SC.X
sys.path.insert(0, os.path.join(HERE, '..', 'global-closure'))
import cone

PIECE = cone.PIECE
Y_TOP = Fr(7995, 1000)
RATIO = 20


def load_knots(path=os.path.join(HERE, 'cone_slab_results.jsonl')):
    plan = {(p['bound'], p['j']): p for p in cone.plan('P-')}
    got = {}
    for line in open(path):
        d = json.loads(line)
        if d['status'] != 'PASS':
            raise ArithmeticError('cone piece not certified')
        key = (d['bound'], d['j'])
        for k in ('m', 'zeta0', 's0', 's1', 'sgn'):
            if str(d[k]) != str(plan[key][k]):
                raise ArithmeticError('cone piece differs from plan')
        got[key] = d
    if set(got) != set(plan):
        raise ArithmeticError('cone coverage')
    knots = {}
    for bound in ('upper', 'lower'):
        n = max(j for b, j in plan if b == bound) + 1
        ks = [Fr(0)]
        for j in range(n):
            q = got[(bound, j)]
            assert Fr(q['zeta0']) == ks[-1]
            ks.append(ks[-1] + q['sgn'] * Fr(q['m']) * PIECE)
        knots[bound] = ks
    return knots


KNOTS = load_knots()


def zeta(bound, s):
    ks = KNOTS[bound]
    j = min(int(s // PIECE), len(ks) - 2)
    return ks[j] + (ks[j + 1] - ks[j]) * (s - j * PIECE) / PIECE


def zrange(y0, y1):
    """Rational z-bounds valid for every attractor point on R with y in [y0, y1]."""
    s_lo, s_hi = Fr(8) - y1, Fr(8) + Fr(1, 10**14) - y0      # p_y in [8, 8 + 1e-14]
    s_lo = max(s_lo, Fr(0))
    pts = [s_lo, s_hi] + [j * PIECE for j in range(int(s_lo // PIECE) + 1, int(s_hi // PIECE) + 1)]
    up = max(zeta('upper', s) for s in pts)
    lo = min(zeta('lower', s) for s in pts)
    return 1 + lo, 1 + up


def test_cell(task):
    y0, y1 = Fr(task['y0']), Fr(task['y1'])
    t0 = time.time()
    zl, zh = zrange(y0, y1)
    rec = dict(y0=str(y0), y1=str(y1), zl=str(zl), zh=str(zh))
    st, d = SC.stage1(y0, y1, zl, zh)
    rec['stage1'] = d
    rec.update(status='EXCLUDED' if st == 'EXCLUDED' else 'OPEN', sec=round(time.time() - t0, 1))
    if st != 'EXCLUDED':
        rec['why'] = st + ' ' + str(d.get('why', ''))
    return rec


def initial_cells(s0):
    out, y = [], Y_TOP
    stop = Fr(8) - s0
    while y < stop:
        s = Fr(8) - y
        w = Fr(int(s / RATIO * 10**15) or 1, 10**15)
        nxt = min(stop, y + w)
        out.append(dict(y0=str(y), y1=str(nxt)))
        y = nxt
    return out


if __name__ == '__main__':
    s0 = Fr(sys.argv[1]) if len(sys.argv) > 1 else Fr(1, 10**8)
    cells = initial_cells(s0)
    res = os.path.join(HERE, 'pcells_results.jsonl')
    SC.test_cell = test_cell
    leaves = SC.run(cells, res, procs=int(os.environ.get('PROCS', '4')), min_w=Fr(1, 10**14))
    json.dump(dict(gain=[str(SC.SX.E_MINUS), str(SC.SX.E_PLUS)], y0=str(Y_TOP), y1=str(Fr(8) - s0),
                   leaves=leaves), open(os.path.join(HERE, 'pcells_ledger.json'), 'w'))
    from collections import Counter
    print(Counter(r['status'] for r in leaves))
