"""Blow-up chart cells (research/widths/wchart.py) on the Bautin box, used for
existence, uniqueness and completeness only (BAUTIN.md, Section 5).

Each cell [d0, d1] runs steps 1-3 of wchart.cell unchanged (c-range from the
zone P- cone or the order fences, one validated first return, parametric
Krawczyk over U = (c, T, kappa)) and stops there:
  EXCLUDED  the first return misses the ray (no periodic orbit crosses there);
  OUTSIDE   the Krawczyk gain enclosure misses the kappa slab;
  UNIQUE    for every delta in the cell and every width in the box exactly one
            zero of the shooting residual lies in U, inside the Krawczyk box K.
No second-order labels are computed: on [0, DELTA_LINK] the gain along the
branch is read from the symmetric chart in s (schart.py) through the bridge
(bassemble.py); from DELTA_LINK on every cell must be OUTSIDE or EXCLUDED.
Usage: BOX_TAG=BA PROCS=4 python bchart.py   -> box_BA/bchart_results.jsonl, bchart_ledger.json
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wconfig as C                       # noqa: E402  (this directory: the Bautin box registry)
import json, time                         # noqa: E402
from fractions import Fraction as Fr      # noqa: E402
import wchart as WC                       # noqa: E402  (research/widths, unchanged)
import bexact as X                        # noqa: E402
from wchart import (c_bounds, first_return_window, krawczyk_cell, solve, U0, F2a, ball, s,   # noqa: E402
                    GAIN, arb)

# Cells whose left end is at or beyond D_FORCE lie beyond the reach of the
# symmetric chart (delta+(S_TOP) > 0.02756, schart_run.py): such a cell must be
# OUTSIDE or EXCLUDED, and a UNIQUE cell there is returned OPEN so that
# wchart.run halves it (its gain enclosure then narrows).
D_FORCE = Fr(55, 2000)
WIDTH = Fr(1, 2000)               # beyond 25/1000 + 10^-13, up to D_WIDE
D_WIDE = Fr(35, 1000)
WIDTH_WIDE = Fr(1, 1000)          # beyond D_WIDE (far above the slab: tested at 0.05)


def cell(task):
    """wchart.cell, steps 1-3 and the OUTSIDE test, verbatim; then UNIQUE."""
    d0, d1 = Fr(task['d0']), Fr(task['d1'])
    t0 = time.time()
    rec = dict(d0=str(d0), d1=str(d1), box=C.TAG)
    try:
        clo, chi = c_bounds(d0, d1)
        rec['c_bounds'] = [str(clo), str(chi)]
        Tg = solve(float((d0 + d1) / 2), U0)[1]
        st, win, hist = first_return_window(d0, d1, clo, chi, Tg)
        rec['return'] = hist
        if st == 'EXCLUDED':
            rec.update(status='EXCLUDED', test='return', sec=round(time.time() - t0, 1))
            return rec
        clo, chi, tau = win
        rec['window'] = [str(clo), str(chi), s(tau, 16)]
        dc = F2a((d0 + d1) / 2)
        dcm = dc.mid()
        rd = arb((abs(dc - dcm) + F2a((d1 - d0) / 2)).upper())
        ends = [F2a(d0), F2a(d1)]
        pr = [solve(float(x), U0) for x in (d0, d1)]
        ce = 4e-7 + 1e-3 * float(d1 - d0)
        Uc = ball(F2a(clo).lower(), F2a(chi).upper()).union(arb(min(p[0] for p in pr) - 1e-5)).union(
            arb(max(p[0] for p in pr) + 1e-5))
        UT = tau.union(arb(min(p[1] for p in pr) - 1e-4)).union(arb(max(p[1] for p in pr) + 1e-4))
        Ue = GAIN.union(arb(min(p[2] for p in pr) - ce)).union(arb(max(p[2] for p in pr) + ce))
        U = [Uc, UT, Ue]
        assert Uc.lower() <= F2a(clo).lower() and F2a(chi).upper() <= Uc.upper()
        assert UT.lower() <= tau.lower() and tau.upper() <= UT.upper()
        assert Ue.lower() <= GAIN.lower() and GAIN.upper() <= Ue.upper()
        rec['U0'] = [s(x, 16) for x in U]
        rec['U0_exact'] = [X.exact(x) for x in U]
        it = []
        status, U, K, Ke, B, Rd, Rz = krawczyk_cell(dcm, rd, U, ends, it)
        rec['krawczyk'] = it
        if status != 'UNIQUE':
            rec.update(status=status or 'OPEN', why=None if status else 'krawczyk', sec=round(time.time() - t0, 1))
            return rec
        Kb = [K[i, 0] for i in range(3)]
        rec['K'] = [s(x, 20) for x in Kb]
        rec['U'] = [s(x, 20) for x in U]
        rec['K_ends'] = [[s(Ke[j][i, 0], 20) for i in range(3)] for j in range(2)]
        rec['detB'] = s(B.det(), 10)
        rec['U_exact'] = [X.exact(x) for x in U]
        rec['K_out'] = [X.outward(x) for x in Kb]
        rec['K_ends_out'] = [[X.outward(Ke[j][i, 0]) for i in range(3)] for j in range(2)]
        rec['detB_out'] = X.outward(B.det())
        if Kb[2].upper() < GAIN.lower() or Kb[2].lower() > GAIN.upper():
            rec.update(status='OUTSIDE', test='K', sec=round(time.time() - t0, 1))
            return rec
        if d0 >= D_FORCE:
            rec.update(status='OPEN', why='unique cell beyond D_FORCE (gain meets the slab)',
                       sec=round(time.time() - t0, 1))
            return rec
        rec.update(status='UNIQUE', test='krawczyk', sec=round(time.time() - t0, 1))
        return rec
    except ArithmeticError as ex:
        rec.update(status='OPEN', why=str(ex)[:120], sec=round(time.time() - t0, 1))
        return rec


def initial_cells(top=None):
    """The hopf/chain.py grid of wchart.initial_cells on [0, 25/1000 + 10^-13]
    (cells of width 10^-5 at delta = 0, growing), then width WIDTH up to D_WIDE
    and WIDTH_WIDE up to D_EXT."""
    top = WC.D_EXT if top is None else top
    out, d = [], Fr(0)
    for c in WC.initial_cells():
        if Fr(c['d1']) <= Fr(25, 1000) + Fr(1, 10**13):
            out.append(dict(d0=c['d0'], d1=c['d1']))
            d = Fr(c['d1'])
    while d < top:
        nxt = min(d + (WIDTH if d < D_WIDE else WIDTH_WIDE), top)
        out.append(dict(d0=str(d), d1=str(nxt)))
        d = nxt
    return out


WC.cell = cell                            # wchart.run maps this function over the grid (fork)

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'run'
    if mode == 'test':
        rec = cell(dict(d0=sys.argv[2], d1=sys.argv[3]))
        rec.pop('return', None)
        print(json.dumps(rec, indent=1))
    else:
        res = os.path.join(C.OUT, 'bchart_results.jsonl')
        leaves = WC.run(initial_cells(), res, int(os.environ.get('PROCS', '4')))
        json.dump(dict(box=C.describe(), top=str(WC.D_EXT), d_force=str(D_FORCE), leaves=leaves),
                  open(os.path.join(C.OUT, 'bchart_ledger.json'), 'w'))
        print('BCHART_DONE', len(leaves))
