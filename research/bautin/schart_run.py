"""The s-chart over the Bautin box (BAUTIN.md, Sections 3-5).

E_z columns [E0, E1] (E_COLS) cover N = [431041/10^6, 4312/10^4]; each column
is cut in s into cells on [0, S_TOP]:
  CONVEX cells (kind 'C', width 2*10^-6) on [0, s_conv(E0)], where K'' > 0
         must be certified (the fold, when there is one, lies there);
  INC cells (kind 'I') beyond, where K' > 0 must be certified.
A cell is certified by schart.certify_cell (Krawczyk over the cell, mean value
forms in s and E_z, second derivatives from the C^2 data over the cell).  A
cell whose label is not certified is halved (down to width 2.5*10^-7).
The float model below (K'(s, E) ~ KSE (E - E_B) + KSS s) only chooses the
cell widths and the Newton starting points; it carries no proof weight.

Joins: at each common end s* of two cells of a column, a point Krawczyk box
(s = s* thin, E_z the column) contained in the Krawczyk boxes Y of both
cells, so that the zero curves of the two cells coincide at s*.

Usage:  PROCS=4 python schart_run.py cells     -> box_BA/schart_results.jsonl, schart_ledger.json
        PROCS=4 python schart_run.py joins     -> box_BA/schart_joins.jsonl
        PROCS=4 python schart_run.py ejoins    -> box_BA/schart_ejoins.jsonl (columns at s = 0)
        PROCS=4 python schart_run.py replay cells|joins|ejoins [--shard k/n]
        python schart_run.py grid               (print the grid)
"""
import json, os, sys, time
from fractions import Fraction as Fr
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import schart as SC                       # noqa: E402
import bexact as X                        # noqa: E402
from flint import arb                     # noqa: E402

OUT = os.path.join(HERE, 'box_BA')
E_COLS = [Fr(431041, 10**6)] + [Fr(431050 + 10 * k, 10**6) for k in range(16)]
S_TOP = Fr(7, 10**4)
W_CONVEX = Fr(2, 10**6)
W_MIN = Fr(1, 4 * 10**6)
WIDTHS = [Fr(k, 10**7) for k in (400, 300, 200, 150, 100, 70, 50, 40, 30, 20)]
K_TOP = Fr(1622597, 312500)
K_LO = Fr(51923059, 10**7)

# float model (no proof weight)
EB, KSE, KSS = 0.431106009244, 29.05, 30.0
Y_REF = [0.4326845018338048, -1.583660389931284, 0.6378176196324602, 8.009894398177824,
         -3.105198442584296, 5.192307729632819]
S_REF, E_REF = 5e-5, 0.4311060
YS = [-0.156, 5.370, -2.453, 7.463, 5.665, 0.001493]
YE = [0.0001, 2.0728, -0.8402, -0.0015, 3.3395, 0.0015]


def guess(s, E):
    return [Y_REF[i] + YS[i] * (float(s) - S_REF) + YE[i] * (float(E) - E_REF) for i in range(6)]


def s_conv(E0):
    return Fr(0.967 * max(0.0, EB - float(E0)) + 8e-6).limit_denominator(10**7)


def column_cells(E0, E1):
    out, s = [], Fr(0)
    sc = s_conv(E0)
    while s < sc:
        out.append(dict(E0=str(E0), E1=str(E1), s0=str(s), s1=str(s + W_CONVEX), kind='C'))
        s += W_CONVEX
    hE = float(E1 - E0) / 2
    while s < S_TOP:
        kp = KSE * (float(E0) - EB) + KSS * float(s)          # K' at the lower-left corner of the cell
        w = WIDTHS[-1]
        for w in WIDTHS:
            hs = float(w) / 2
            if kp > 1.5 * ((5.6e6 * hs + 1.5e6 * hE) * hs + 0.6 * hE) + 2e-8:
                break
        nxt = min(s + w, S_TOP)
        out.append(dict(E0=str(E0), E1=str(E1), s0=str(s), s1=str(nxt), kind='I'))
        s = nxt
    return out


def grid():
    out = []
    for E0, E1 in zip(E_COLS, E_COLS[1:]):
        out += column_cells(E0, E1)
    return out


def key(t):
    return (t['E0'], t['E1'], t['s0'], t['s1'])


def label(rec, kind):
    """CONVEX (kind C) needs inf K'' > 0, INC (kind I) inf K' > 0; else OPEN."""
    if rec['status'] != 'OPEN':
        want = {'C': 'CONVEX', 'I': 'INC'}[kind]
        flags = rec['flags']
        ok = flags['convex'] if want == 'CONVEX' else flags['inc']
        rec['status'] = want if ok else 'OPEN'
        if not ok:
            rec['why'] = 'label %s not certified' % want
    return rec


def cell(task, yc_fixed=None, Y_fixed=None):
    s0, s1, E0, E1 = (Fr(task[k]) for k in ('s0', 's1', 'E0', 'E1'))
    t0 = time.time()
    rec = dict(task)
    try:
        g = guess((s0 + s1) / 2, (E0 + E1) / 2)
        rec.update(certify(s0, s1, E0, E1, g, yc_fixed=yc_fixed, Y_fixed=Y_fixed))
    except ArithmeticError as ex:
        rec.update(status='OPEN', why=str(ex)[:160])
    rec['sec'] = round(time.time() - t0, 1)
    return label(rec, task['kind'])


# replay: every certified field of a leaf, recomputed from its recorded centre and box
CELL_KEYS = ('status', 'flags', 'y_center', 'Y', 'K', 'Kp', 'Kpp', 'KsE', 'Kp_centre', 'K_centre',
             'kappa_minus_kH', 'ys', 'yE', 'delta', 'c', 'T', 'ddelta_drho')
JOIN_KEYS = ('K', 'Y', 'inside')


def replay_cell(r):
    task = dict((k, r[k]) for k in ('E0', 'E1', 's0', 's1', 'kind'))
    try:
        yc = [float.fromhex(v) for v in r['y_center']]
        Y = [SC.exact_box(t) for t in r['Y']]
    except (ArithmeticError, KeyError, ValueError) as ex:
        return False, (r['E0'], r['s0'], 'unreadable record: %s' % ex)
    n = cell(task, yc_fixed=yc, Y_fixed=Y)
    bad = [k for k in CELL_KEYS if n.get(k) != r.get(k)]
    return not bad and n['status'] in ('CONVEX', 'INC'), (r['E0'], r['s0'], r['status'], n['status'], bad)


def replay_join(q):
    s, E0, E1 = Fr(q['s']), Fr(q['E0']), Fr(q['E1'])
    try:
        Yj = [SC.exact_box(t) for t in q['Y']]
        yc = [float(y.mid()) for y in Yj]
        Yp, Kp, _, _, _ = SC.point_krawczyk(SC.qb(s), SC.hull(E0, E1), yc, Y_fixed=Yj)
        K = [X.outward(x) for x in Kp]
        ok = all(X.inside(K[i], q['Ya'][i]) and X.inside(K[i], q['Yb'][i]) for i in range(6))
        n = dict(K=K, Y=[X.exact(x) for x in Yp], inside=ok)
    except (ArithmeticError, KeyError, ValueError) as ex:
        return False, (q['E0'], q['s'], 'replay failed: %s' % ex)
    bad = [k for k in JOIN_KEYS if n.get(k) != q.get(k)]
    return not bad and ok, (q['E0'], q['s'], bad)


def certify(s0, s1, E0, E1, g, yc_fixed=None, Y_fixed=None):
    """schart.certify_cell_data with exact records (BAUTIN.md, Section 5)."""
    D = SC.certify_cell_data(s0, s1, E0, E1, g, yc_fixed=yc_fixed, Y_fixed=Y_fixed)
    flags = dict(convex=bool(D['Kpp'] > 0), inc=bool(D['Kp'] > 0), dec=bool(D['Kp'] < 0),
                 above=bool(D['Kb'][5] > SC.qb(K_TOP)))
    return dict(status='CERTIFIED', flags=flags,
                y_center=[v.hex() for v in D['yc']],
                Y=[X.exact(x) for x in D['Y']], K=[X.outward(x) for x in D['Kb']],
                Kp=X.outward(D['Kp']), Kpp=X.outward(D['Kpp']), KsE=X.outward(D['KsE']),
                Kp_centre=X.outward(D['Kp_c']), K_centre=[X.outward(x) for x in D['Kp_box']],
                kappa_minus_kH=X.outward(D['Kb'][5] - SC.qb(SC.KAPPA_H)),
                ys=[X.outward(x) for x in D['ys']], yE=[X.outward(x) for x in D['yE']],
                delta=X.outward(D['X']['delta']), c=X.outward(D['X']['c']), T=X.outward(D['X']['T']),
                ddelta_drho=X.outward(D['X']['ddelta_drho']),
                show=dict(Kp=SC.bounds(D['Kp']), Kpp=SC.bounds(D['Kpp']),
                          kmk=SC.bounds(D['Kb'][5] - SC.qb(SC.KAPPA_H))))


def run(cells, results, procs):
    done = {}
    if os.path.exists(results):
        for line in open(results):
            d = json.loads(line)
            done[key(d)] = d
    todo, leaves = cells, []
    while todo:
        new = [t for t in todo if key(t) not in done]
        if new:
            print('running', len(new), 'cells', flush=True)
            with Pool(procs) as pool, open(results, 'a') as f:
                for rec in pool.imap_unordered(cell, new, chunksize=1):
                    f.write(json.dumps(rec) + '\n')
                    f.flush()
                    done[key(rec)] = rec
                    print(rec['status'], rec['E0'], rec['s0'], rec['s1'], rec.get('show'), rec.get('why'),
                          rec['sec'], flush=True)
        nxt = []
        for t in todo:
            rec = done[key(t)]
            a, b = Fr(rec['s0']), Fr(rec['s1'])
            if rec['status'] == 'OPEN' and b - a > W_MIN:
                m = (a + b) / 2
                nxt += [dict(t, s0=str(a), s1=str(m)), dict(t, s0=str(m), s1=str(b))]
            else:
                leaves.append(rec)
        todo = nxt
    leaves.sort(key=lambda r: (Fr(r['E0']), Fr(r['s0'])))
    return leaves


def join(task):
    """Point Krawczyk at s = s* (thin), E_z the column; the box must lie in
    the Krawczyk boxes Y of both cells."""
    t0 = time.time()
    s, E0, E1 = Fr(task['s']), Fr(task['E0']), Fr(task['E1'])
    rec = dict(task)
    try:
        yc = SC.newton(float(s), float((E0 + E1) / 2), [float.fromhex(v) for v in task['y_guess']])
        Yp, Kp, _, _, _ = SC.point_krawczyk(SC.qb(s), SC.hull(E0, E1), yc)
        K = [X.outward(x) for x in Kp]
        ok = all(X.inside(K[i], task['Ya'][i]) and X.inside(K[i], task['Yb'][i]) for i in range(6))
        rec.update(K=K, Y=[X.exact(x) for x in Yp], inside=ok)
    except ArithmeticError as ex:
        rec.update(inside=False, why=str(ex)[:160])
    rec.pop('y_guess')
    rec['sec'] = round(time.time() - t0, 1)
    return rec


def ejoin(task):
    """Point Krawczyk at s = 0 and E_z = E* (thin), E* a common end of two
    columns; its image must lie in the first-cell boxes Y of both columns, so
    that the two columns carry the same zero at (0, E*) (BAUTIN.md, Section 6)."""
    t0 = time.time()
    E = Fr(task['E'])
    rec = dict(task)
    try:
        yc = SC.newton(0.0, float(E), [float.fromhex(v) for v in task['y_guess']])
        Yp, Kp, _, _, _ = SC.point_krawczyk(SC.qb(0), SC.hull(E, E), yc)
        K = [X.outward(x) for x in Kp]
        ok = all(X.inside(K[i], task['Ya'][i]) and X.inside(K[i], task['Yb'][i]) for i in range(6))
        rec.update(K=K, Y=[X.exact(x) for x in Yp], inside=ok)
    except ArithmeticError as ex:
        rec.update(inside=False, why=str(ex)[:160])
    rec.pop('y_guess')
    rec['sec'] = round(time.time() - t0, 1)
    return rec


def ejoin_tasks(leaves):
    first = {}
    for r in leaves:
        if Fr(r['s0']) == 0:
            first[r['E0']] = r
    out = []
    for E0, E1 in zip(E_COLS[1:-1], E_COLS[2:]):
        a = [r for r in first.values() if Fr(r['E1']) == E0]
        b = first.get(str(E0))
        assert len(a) == 1 and b is not None and b['status'] != 'OPEN' and a[0]['status'] != 'OPEN'
        out.append(dict(E=str(E0), Ya=a[0]['Y'], Yb=b['Y'], y_guess=b['y_center']))
    return out


def replay_ejoin(q):
    E = Fr(q['E'])
    try:
        Yj = [SC.exact_box(t) for t in q['Y']]
        yc = [float(y.mid()) for y in Yj]
        Yp, Kp, _, _, _ = SC.point_krawczyk(SC.qb(0), SC.hull(E, E), yc, Y_fixed=Yj)
        K = [X.outward(x) for x in Kp]
        ok = all(X.inside(K[i], q['Ya'][i]) and X.inside(K[i], q['Yb'][i]) for i in range(6))
        n = dict(K=K, Y=[X.exact(x) for x in Yp], inside=ok)
    except (ArithmeticError, KeyError, ValueError) as ex:
        return False, (q['E'], 'replay failed: %s' % ex)
    bad = [k for k in JOIN_KEYS if n.get(k) != q.get(k)]
    return not bad and ok, (q['E'], bad)


def join_tasks(leaves):
    out = []
    for a, b in zip(leaves, leaves[1:]):
        if a['E0'] != b['E0']:
            continue
        assert a['s1'] == b['s0'] and a['status'] != 'OPEN' and b['status'] != 'OPEN'
        out.append(dict(E0=a['E0'], E1=a['E1'], s=a['s1'], Ya=a['Y'], Yb=b['Y'], y_guess=a['y_center']))
    return out


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'grid'
    procs = int(os.environ.get('PROCS', '4'))
    if mode == 'grid':
        G = grid()
        print(len(G), 'cells;', sum(1 for g in G if g['kind'] == 'C'), 'CONVEX-kind')
        for E0 in E_COLS[:-1]:
            col = [g for g in G if g['E0'] == str(E0)]
            print(float(E0), len(col), sum(1 for g in col if g['kind'] == 'C'))
    elif mode == 'test':
        rec = cell(dict(E0=sys.argv[2], E1=sys.argv[3], s0=sys.argv[4], s1=sys.argv[5], kind=sys.argv[6]))
        print(json.dumps(dict((k, rec[k]) for k in rec if k in ('status', 'show', 'why', 'sec', 'flags')), indent=1))
    elif mode == 'cells':
        os.makedirs(OUT, exist_ok=True)
        leaves = run(grid(), os.path.join(OUT, 'schart_results.jsonl'), procs)
        json.dump(dict(E_cols=[str(e) for e in E_COLS], s_top=str(S_TOP), leaves=leaves),
                  open(os.path.join(OUT, 'schart_ledger.json'), 'w'))
        print('SCHART_CELLS_DONE', len(leaves), sum(1 for r in leaves if r['status'] == 'OPEN'), 'open')
    elif mode == 'replay':
        # python schart_run.py replay cells|joins [--shard k/n]: complete replay of the shard
        kind = sys.argv[2]
        k, n = (int(v) for v in sys.argv[sys.argv.index('--shard') + 1].split('/')) if '--shard' in sys.argv else (0, 1)
        if kind == 'cells':
            E = json.load(open(os.path.join(OUT, 'schart_ledger.json')))['leaves']
            fn = replay_cell
        elif kind == 'joins':
            E = [json.loads(l) for l in open(os.path.join(OUT, 'schart_joins.jsonl'))]
            fn = replay_join
        else:
            E = [json.loads(l) for l in open(os.path.join(OUT, 'schart_ejoins.jsonl'))]
            fn = replay_ejoin
        E = E[k::n]
        bad = 0
        with Pool(procs) as pool:
            for ok, info in pool.imap_unordered(fn, E, chunksize=1):
                if not ok:
                    bad += 1
                    print('REJECTED', info, flush=True)
        print(len(E), 'entries replayed in shard %d/%d;' % (k, n), bad, 'rejected')
        print('BA_REPLAY_ACCEPTED' if bad == 0 and E else 'BA_REPLAY_REJECTED', kind)
        if bad or not E:
            raise SystemExit(1)
    elif mode == 'ejoins':
        leaves = json.load(open(os.path.join(OUT, 'schart_ledger.json')))['leaves']
        T = ejoin_tasks(leaves)
        res_path = os.path.join(OUT, 'schart_ejoins.jsonl')
        with Pool(procs) as pool, open(res_path, 'w') as f:
            for rec in pool.imap(ejoin, T, chunksize=1):
                f.write(json.dumps(rec) + '\n')
                print('EJOIN', rec['E'], rec['inside'], rec['sec'], flush=True)
        R = [json.loads(l) for l in open(res_path)]
        print('SCHART_EJOINS', len(R), 'failing', sum(1 for r in R if not r['inside']))
    elif mode == 'joins':
        leaves = json.load(open(os.path.join(OUT, 'schart_ledger.json')))['leaves']
        T = join_tasks(leaves)
        res_path = os.path.join(OUT, 'schart_joins.jsonl')
        done = set()
        if os.path.exists(res_path):
            done = {(json.loads(l)['E0'], json.loads(l)['s']) for l in open(res_path)}
        T = [t for t in T if (t['E0'], t['s']) not in done]
        with Pool(procs) as pool, open(res_path, 'a') as f:
            for rec in pool.imap_unordered(join, T, chunksize=1):
                f.write(json.dumps(rec) + '\n')
                f.flush()
                print('JOIN', rec['E0'], rec['s'], rec['inside'], rec['sec'], flush=True)
        R = [json.loads(l) for l in open(res_path)]
        bad = [r for r in R if not r['inside']]
        print('SCHART_JOINS', len(R), 'failing', len(bad))
