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
Usage: PROCS=4 python cells_s2.py"""
import s2config as C
import json, os, sys
from fractions import Fraction as Fr
import slab_cells as SC

Y_C2 = Fr(7975, 1000)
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

if __name__ == '__main__':
    ylo, yhi = C.X.Y_B, Y_C2
    cells = SC.initial_cells(ylo, yhi, graph_lo=Y_C2, graph_hi=Y_C2)
    res = os.path.join(C.HERE, 'cells_s2_results.jsonl')
    leaves = SC.run(cells, res, procs=int(os.environ.get('PROCS', '4')))
    json.dump(dict(gain=[str(C.B), str(C.E_TOP)], ylo=str(ylo), yhi=str(yhi), leaves=leaves),
              open(os.path.join(C.HERE, 'cells_s2_ledger.json'), 'w'))
    from collections import Counter
    print(Counter(r['status'] for r in leaves))
