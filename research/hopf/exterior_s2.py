"""Exterior exclusion [Y_L'', Y_B] for every gain in S2 (fences + gain-augmented
ribbons; the procedure of slab/slab_exterior.py with the gain ball S2 and the
attractor box K'' of s2config).  Output: exterior_s2_results.jsonl and
exterior_s2_ledger.json.  Usage: PROCS=4 python exterior_s2.py"""
import s2config as C
import json, os
from fractions import Fraction as Fr
X = C.X

if __name__ == '__main__':
    os.chdir(C.HERE)
    res = os.path.join(C.HERE, 'exterior_s2_results.jsonl')
    leaves = X.run(results=res, procs=int(os.environ.get('PROCS', '4')), min_w=Fr(1, 10**6))
    bad = [r for r in leaves if r['status'] != 'EXCLUDED']
    json.dump(dict(gain=[str(C.B), str(C.E_TOP)], Y_L=str(X.Y_L), Y_TOP=str(X.Y_B), leaves=leaves),
              open(os.path.join(C.HERE, 'exterior_s2_ledger.json'), 'w'))
    print('leaves', len(leaves), 'open', len(bad))
    for r in bad[:20]:
        print('OPEN', r['y0'], r['y1'], r.get('why'))
    print('S2_EXTERIOR_PASS' if not bad else 'S2_EXTERIOR_INCOMPLETE')
