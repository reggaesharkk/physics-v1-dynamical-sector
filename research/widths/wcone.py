"""Zone P- comparison pieces (global-closure/cone.py) for every kappa in the
slab and every width in the box.  Same plan and acceptance as
slab/slab_cone.py and hopf/cone_s2.py.  Output: box_<tag>/cone_results.jsonl.
Usage: PROCS=4 PART=k python wcone.py   (k = 0..CONE_PARTS-1: kappa sub-slab k)"""
import os
import wslab
_K = int(os.environ['PART'])
_lo, _hi = wslab.part(_K, wslab.CONE_PARTS)
os.environ['KSLAB'] = '%s,%s' % (_lo, _hi)
import wconfig as C
import json, os, sys
from multiprocessing import Pool
import cone

if __name__ == '__main__':
    outf = C.cone_part_path(_K)
    done = set()
    if os.path.exists(outf):
        for line in open(outf):
            d = json.loads(line)
            done.add((d['zone'], d['bound'], d['j']))
    todo = [p for p in cone.plan('P-') if (p['zone'], p['bound'], p['j']) not in done]
    if len(sys.argv) > 1:
        todo = todo[:int(sys.argv[1])]
    print('box', C.describe()['box'], 'kappa', C.SX.S.str(20), 'pieces to run', len(todo), flush=True)
    bad = 0
    with Pool(int(os.environ.get('PROCS', '2'))) as pool, open(outf, 'a') as f:
        for rec in pool.imap_unordered(cone.run_piece, todo, chunksize=4):
            rec['kslab'] = [str(_lo), str(_hi)]
            rec['wbox'] = os.environ['WIDTH_BOX']
            f.write(json.dumps(rec) + '\n')
            f.flush()
            if rec['status'] != 'PASS':
                bad += 1
                print('NOT PASS', rec['bound'], rec['j'], rec['status'], flush=True)
    print('done; not pass:', bad)
