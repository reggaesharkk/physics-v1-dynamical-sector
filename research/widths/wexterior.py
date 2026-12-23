"""Exterior exclusion [Y_L, Y_B] for every kappa in the slab and every width
in the box (fences of Lemma F + gain-augmented ribbons: the procedure of
slab/slab_exterior.py and hopf/exterior_s2.py with the kappa slab, the width
balls and the absorbing box of wconfig).  Y_L is the lower y-bound of that
box.  Output: box_<tag>/exterior_results.jsonl, exterior_ledger.json.
Usage: PROCS=4 python wexterior.py   |   python wexterior.py sample N"""
import wconfig as C
import json, os, sys, time
from fractions import Fraction as Fr
X = C.X

if __name__ == '__main__' and sys.argv[1:2] == ['sample']:
    import random
    strips = X.initial_strips()
    random.seed(int(sys.argv[3]) if len(sys.argv) > 3 else 1)
    for t in random.sample(strips, int(sys.argv[2])):
        t0 = time.time()
        r = X.test_strip(t)
        print(r['status'], float(Fr(r['y0'])), r.get('method'), r.get('why'), round(time.time() - t0, 1), flush=True)
elif __name__ == '__main__':
    res = os.path.join(C.OUT, 'exterior_results.jsonl')
    leaves = X.run(results=res, procs=int(os.environ.get('PROCS', '4')), min_w=Fr(1, 10**6))
    bad = [r for r in leaves if r['status'] != 'EXCLUDED']
    json.dump(dict(box=C.describe(), Y_L=str(X.Y_L), Y_TOP=str(X.Y_B), leaves=leaves),
              open(os.path.join(C.OUT, 'exterior_ledger.json'), 'w'))
    print('leaves', len(leaves), 'open', len(bad))
    for r in bad[:20]:
        print('OPEN', r['y0'], r['y1'], r.get('why'))
    print('W_EXTERIOR_PASS' if not bad else 'W_EXTERIOR_INCOMPLETE')
    if bad:
        raise SystemExit(1)          # stops run_box.sh (FAILED.md W14)
