"""Regeneration of the cell ledger in the pinned floating-point environment.

The ledger of commit eb2cb68 was computed with the OpenBLAS kernels selected
for an AVX-512 CPU; its entries are valid certificates but replay bit for bit
only on such kernels (see fpenv.py).  This driver recomputes every cell of that
ledger, on the same grid, with the kernels pinned, splitting any cell that is
not certified, and writes cells_ledger.json with the environment recorded.

  PROCS=4 python regen_cells_pinned.py
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fpenv
fpenv.ensure()
import slab_cells as SC
import slab_exterior as SX
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
src = json.load(open(os.path.join(HERE, 'logs', 'cells_ledger_unpinned_grid.json')))
cells = [dict(y0=r[0], y1=r[1]) for r in src['cells']]
res = os.path.join(HERE, 'cells_pinned_results.jsonl')
leaves = SC.run(cells, res, procs=int(os.environ.get('PROCS', '4')))
json.dump(dict(gain=[str(SX.E_MINUS), str(SX.E_PLUS)], ylo=src['ylo'], yhi=src['yhi'],
               fpenv=fpenv.describe(), leaves=leaves),
          open(os.path.join(HERE, 'cells_ledger.json'), 'w'))
print(Counter(r['status'] for r in leaves))
