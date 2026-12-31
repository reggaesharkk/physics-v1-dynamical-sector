"""Independent acceptance check of exterior_ledger.json.

Structure (always, exact rational arithmetic):
  * Y_L equals the lower y-bound of Lemma K' recomputed from scratch (kbox.iterate),
    Y_B equals the lower end of the Theorem B ledger (exclusion_outer_ledger.json);
  * the leaves tile [Y_L, Y_B] exactly, in order, without gaps or overlaps;
  * every leaf is EXCLUDED by one of: full-lower-fence at z = z_u of K',
    fences (z_l >= z_h), or fences + ribbon whose parts tile [z_l, z_h] exactly
    and each pass test C0 or L; fence records report a certified exit.
Recomputation (--recheck N, or --all for a complete replay): re-executes the
fences and ribbon parts of N random leaves (seeded) with exterior.py and
requires the same verdicts.
"""
import argparse, json, random, sys, time
from fractions import Fraction as F


def reject(msg):
    print('REJECT:', msg)
    sys.exit(1)


def structure(L):
    import kbox
    K, _ = kbox.iterate()
    if F(L['Y_L']) != K['yl']:
        reject('Y_L differs from Lemma K\' bound')
    outer = json.load(open('exclusion_outer_ledger.json'))
    if F(L['Y_B']) != F(outer['y0']):
        reject('Y_B differs from the Theorem B lower end')
    leaves = L['leaves']
    pos = F(L['Y_L'])
    for r in leaves:
        y0, y1 = F(r['y0']), F(r['y1'])
        if y0 != pos or not y0 < y1:
            reject('tiling at %s' % r['y0'])
        pos = y1
        if r['status'] != 'EXCLUDED':
            reject('leaf not excluded %s' % r['y0'])
        m = r.get('method')
        if m == 'full-lower-fence':
            if F(r['zl']) != K['zu'] or not r['lower']['ok']:
                reject('full fence %s' % r['y0'])
        elif m in ('fences', 'fences+ribbon'):
            zl, zh = F(r['zl']), F(r['zh'])
            if not (r['upper']['ok'] and r['lower']['ok']):
                reject('fence flags %s' % r['y0'])
            if m == 'fences':
                if zl < zh:
                    reject('fences do not meet %s' % r['y0'])
            else:
                if not zl < zh:
                    reject('ribbon order %s' % r['y0'])
                parts = r['ribbon']['parts']
                p = zl
                for q in parts:
                    a, b = F(q['z'][0]), F(q['z'][1])
                    if a != p or not a < b or not q['ok'] or q.get('test') not in ('C0', 'L'):
                        reject('ribbon part %s %s' % (r['y0'], q.get('z')))
                    if q['test'] == 'C0' and not (q['Py'][1] < float(y0) or q['Py'][0] > float(y1)):
                        reject('C0 record inconsistent %s' % r['y0'])
                    if q['test'] == 'L' and q['G'][0] <= 0 <= q['G'][1]:
                        reject('L record inconsistent %s' % r['y0'])
                    p = b
                if p != zh or not r['ribbon']['ok']:
                    reject('ribbon cover %s' % r['y0'])
        else:
            reject('method %s' % m)
    if pos != F(L['Y_B']):
        reject('tiling does not reach Y_B')
    return K


def recheck(r):
    import exterior as X
    y0, y1 = F(r['y0']), F(r['y1'])
    if r['method'] == 'full-lower-fence':
        return X.fence(y1, F(r['zl']), -1)['ok']
    zl, zh = F(r['zl']), F(r['zh'])
    if not (X.fence(y0, zh, +1)['ok'] and X.fence(y1, zl, -1)['ok']):
        return False
    if r['method'] == 'fences':
        return True
    for q in r['ribbon']['parts']:
        if not X.ribbon_box(y0, y1, F(q['z'][0]), F(q['z'][1]))['ok']:
            return False
    return True


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--ledger', default='exterior_ledger.json')
    ap.add_argument('--recheck', type=int, default=0)
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--seed', type=int, default=20261214)
    ap.add_argument('--procs', type=int, default=1)
    ap.add_argument('--shard', default='0/1', help='i/n: with --all, replay leaves with index = i mod n')
    a = ap.parse_args()
    L = json.load(open(a.ledger))
    structure(L)
    n = len(L['leaves'])
    print('structure: %d leaves tile [Y_L, Y_B] = [%.9f, %.12f] exactly' % (n, float(F(L['Y_L'])), float(F(L['Y_B']))))
    si, sn = map(int, a.shard.split('/'))
    sel = list(range(si, n, sn)) if a.all else sorted(random.Random(a.seed).sample(range(n), min(a.recheck, n)))
    if sel:
        t0 = time.time()
        leaves = [L['leaves'][i] for i in sel]
        if a.procs > 1:
            from multiprocessing import Pool
            with Pool(a.procs) as pool:
                ok = pool.map(recheck, leaves, chunksize=1)
        else:
            ok = [recheck(r) for r in leaves]
        bad = [i for i, o in zip(sel, ok) if not o]
        if bad:
            reject('recomputation failed for leaves %s' % bad[:10])
        print('recomputed %d leaves (%s), all excluded, %.1f s' % (len(sel), ('complete replay' if sn == 1 else 'complete replay, shard %d of %d' % (si, sn)) if a.all else 'seeded sample', time.time() - t0))
    print('EXTERIOR_ACCEPTED')
