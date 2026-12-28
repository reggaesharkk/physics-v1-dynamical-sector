"""Complete replay of the delta-chart and Floquet records of the Bautin box by
recomputation (BAUTIN.md, Section 12).

  BOX_TAG=BA python breplay.py bchart|floquet [--shard k/n] [--procs P]

bchart:  every leaf of box_BA/bchart_ledger.json is recomputed by bchart.cell
         from its interval [d0, d1]; it is accepted only if the status and
         every certified field (c-bounds, return window, U0, the final box U,
         the Krawczyk image K, both end enclosures, det B, their exact and
         outward records) agree exactly with the recorded leaf.
floquet: every delta-piece of every entry of box_BA/floquet_b.json is
         recomputed by bfloquet.piece_record (blow-up chart, from the recorded
         piece, c-range and return-time guess) and compared as a whole; the
         entry must be certified and its c-range must be the Krawczyk image
         of its delta-leaf in box_BA/bchart_ledger.json.
A shard is the entries i with i = k mod n; each shard is a complete replay of
its entries, the union of the n shards a complete replay of the ledger.
Prints BA_REPLAY_ACCEPTED.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wconfig as C                       # noqa: E402
import argparse, json                     # noqa: E402
from multiprocessing import Pool          # noqa: E402

BCHART_KEYS = ('status', 'test', 'c_bounds', 'window', 'U0', 'U0_exact', 'K', 'U', 'K_ends', 'detB',
               'U_exact', 'K_out', 'K_ends_out', 'detB_out', 'krawczyk')


def entries(kind):
    if kind == 'bchart':
        return json.load(open(os.path.join(C.OUT, 'bchart_ledger.json')))['leaves']
    if kind == 'floquet':
        return json.load(open(os.path.join(C.OUT, 'floquet_b.json')))
    raise SystemExit('unknown kind')


def replay(args):
    kind, r = args
    if kind == 'bchart':
        import bchart
        n = bchart.cell(dict(d0=r['d0'], d1=r['d1']))
        bad = [k for k in BCHART_KEYS if n.get(k) != r.get(k)]
        return not bad, (r['d0'], r['status'], n['status'], bad)
    import bfloquet as F
    leaf = {x['d0']: x for x in json.load(open(os.path.join(C.OUT, 'bchart_ledger.json')))['leaves']}.get(r['d0'])
    n = F.replay_one(r)
    ok = (r.get('ok') is True and leaf is not None and leaf['status'] == 'UNIQUE' and leaf['d1'] == r['d1']
          and r['c'] == leaf['K_out'][0] and n == r['pieces'])
    return ok, (r.get('d0'), [u.get('tr_lower') for u in r['pieces']], [u.get('tr_lower') for u in n])


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('kind')
    ap.add_argument('--shard', default='0/1')
    ap.add_argument('--procs', type=int, default=4)
    a = ap.parse_args()
    k, n = map(int, a.shard.split('/'))
    E = [e for i, e in enumerate(entries(a.kind)) if i % n == k]
    print(C.describe()['box'], a.kind, 'complete replay, shard %d/%d,' % (k, n), len(E), 'entries', flush=True)
    bad = 0
    with Pool(a.procs) as pool:
        for ok, info in pool.imap_unordered(replay, [(a.kind, e) for e in E], chunksize=1):
            if not ok:
                bad += 1
                print('MISMATCH', info, flush=True)
    if bad or not E:
        raise SystemExit('%d mismatches' % bad if bad else 'no entries')
    print('BA_REPLAY_ACCEPTED', a.kind, 'shard %d/%d' % (k, n))
