"""Physical ray cells [Y_B, Y_STAR_W] for every kappa in the slab and every
width in the box: the procedure of hopf/cells_s2.py (order fences, thinning,
(z, kappa) Krawczyk, C^2 shooting, label OUTSIDE) on the width modules.
Y_STAR_W = Y_STAR - 2/100 = 7.927858875128 is the lower end of the chart
ledger (wchart.py covers p_y - y <= D_EXT = 8 + 1e-13 - Y_STAR_W; wslab.py).
Output: box_<tag>/cells_results.jsonl, cells_ledger.json.
Usage: PROCS=4 python wcells.py   |   python wcells.py sample N"""
import wconfig as C
import json, os, sys, time
from fractions import Fraction as Fr
import cells_s2 as CS        # imports s2config = wconfig; installs the OUTSIDE label
SC = CS.SC
from wslab import Y_STAR_W as Y_STAR      # lower end of the chart ledger (wslab.py)
assert CS.Y_STAR == __import__('wslab').Y_STAR

if __name__ == '__main__' and sys.argv[1:2] == ['sample']:
    import random
    cells = SC.initial_cells(C.X.Y_B, Y_STAR, graph_lo=Y_STAR, graph_hi=Y_STAR)
    random.seed(int(sys.argv[3]) if len(sys.argv) > 3 else 1)
    pick = random.sample(cells, int(sys.argv[2])) + cells[-3:]
    for t in pick:
        t0 = time.time()
        r = SC.test_cell(t)
        print(r['status'], float(Fr(r['y0'])), float(Fr(r['y1']) - Fr(r['y0'])), r.get('why'),
              r.get('stage2', {}).get('gain_cell'), round(time.time() - t0, 1), flush=True)
elif __name__ == '__main__':
    ylo, yhi = C.X.Y_B, Y_STAR
    cells = SC.initial_cells(ylo, yhi, graph_lo=yhi, graph_hi=yhi)
    res = os.path.join(C.OUT, 'cells_results.jsonl')
    leaves = SC.run(cells, res, procs=int(os.environ.get('PROCS', '4')))
    json.dump(dict(box=C.describe(), ylo=str(ylo), yhi=str(yhi), leaves=leaves),
              open(os.path.join(C.OUT, 'cells_ledger.json'), 'w'))
    from collections import Counter
    print(Counter(r['status'] for r in leaves))
    if any(r['status'] != 'EXCLUDED' for r in leaves):
        raise SystemExit(1)          # stops run_box.sh (FAILED.md W14)
