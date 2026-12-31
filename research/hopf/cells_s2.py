"""Physical ray cells [Y_B, Y_C2] for every gain in S2 (procedure of
slab/slab_cells.py: order fences, thinning, (z, e) Krawczyk, C^2 shooting),
Y_C2 = 7975/1000 (the chart ledger chain.py covers p_y - y <= 25/1000 + 10^-13).

S2 refinement of stage 2 (label OUTSIDE).  When the parametric Krawczyk test
of stage 2 succeeds on a cell (for each y in [y0, y1] exactly one zero of
R(y, .) in U, on a continuous curve) but the sign of e' is not resolved, the
gain along the curve is still enclosed by
    G = K_e  ∩  (K_y0,e + de_box·[0, w])  ∩  (K_y1,e - de_box·[0, w]),
w = y1 - y0, de_box an enclosure of e'(y) on the whole box (mean value
theorem along the curve).  The stage-1 localisation box sigma contains every
fixed point with gain in S2 and lies in U (checked by the assembly), so if G
misses S2 the cell holds no cycle with gain in S2.  The derivative bounds are
recorded as floats; they are widened outward by 10^-12 relative before use,
which covers the rounding of the conversion.
Output: cells_s2_results.jsonl, cells_s2_ledger.json.
Usage: PROCS=4 python cells_s2.py          (run the cell tree on [Y_B, Y_C2])
       python cells_s2.py ledger          (ledger of the leaves in [Y_B, Y_STAR])"""
import s2config as C
import json, os, sys
from fractions import Fraction as Fr
import slab_cells as SC

Y_C2 = Fr(7975, 1000)
# The chart ledger (chain.py, chain_ext.py) covers p_y - y <= 8 + 10^-13 - Y_STAR;
# the physical ledger is assembled on [Y_B, Y_STAR] (cells above Y_STAR were run
# and are kept in cells_s2_results.jsonl, but are not used).
Y_STAR = Fr(993482359391, 125000000000)
_stage2 = SC.stage2


def widen(lo, hi):
    lo, hi = Fr(lo), Fr(hi)
    return lo - abs(lo) / 10**12 - Fr(1, 10**300), hi + abs(hi) / 10**12 + Fr(1, 10**300)


def ball(t):
    import re
    m = re.fullmatch(r'\[(?:(\S+) )?\+/- (\S+)\]', t.strip())
    mid = Fr(m.group(1)) if m.group(1) else Fr(0)
    return mid - Fr(m.group(2)), mid + Fr(m.group(2))


def gain_cell(y0, y1, d):
    """Enclosure G of the gain along the certified curve of a stage-2 cell."""
    w = Fr(y1) - Fr(y0)
    d0, d1 = widen(*d['de_box'])
    k0, k1 = ball(d['K'][2])
    a0, a1 = (Fr(v) for v in d['K_y0'][2])
    b0, b1 = (Fr(v) for v in d['K_y1'][2])
    lo = max(k0, a0 + min(d0, 0) * w, b0 - max(d1, 0) * w)
    hi = min(k1, a1 + max(d1, 0) * w, b1 - min(d0, 0) * w)
    return lo, hi


def stage2_s2(y0, y1, sigma, tau):
    lab, d = _stage2(y0, y1, sigma, tau)
    if lab == 'FAIL' and 'K_y0' in d and 'de_box' in d:
        lo, hi = gain_cell(y0, y1, d)
        if hi < C.B or lo > C.E_TOP:
            d['gain_cell'] = [str(lo), str(hi)]
            return 'OUTSIDE', d
    return lab, d


SC.stage2 = stage2_s2

# heuristic switch only (no proof weight): an UNCONTRACTED stage-1 cell goes to
# stage 2 when the floating-point graph gain at the cell centre lies within
# SWITCH of S2 (Theorem S used 2e-6; for S2 the OUTSIDE label makes stage 2 the
# cheaper exclusion for attracting-branch cells near the ends of S2)
SWITCH = 1e-4


def test_cell_s2(task):
    import time
    y0, y1 = Fr(task['y0']), Fr(task['y1'])
    t0 = time.time()
    rec = dict(y0=str(y0), y1=str(y1))
    pad = max(SC.PAD_MIN, min(2e-3, float(y1 - y0) / 8))
    b, why = SC.band(y0, y1, pad)
    if b is None:
        rec.update(status='OPEN', why=why, sec=round(time.time() - t0, 1))
        return rec
    zl, zh, fu, fl = b
    rec.update(zl=str(zl), zh=str(zh), upper=fu, lower=fl)
    st, d = SC.stage1(y0, y1, zl, zh)
    rec['stage1'] = d
    if st == 'EXCLUDED':
        rec.update(status='EXCLUDED', sec=round(time.time() - t0, 1))
        return rec
    if st == 'UNCONTRACTED':
        eg = float(SC.graphnum.graph_point(float((y0 + y1) / 2))[2])
        if not (float(C.B) - SWITCH <= eg <= float(C.E_TOP) + SWITCH):
            st = 'FAIL'
        else:
            rec['stage1_uncontracted'] = True
    if st == 'FAIL':
        rec.update(status='OPEN', why='stage1 ' + d['why'], sec=round(time.time() - t0, 1))
        return rec
    lab, d2 = stage2_s2(y0, y1, d['sigma'], d['tau'])
    rec['stage2'] = d2
    rec.update(status=lab if lab != 'FAIL' else 'OPEN', sec=round(time.time() - t0, 1))
    if lab == 'FAIL':
        rec['why'] = 'stage2 ' + d2.get('why', '')
    return rec


SC.test_cell = test_cell_s2

def ledger(ylo, yhi, results):
    """Leaves (records containing no other record) of the cell tree inside [ylo, yhi]."""
    recs = {}
    for line in open(results):
        r = json.loads(line)
        recs[(r['y0'], r['y1'])] = r
    iv = sorted(((Fr(a), Fr(b), r) for (a, b), r in recs.items()), key=lambda t: (t[0], t[1]))
    iv = [t for t in iv if ylo <= t[0] and t[1] <= yhi]
    leaves = []
    for a, b, r in iv:
        if not any(x >= a and y <= b and (x, y) != (a, b) for x, y, _ in iv):
            leaves.append(r)
    return leaves


if __name__ == '__main__' and sys.argv[1:] == ['ledger']:
    res = os.path.join(C.HERE, 'cells_s2_results.jsonl')
    leaves = ledger(C.X.Y_B, Y_STAR, res)
    json.dump(dict(gain=[str(C.B), str(C.E_TOP)], ylo=str(C.X.Y_B), yhi=str(Y_STAR), leaves=leaves),
              open(os.path.join(C.HERE, 'cells_s2_ledger.json'), 'w'))
    from collections import Counter
    print(len(leaves), Counter(r['status'] for r in leaves))
elif __name__ == '__main__':
    ylo, yhi = C.X.Y_B, Y_C2
    cells = SC.initial_cells(ylo, yhi, graph_lo=Y_C2, graph_hi=Y_C2)
    res = os.path.join(C.HERE, 'cells_s2_results.jsonl')
    leaves = SC.run(cells, res, procs=int(os.environ.get('PROCS', '4')))
    json.dump(dict(gain=[str(C.B), str(C.E_TOP)], ylo=str(ylo), yhi=str(yhi), leaves=leaves),
              open(os.path.join(C.HERE, 'cells_s2_ledger.json'), 'w'))
    from collections import Counter
    print(Counter(r['status'] for r in leaves))
