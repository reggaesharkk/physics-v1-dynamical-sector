"""Exclusion on the lower ray outside the attracting cycle (zone A-, Theorem B).

Uses exclusion.py unchanged, with the comparison curves of cone_outer.py:
  cycle cell   : y_a - W <= y < y_a*   (Krawczyk parallelogram of C_a)
  zone A-      : y_a - T_OUT + 1e-9 <= y <= y_a - W  (cells excluded by the l-test)
Output: exclusion_outer_results.jsonl (checkpoint), exclusion_outer_ledger.json."""
import json, os, sys, time
from fractions import Fraction as Fr
from multiprocessing import Pool
import exclusion as X
import cone_outer as CO
from references import CYCLES

YA = Fr(CYCLES['attracting']['y'])
LOW = YA - CO.T_OUT + Fr(1, 10**9)
WMAX, RATIO = Fr(5, 10**5), 8


def load():
    pieces = {}
    for line in open('cone_outer_results.jsonl'):
        d = json.loads(line)
        X.need(d['status'] == 'PASS', 'outer piece not certified', d['bound'], d['j'])
        pieces.setdefault(d['bound'], {})[d['j']] = d
    knots = {}
    for p in CO.plan():
        got = pieces.get(p['bound'], {}).get(p['j'])
        X.need(got is not None, 'missing outer piece', p['bound'], p['j'])
        for key in ('m', 'zeta0', 's0', 's1', 'sgn', 'ref'):
            X.need(got[key] == p[key], 'outer piece differs from plan', p['bound'], p['j'], key)
    for bound, ps in pieces.items():
        n = len(ps)
        X.need(sorted(ps) == list(range(n)), 'outer gap', bound)
        kn = [Fr(0)]
        for j in range(n):
            q = ps[j]
            X.need(Fr(q['zeta0']) == kn[-1], 'outer chain', bound, j)
            kn.append(kn[-1] + q['sgn'] * Fr(q['m']) * X.PIECE)
        knots[('A-', bound)] = kn
    return knots


def init():
    X.EXTRA_ZONES['A-'] = ('attracting', -1, CO.T_OUT)
    X.EXTRA_SLOPE['A-'] = CO.slope_model
    X.init()
    X.CONE.update(load())


def initial_cells():
    cells, pos, stop = [], YA - X.W_CYC, LOW
    while pos != stop:
        s = YA - pos
        w = min(s / RATIO, WMAX)
        w = Fr(int(w * 10**15) or 1, 10**15)
        nxt = max(pos - w, stop)
        cells.append(dict(zone='A-', y0=str(nxt), y1=str(pos)))
        pos = nxt
    return cells


def run(results='exclusion_outer_results.jsonl', procs=4):
    done = {}
    if os.path.exists(results):
        for line in open(results):
            r = json.loads(line)
            done[X.key(r)] = r
    frontier, leaves = initial_cells(), []
    with Pool(procs, initializer=init) as pool, open(results, 'a') as fh:
        while frontier:
            todo = [c for c in frontier if X.key(c) not in done]
            print('frontier', len(frontier), 'to run', len(todo), flush=True)
            for r in pool.imap_unordered(X.worker, todo, chunksize=1):
                done[X.key(r)] = r
                fh.write(json.dumps(r) + '\n')
                fh.flush()
            nxt = []
            for c in frontier:
                r = done[X.key(c)]
                if r['status'] == 'EXCLUDED':
                    leaves.append(r)
                elif Fr(c['y1']) - Fr(c['y0']) > 2 * X.MIN_W:
                    nxt.extend(X.split(c, r))
                else:
                    leaves.append(dict(r, status='UNRESOLVED'))
            frontier = nxt
    return sorted(leaves, key=lambda l: Fr(l['y0']))


if __name__ == '__main__':
    t0 = time.time()
    init()
    leaves = run(procs=int(os.environ.get('PROCS', '4')))
    X.need(Fr(leaves[0]['y0']) == LOW and Fr(leaves[-1]['y1']) == YA - X.W_CYC, 'outer ends')
    for p, q in zip(leaves, leaves[1:]):
        X.need(Fr(p['y1']) == Fr(q['y0']), 'outer coverage gap')
    cyc = X.krawczyk_cell('attracting', 'A-', X.W_CYC)
    unresolved = [l for l in leaves if l['status'] != 'EXCLUDED']
    L = dict(zone='A-', y0=str(LOW), y1=str(YA - X.W_CYC), T_OUT=str(CO.T_OUT), W_CYC=str(X.W_CYC),
             cycle_cell=dict(cyc, status='CERTIFIED_CYCLE_NEIGHBOURHOOD'), cells=len(leaves),
             unresolved=[(l['y0'], l['y1']) for l in unresolved], accepted=not unresolved,
             seconds=round(time.time() - t0, 1),
             leaves=[dict(zone='A-', y0=l['y0'], y1=l['y1'], status=l['status'], test=l.get('test')) for l in leaves])
    json.dump(L, open('exclusion_outer_ledger.json', 'w'), indent=1)
    print(json.dumps(dict(cells=len(leaves), unresolved=len(unresolved), accepted=L['accepted'])))
    print('OUTER_EXCLUSION_PASS' if L['accepted'] else 'OUTER_EXCLUSION_NOT_PASS')
