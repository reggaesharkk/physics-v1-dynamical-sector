"""Replay of S2 ledger entries by recomputation.

  python verify_s2.py KIND (--all [--shard k/n] | --sample N [--seed S]) [--procs P]

KIND: chain, chain_ext, joins, exterior, cells, cone, floquet.  Each selected entry is recomputed
from its recorded input with the same validated procedure and accepted only if
the recomputed status equals the recorded one; for UNIQUE chart cells the boxes
U, K, K_ends and the slope bounds, and for graph cells the localisation box
and the Krawczyk boxes, must agree exactly.  --sample is a seeded sampled
revalidation, not a complete replay.  Prints S2_REPLAY_ACCEPTED.
"""
import s2config as C
import argparse, json, os, random, sys
from fractions import Fraction as Fr
from multiprocessing import Pool
HERE = C.HERE


def entries(kind):
    if kind == 'chain':
        return json.load(open(os.path.join(HERE, 'chain_ledger.json')))['leaves']
    if kind == 'chain_ext':
        return json.load(open(os.path.join(HERE, 'chain_ext_ledger.json')))['leaves']
    if kind == 'joins':
        return json.load(open(os.path.join(HERE, 'joins_s2.json')))
    if kind == 'exterior':
        return json.load(open(os.path.join(HERE, 'exterior_s2_ledger.json')))['leaves']
    if kind == 'cells':
        return json.load(open(os.path.join(HERE, 'cells_s2_ledger.json')))['leaves']
    if kind == 'cone':
        return [json.loads(l) for l in open(C.CONE_PATH)]
    if kind == 'floquet':
        return json.load(open(os.path.join(HERE, 'floquet_s2.json')))
    raise SystemExit('unknown kind')


CHAIN_KEYS = ('status', 'c_bounds', 'U', 'K', 'K_ends', 'K_centre', 'u1_centre', 'u2_cell', 'h1_cell_bounds',
              'h2_cell_bounds')


def replay(args):
    kind, r = args
    if kind == 'chain':
        import chain
        n = chain.cell(dict(d0=r['d0'], d1=r['d1']))
        ok = all(n.get(k) == r.get(k) for k in CHAIN_KEYS)
        return ok, (r['d0'], r['status'], n['status'])
    if kind == 'chain_ext':
        import chain_ext
        n = chain_ext.cell(dict(d0=r['d0'], d1=r['d1']))
        ok = all(n.get(k) == r.get(k) for k in CHAIN_KEYS + ('K_centre', 'G', 'slope_r'))
        return ok, (r['d0'], r['status'], n['status'])
    if kind == 'joins':
        import joins_s2 as J
        t = [q for q in J.tasks() if q['d'] == r['d']]
        n = J.one(t[0]) if t else {}
        return n == r, (r['d'], r['inside'], n.get('inside'))
    if kind == 'exterior':
        n = C.X.test_strip(dict(y0=r['y0'], y1=r['y1']))
        return n['status'] == r['status'], (r['y0'], r['status'], n['status'])
    if kind == 'cells':
        import cells_s2                      # installs the S2 stage-2 refinement (OUTSIDE)
        import slab_cells as SC
        n = SC.test_cell(dict(y0=r['y0'], y1=r['y1']))
        ok = n['status'] == r['status']
        if ok and r['status'] != 'EXCLUDED':
            ok = n['stage1']['sigma'] == r['stage1']['sigma'] and all(
                n['stage2'].get(k) == r['stage2'].get(k) for k in ('U', 'K', 'K_y0', 'K_y1', 'de_box', 'gain_cell'))
        return ok, (r['y0'], r['status'], n['status'])
    if kind == 'cone':
        import cone
        p = {(q['bound'], q['j']): q for q in cone.plan('P-')}[(r['bound'], r['j'])]
        n = cone.run_piece(p)
        return n['status'] == r['status'] and n['m'] == r['m'], ((r['bound'], r['j']), r['status'], n['status'])
    if kind == 'floquet':
        import floquet_s2 as F
        t = dict(y0=r['y0'], y1=r['y1'], stage1=dict(sigma=r['sigma']))
        if 'd0' in r:
            t['d0'] = r['d0']
        n = F.one(t)
        return n == r, (r['y0'], r['tr'], n.get('tr'))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('kind')
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--shard', default='0/1')
    ap.add_argument('--sample', type=int, default=0)
    ap.add_argument('--seed', type=int, default=20261217)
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
    print('S2_REPLAY_ACCEPTED', a.kind, mode)
