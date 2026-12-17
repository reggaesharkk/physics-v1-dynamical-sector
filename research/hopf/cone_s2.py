"""Zone P- comparison pieces (global-closure/cone.py) for every gain in S2.
Same plan and acceptance as slab/slab_cone.py, gain ball S2.
Output: cone_s2_results.jsonl.  Usage: PROCS=4 python cone_s2.py"""
import s2config as C
import json, os
from multiprocessing import Pool
import cone

if __name__ == '__main__':
    outf = C.CONE_PATH
    done = set()
    if os.path.exists(outf):
        for line in open(outf):
            d = json.loads(line)
            done.add((d['zone'], d['bound'], d['j']))
    todo = [p for p in cone.plan('P-') if (p['zone'], p['bound'], p['j']) not in done]
    print('gain', C.SX.S.str(20), 'pieces to run', len(todo), flush=True)
    bad = 0
    with Pool(int(os.environ.get('PROCS', '2'))) as pool, open(outf, 'a') as f:
        for rec in pool.imap_unordered(cone.run_piece, todo, chunksize=4):
            f.write(json.dumps(rec) + '\n')
            f.flush()
            if rec['status'] != 'PASS':
                bad += 1
                print('NOT PASS', rec['bound'], rec['j'], rec['status'], flush=True)
    print('done; not pass:', bad)
