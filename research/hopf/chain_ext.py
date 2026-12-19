"""Extension of the blow-up chart ledger (chain.py) beyond delta = 25/1000 + 10^-13,
through the fold of the branch and the attracting part of the branch, up to
D_TOP = 8 + 10^-13 - Y_STAR, where Y_STAR is the lower end of the first
physical cell of cells_s2 that was left unresolved (all physical leaves below
Y_STAR are resolved).  The physical ledger is used on [Y_B, Y_STAR] only.

Each cell is processed by chain.cell (fences, validated first return,
parametric Krawczyk in (c, T, e) uniformly in delta, centre solve, first and
second derivative of the gain along the branch).  Two further labels are
assigned from the same certified data:

  INC      u2_valid and h1_cell > 0  (gain strictly increasing in delta)
  OUTSIDE  u2_valid and G misses S2, where
              G = K_centre,e + h1_cell * [-r, r],
              r = max(|d0 - dcm|, |d1 - dcm|)   (dcm the float centre scale),
           an enclosure of the gain of the unique zero in U for every delta in
           the cell (mean value theorem along the branch; h1_cell encloses h'
           on the cell as h'(dcm) + h''[-r', r'], recomputed here with r).
           OUTSIDE is preferred to DEC/INC when it holds: such a cell holds no
           periodic orbit with gain in S2.

The labels are recomputed exactly by assemble_s2 from the recorded balls.
Usage: PROCS=4 python chain_ext.py
"""
import json, os, sys
from fractions import Fraction as Fr
import chain as CH
import s2config as C
_cell = CH.cell
CH.EARLY_INFLATE = True
from flint import arb

Y_STAR = Fr(993482359391, 125000000000)   # 7.947858875128
D_BOT = Fr(25, 1000) + Fr(1, 10**13)
D_TOP = Fr(8) + Fr(1, 10**13) - Y_STAR


def labels(rec):
    """Gain enclosure and INC/OUTSIDE labels from a chain.cell record."""
    if 'u1_centre' not in rec or not rec.get('u2_valid'):
        return rec
    d0, d1 = Fr(rec['d0']), Fr(rec['d1'])
    dc = CH.F2a((d0 + d1) / 2)
    # r: radius about the float centre used by centre_box (dc.mid()); bounded above
    # by half the width plus the rounding of the centre
    r = arb(((CH.F2a(d1 - d0) / 2) + abs(dc - dc.mid())).upper())
    h1 = arb(rec['u1_centre'][2])
    h2 = arb(rec['u2_cell'][2])
    slope = h1 + h2 * arb(0, r.upper())
    ke = arb(rec['K_centre'][2])
    G = ke + slope * arb(0, r.upper())
    rec['slope_r'] = [slope.lower().str(15, radius=False), slope.upper().str(15, radius=False)]
    rec['G'] = [G.lower().str(20, radius=False), G.upper().str(20, radius=False)]
    if G.upper() < CH.F2a(C.B).lower() or G.lower() > CH.F2a(C.E_TOP).upper():
        rec['status'] = 'OUTSIDE'
    elif slope > 0:
        rec['status'] = 'INC'
    elif slope < 0:
        rec['status'] = 'DEC'
    return rec


def cell(task):
    return labels(_cell(task))


def initial_cells(lo=D_BOT, hi=D_TOP, w=Fr(1, 2000)):
    out, d = [], lo
    while d < hi:
        nxt = min(hi, d + w)
        out.append(dict(d0=str(d), d1=str(nxt)))
        d = nxt
    return out


if __name__ == '__main__' and os.environ.get('PART') == 'upper':
    # second worker for the upper half of the initial cells, in reverse order, with its
    # own results file (merged into chain_ext_results.jsonl afterwards); no ledger
    CH.cell = cell
    cells = initial_cells()
    CH.run(cells[len(cells) // 2:][::-1], os.path.join(C.HERE, 'chain_ext_results_upper.jsonl'),
           int(os.environ.get('PROCS', '2')))
elif __name__ == '__main__':
    CH.cell = cell                       # run() dispatches through the module attribute
    res = os.path.join(C.HERE, 'chain_ext_results.jsonl')
    leaves = CH.run(initial_cells(), res, int(os.environ.get('PROCS', '4')))
    json.dump(dict(gain=[str(C.B), str(C.E_TOP)], bottom=str(D_BOT), top=str(D_TOP), y_star=str(Y_STAR),
                   leaves=leaves), open(os.path.join(C.HERE, 'chain_ext_ledger.json'), 'w'))
    from collections import Counter
    print(Counter(r['status'] for r in leaves))
