"""E_y-sensitivity of the fold surface at E_z = 43/100 (box EY43 =
[2/5, 23/50] x {43/100}, a sub-box of B1).

Run cells of the B1 chart ledger near the fold are recomputed over EY43 with
the c-ranges recorded in the B1 ledger (valid for every width of B1, hence
of EY43; the kappa slab and the absorbing box are those of B1 by Lemma
K-mono-W): first the CONVEX block, then every run cell whose B1 lower gain
bound lies below the current EY43 upper bound of the fold value, until none
is left.  Every other B1 certificate holds on EY43 unchanged.  The fold
value kappa_F(E_y, 43/100) is then bounded exactly as in wassemble.py, with
the EY43 records where they exist and the B1 records elsewhere:
  upper: min over run cells of the centre-gain upper bounds;
  lower: min over run cells of DEC right-end / INC left-end gain lower bounds,
         CONVEX: K_c,lo - max u1^2/(2 inf h'').
Since every bound holds for every E_y in [2/5, 23/50],
|kappa_F(E_y, 43/100) - kappa_F(E_y', 43/100)| <= upper - lower.
The Theorem S fold f (research/slab, e-coordinate at E = 43/100) must satisfy
f tanh(100/43) in [lower, upper] (consistency check between two independent
certificates).
Usage: python ey_fold.py run   (PROCS workers)   |   python ey_fold.py assemble
       python ey_fold.py verify      (complete replay of every EY43 record)"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ['BOX_TAG'] = 'EY43'
os.environ['WIDTH_BOX'] = '2/5,23/50,43/100,43/100'
sys.path.insert(0, HERE)
from fractions import Fraction as Fr
B1 = os.path.join(HERE, 'box_B1')
OUT = os.path.join(HERE, 'box_EY43')
RES = os.path.join(OUT, 'ey_fold_results.jsonl')


def b1_chart():
    return sorted(json.load(open(os.path.join(B1, 'chart_ledger.json')))['leaves'], key=lambda r: Fr(r['d0']))


def one(task):
    import wchart as WC
    rec_b1 = task
    WC.c_bounds = lambda a, b: (Fr(rec_b1['c_bounds'][0]), Fr(rec_b1['c_bounds'][1]))
    r = WC.cell(dict(d0=task['d0'], d1=task['d1']))
    r.pop('return', None)
    return r


def run():
    import wconfig as C   # noqa: F401 (installs the slab and the box)
    from multiprocessing import Pool
    os.makedirs(OUT, exist_ok=True)
    done = set()
    if os.path.exists(RES):
        done = {(json.loads(l)['d0'], json.loads(l)['d1']) for l in open(RES)}
    if not done:
        T = [r for r in b1_chart() if r['status'] == 'CONVEX']
    else:
        lo, hi, lows = bounds()
        T = [r for r, l in lows if l < hi and (r['d0'], r['d1']) not in done]
    print('recomputing', len(T), 'cells over EY43', flush=True)
    with Pool(int(os.environ.get('PROCS', '3'))) as pool, open(RES, 'a') as f:
        for r in pool.imap_unordered(one, T):
            f.write(json.dumps(r) + '\n')
            f.flush()
            print(r['status'], r['d0'], r['d1'], r.get('h1_cell_bounds'), r.get('sec'), flush=True)


def bounds(used=None):
    """(lower, upper, [(B1 record, lower bound of h on the cell)]) for EY43."""
    import wassemble as A
    zs = b1_chart()
    ey = {}
    if os.path.exists(RES):
        ey = {(json.loads(l)['d0'], json.loads(l)['d1']): json.loads(l) for l in open(RES)}
    run_ = [i for i, r in enumerate(zs) if i == 0 or (r['status'] in ('DEC', 'CONVEX', 'INC')
                                                      and A.meets_slab(A.chart_slope(r)[2]))]
    assert run_ == list(range(len(run_)))
    lows, ups, per = [], [], []
    for i in run_:
        r = zs[i]
        if (r['d0'], r['d1']) in ey:
            r = ey[(r['d0'], r['d1'])]
            assert r['box'] == 'EY43' and r['status'] in ('DEC', 'CONVEX', 'INC'), r['status']
            if used is not None:
                used[r['d0']] = r['status']
        if i == 0:
            lows.append(A.ball(r['K'][2])[0])
            per.append((zs[i], lows[-1]))
            continue
        klo, khi = A.ball(r['K_centre'][2])
        ups.append(khi)
        slo, shi, G, le, re_, h2lo, h2hi = A.chart_slope(r)
        lab = r['status']
        if lab == 'DEC':
            assert shi < 0
            lows.append(max(G[0], re_[0]))
        elif lab == 'INC':
            assert slo > 0
            lows.append(max(G[0], le[0]))
        else:
            assert h2lo > 0
            a1, b1 = A.ball(r['u1_centre'][2])
            lows.append(max(G[0], klo - max(a1 * a1, b1 * b1) / (2 * h2lo)))
        per.append((zs[i], lows[-1]))
    return min(lows), min(ups), per


def assemble():
    from flint import arb
    used = {}
    lo, hi, per = bounds(used)
    left = [r['d0'] for r, l in per if l < hi and r['d0'] not in used]
    assert not left, ('cells still binding with B1 records', left)
    # Theorem S fold (research/slab/SLAB.md: f = 5.29242459657590115 +- 1e-17 suffices here)
    t0 = (arb(100) / arb(43)).tanh()
    f = arb('5.29242459657590115') + arb(0, 1e-17)
    kf = f * t0
    qlo = arb(lo.numerator) / arb(lo.denominator)
    qhi = arb(hi.numerator) / arb(hi.denominator)
    consistent = bool(kf.lower() >= qlo.upper() and kf.upper() <= qhi.lower())
    out = dict(box='EY43: E_y in [2/5, 23/50], E_z = 43/100', recomputed_cell_labels=used,
               kappa_F=[str(lo), str(hi)], kappa_F_float=[float(lo), float(hi)],
               oscillation_in_Ey_upper=float(hi - lo),
               theorem_S_fold_times_t0=kf.str(25, radius=True, more=True), consistent_with_theorem_S=consistent)
    json.dump(out, open(os.path.join(OUT, 'ey_fold.json'), 'w'), indent=1)
    print(json.dumps(out, indent=1))
    assert lo < hi and consistent
    print('W_EY_FOLD_PASS')


def verify():
    """Recompute every EY43 record and compare the certified fields."""
    import wconfig as C   # noqa: F401
    from multiprocessing import Pool
    from verify_w import CHART_KEYS
    recs = [json.loads(l) for l in open(RES)]
    b1 = {(r['d0'], r['d1']): r for r in b1_chart()}
    with Pool(int(os.environ.get('PROCS', '4'))) as pool:
        new = pool.map(one, [b1[(r['d0'], r['d1'])] for r in recs], chunksize=1)
    bad = [(r['d0'], [k for k in CHART_KEYS if n.get(k) != r.get(k)]) for r, n in zip(recs, new)
           if any(n.get(k) != r.get(k) for k in CHART_KEYS)]
    print(len(recs), 'EY43 records replayed; mismatches', bad)
    assert not bad
    print('W_EY_REPLAY_ACCEPTED')


if __name__ == '__main__':
    {'run': run, 'assemble': assemble, 'verify': verify}[sys.argv[1]]()
