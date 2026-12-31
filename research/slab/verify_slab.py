"""Replay of slab ledger entries by recomputation.

  python verify_slab.py KIND (--all [--shard k/n] | --sample N [--seed S]) [--procs P]

KIND is one of exterior, cells, blowup, blowup_ext, cone, floquet, lyapunov.  Each selected entry is
recomputed from its recorded input (ordinate or s-interval, cone piece) with
the same validated procedure and is accepted only if the recomputed status
equals the recorded one; for graph cells the localisation box and the
Krawczyk boxes U, K_y0, K_y1 must also agree exactly.  --sample is a seeded
sampled revalidation, not a complete replay.  Prints SLAB_REPLAY_ACCEPTED.
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import fpenv
fpenv.ensure()
import argparse, json, os, random, sys
from fractions import Fraction as Fr
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def entries(kind):
    if kind == 'exterior':
        return json.load(open(os.path.join(HERE, 'exterior_slab_ledger.json')))['leaves']
    if kind == 'cells':
        return json.load(open(os.path.join(HERE, 'cells_ledger.json')))['leaves']
    if kind == 'blowup':
        return json.load(open(os.path.join(HERE, 'blowup5_ledger.json')))
    if kind == 'blowup_ext':
        return json.load(open(os.path.join(HERE, 'blowup_ext_ledger.json')))
    if kind == 'cone':
        return [json.loads(l) for l in open(os.path.join(HERE, 'cone_slab_results.jsonl'))]
    if kind == 'floquet':
        return json.load(open(os.path.join(HERE, 'floquet_slab.json')))
    if kind == 'lyapunov':
        return [json.load(open(os.path.join(HERE, 'lyapunov_slab.json')))]
    raise SystemExit('unknown kind')


def replay(args):
    kind, r = args
    if kind == 'exterior':
        import slab_exterior as SX
        n = SX.X.test_strip(dict(y0=r['y0'], y1=r['y1']))
        return n['status'] == r['status'], (r['y0'], r['status'], n['status'])
    if kind == 'cells':
        import slab_cells as SC
        n = SC.test_cell(dict(y0=r['y0'], y1=r['y1']))
        ok = n['status'] == r['status']
        if ok and r['status'] != 'EXCLUDED':
            ok = n['stage1']['sigma'] == r['stage1']['sigma'] and all(
                n['stage2'][k] == r['stage2'][k] for k in ('U', 'K_y0', 'K_y1'))
        return ok, (r['y0'], r['status'], n['status'])
    if kind == 'blowup':
        import blowup5 as B5
        st, _ = B5.cell(Fr(r['s'][0]), Fr(r['s'][1]))
        return st == r['status'], (r['s'][0], r['status'], st)
    if kind == 'blowup_ext':
        import blowup_ext as BX
        n = BX.one((r['s'][0], r['s'][1]))
        return n['status'] == r['status'] and n['cbounds'] == r['cbounds'], (r['s'][0], r['status'], n['status'])
    if kind == 'cone':
        import slab_cone
        import cone
        p = {(q['bound'], q['j']): q for q in cone.plan('P-')}[(r['bound'], r['j'])]
        n = cone.run_piece(p)
        return n['status'] == r['status'] and n['m'] == r['m'], ((r['bound'], r['j']), r['status'], n['status'])
    if kind == 'floquet':
        import floquet_slab as F
        n = F.one(dict(y0=r['y0'], y1=r['y1'], stage1=dict(sigma=r['sigma'])))
        return n == r, (r['y0'], r['tr'], n.get('tr'))
    if kind == 'lyapunov':
        import slab_lyap as L
        s0, out, c = L.slab_ray_radius(r['n'], r['r'])
        ok = str(s0) == r['s0'] and [str(v) for v in c] == r['c'] and all(o['ok'] for o in out)
        return ok, ('lyapunov', r['s0'], str(s0))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('kind')
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--shard', default='0/1')
    ap.add_argument('--sample', type=int, default=0)
    ap.add_argument('--seed', type=int, default=20261216)
    ap.add_argument('--procs', type=int, default=4)
    a = ap.parse_args()
    E = entries(a.kind)
    if a.all:
        k, n = map(int, a.shard.split('/'))
        sel = [e for i, e in enumerate(E) if i % n == k]
        mode = 'complete replay, shard %d/%d' % (k, n)
    else:
        sel = random.Random(a.seed).sample(E, min(a.sample, len(E)))
        mode = 'seeded sampled revalidation (%d of %d, seed %d), not a complete replay' % (len(sel), len(E), a.seed)
    print(a.kind, mode, flush=True)
    bad = 0
    with Pool(a.procs) as pool:
        for ok, info in pool.imap_unordered(replay, [(a.kind, e) for e in sel], chunksize=1):
            print('ok ' if ok else 'MISMATCH', info, flush=True)
            bad += not ok
    if bad:
        raise SystemExit('%d mismatches' % bad)
    print('SLAB_REPLAY_ACCEPTED', a.kind, mode)
