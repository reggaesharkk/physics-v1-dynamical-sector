"""Zone P- comparison pieces (global-closure/cone.py) for every gain in S.

The cone lemma uses only (F1), (F2) and the reference point p, which lies in
A_e for every e.  Each piece's backward variational integration is run with the
gain ball S (backward flights of length tau* = 3.4), so a PASS is valid for all
e in S simultaneously.  Output: cone_slab_results.jsonl (same format as
cone_results.jsonl).
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import fpenv
fpenv.ensure()
import json, os, sys
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'global-closure'))
import cone
import slab_exterior as SX
cone.GAIN = SX.S

if __name__ == '__main__':
    outf = os.path.join(HERE, 'cone_slab_results.jsonl')
    done = set()
    if os.path.exists(outf):
        for line in open(outf):
            d = json.loads(line)
            done.add((d['zone'], d['bound'], d['j']))
    todo = [p for p in cone.plan('P-') if (p['zone'], p['bound'], p['j']) not in done]
    print('pieces to run', len(todo), flush=True)
    bad = 0
    with Pool(int(os.environ.get('PROCS', '2'))) as pool, open(outf, 'a') as f:
        for rec in pool.imap_unordered(cone.run_piece, todo, chunksize=4):
            f.write(json.dumps(rec) + '\n')
            f.flush()
            if rec['status'] != 'PASS':
                bad += 1
                print('NOT PASS', rec['bound'], rec['j'], rec['status'], flush=True)
    print('done; not pass:', bad)
