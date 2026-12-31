"""Replay of width-box ledger entries by recomputation.

  BOX_TAG=B1 python verify_w.py KIND (--all [--shard k/n] | --sample N [--seed S]) [--procs P]

KIND: chart, joins, exterior, cells, floquet, cone (cone: set PART=k, the
kappa sub-slab of the part file, before the interpreter starts).  Each selected
entry is recomputed from its recorded input with the same validated procedure
and accepted only if the recomputed record agrees with the recorded one: for
chart cells the status and every certified box (c-bounds, window, U, K,
K_ends, K_centre, det B, centre jets, cell jets, h' and h'' bounds, hz box);
for graph cells the localisation box and the Krawczyk boxes; for joins,
Floquet entries and cone pieces the whole record.  --sample is a seeded
sampled revalidation, not a complete replay.  Prints W_REPLAY_ACCEPTED.
"""
import os
if os.environ.get('PART') is not None:
    import wslab
    _i, _j = wslab.cone_index(int(os.environ['PART']))
    _lo, _hi = wslab.part(_i, wslab.CONE_PARTS)
    os.environ['KSLAB'] = '%s,%s' % (_lo, _hi)
    if wslab.CONE_EZ > 1:
        os.environ['CONE_EZPART'] = str(_j)
import wconfig as C
import argparse, json, random, sys
from fractions import Fraction as Fr
from multiprocessing import Pool
OUT = C.OUT


def entries(kind):
    if kind == 'chart':
        return json.load(open(os.path.join(OUT, 'chart_ledger.json')))['leaves']
    if kind == 'joins':
        return json.load(open(os.path.join(OUT, 'joins.json')))
    if kind == 'exterior':
        return json.load(open(os.path.join(OUT, 'exterior_ledger.json')))['leaves']
    if kind == 'cells':
        return json.load(open(os.path.join(OUT, 'cells_ledger.json')))['leaves']
    if kind == 'floquet':
        return json.load(open(os.path.join(OUT, 'floquet.json')))
    if kind == 'cone':
        if os.environ.get('PART') is None:
            raise SystemExit('cone replay needs PART=k')
        return [json.loads(l) for l in open(C.cone_part_path(int(os.environ['PART'])))]
    raise SystemExit('unknown kind')


CHART_KEYS = ('status', 'test', 'c_bounds', 'window', 'U', 'K', 'K_ends', 'K_centre', 'detB', 'u1_centre',
              'u2_cell', 'u2_valid', 'h1_cell_bounds', 'h2_cell_bounds', 'hz_box')


def replay(args):
    kind, r = args
    if kind == 'chart':
        import wchart
        n = wchart.cell(dict(d0=r['d0'], d1=r['d1']))
        bad = [k for k in CHART_KEYS if n.get(k) != r.get(k)]
        return not bad, (r['d0'], r['status'], n['status'], bad)
    if kind == 'joins':
        import wjoins as J
        t = [q for q in J.tasks() if q['d'] == r['d']]
        n = J.one(t[0]) if t else {}
        return n == r, (r['d'], r['inside'], n.get('inside'))
    if kind == 'exterior':
        n = C.X.test_strip(dict(y0=r['y0'], y1=r['y1'], **{k: r[k] for k in ('pad', 'try_full') if k in r}))
        return n['status'] == r['status'], (r['y0'], r['status'], n['status'])
    if kind == 'cells':
        import wcells                        # installs the stage-2 refinement (OUTSIDE)
        SC = wcells.SC
        n = SC.test_cell(dict(y0=r['y0'], y1=r['y1']))
        ok = n['status'] == r['status']
        if ok and r['status'] != 'EXCLUDED':
            ok = n['stage1']['sigma'] == r['stage1']['sigma'] and all(
                n['stage2'].get(k) == r['stage2'].get(k) for k in ('U', 'K', 'K_y0', 'K_y1', 'de_box', 'gain_cell'))
        return ok, (r['y0'], r['status'], n['status'])
    if kind == 'floquet':
        import wfloquet as F
        t = dict(y0=r['y0'], y1=r['y1'], stage1=dict(sigma=r['sigma']))
        if 'd0' in r:
            t['d0'], t['label'] = r['d0'], r['label']
        n = F.one(t)
        return n == r, (r['y0'], r.get('tr'), n.get('tr'))
    if kind == 'cone':
        import cone
        p = {(q['bound'], q['j']): q for q in cone.plan('P-')}[(r['bound'], r['j'])]
        n = cone.run_piece(p)
        n['kslab'], n['wbox'] = r['kslab'], os.environ['WIDTH_BOX']
        same = all(n.get(k) == r.get(k) for k in r if k != 'seconds')     # 'seconds': wall time
        return same, ((r['bound'], r['j']), r['status'], n['status'])


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('kind')
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--shard', default='0/1')
    ap.add_argument('--sample', type=int, default=0)
    ap.add_argument('--seed', type=int, default=20261222)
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
    print(C.describe()['box'], a.kind, mode, flush=True)
    bad = 0
    with Pool(a.procs) as pool:
        for ok, info in pool.imap_unordered(replay, [(a.kind, e) for e in sel], chunksize=1):
            print('ok ' if ok else 'MISMATCH', info, flush=True)
            bad += not ok
    if bad:
        raise SystemExit('%d mismatches' % bad)
    print('W_REPLAY_ACCEPTED', a.kind, mode)
