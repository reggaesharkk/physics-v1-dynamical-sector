"""Physical ray cells [Y_B, Y_C2] for every gain in S2 (procedure of
slab/slab_cells.py: order fences, thinning, (z, e) Krawczyk, C^2 shooting),
Y_C2 = 7975/1000 (the chart ledger chain.py covers p_y - y <= 25/1000 + 10^-13).
Output: cells_s2_results.jsonl, cells_s2_ledger.json.
Usage: PROCS=4 python cells_s2.py"""
import s2config as C
import json, os, sys
from fractions import Fraction as Fr
import slab_cells as SC

Y_C2 = Fr(7975, 1000)

if __name__ == '__main__':
    ylo, yhi = C.X.Y_B, Y_C2
    cells = SC.initial_cells(ylo, yhi, graph_lo=Y_C2, graph_hi=Y_C2)
    res = os.path.join(C.HERE, 'cells_s2_results.jsonl')
    leaves = SC.run(cells, res, procs=int(os.environ.get('PROCS', '4')))
    json.dump(dict(gain=[str(C.B), str(C.E_TOP)], ylo=str(ylo), yhi=str(yhi), leaves=leaves),
              open(os.path.join(C.HERE, 'cells_s2_ledger.json'), 'w'))
    from collections import Counter
    print(Counter(r['status'] for r in leaves))
