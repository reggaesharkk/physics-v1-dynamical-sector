"""Trace and determinant of the return derivative on every UNIQUE delta-chart
leaf of the Bautin box below DELTA_LINK (BAUTIN.md, Section 8), computed in the
blow-up chart q = p + delta*xi of the delta-chart.

For a UNIQUE leaf [d0, d1] with exact Krawczyk image K_out, every periodic
orbit with gain kappa in the slab that crosses the lower ray at
(1/2, p_y - delta, 1 + delta c), delta in [d0, d1], has c in K_out[0]; in the
chart its crossing is xi = (0, -1, c).  For fixed (kappa, delta, E) with
delta > 0 the first return of the blown-up flow to {xi_1 = 0} is conjugate to
the physical first return to {x = 1/2} by xi -> p + delta xi, so the section
block DP[1:3, 1:3] of rr4.first_return4 at the fixed point has the trace and
the determinant of the transverse monodromy of the orbit.  rr4 encloses that
block over the whole starting set
    {(0, -1, c) : c in K_out[0]} x slab x [a, b] x N
(E_y as the ball of the chart, as in the delta-chart): rr4.Chart5 with delta
a constant state for a > 0, rr4.Chart4 with the delta ball [0, b] for the
piece at a = 0 (there the orbits with delta > 0 are covered; delta = 0 is the
equilibrium).  The leaf is cut into n = 1, 2, 4, ..., 64 equal delta-pieces
until every piece gives tr > 0 and det < 1; the record lists the pieces, with
the exact outward rational ends of the trace and determinant enclosures
(Arb prints a ball as [+/- R] whenever no midpoint digit is certain, also
when the ball excludes 0, so the printed balls are kept only as a display).

The routine of ../widths/wfloquet.py on the physical box of the leaf, used
first, fails on every leaf with delta < 0.0103, where the physical box is not
small compared with its distance from p (FAILED.md B22).

Usage: BOX_TAG=BA PROCS=4 python bfloquet.py   -> box_BA/floquet_b.json
       BOX_TAG=BA python bfloquet.py test i ...  (leaves i of the UNIQUE run)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wconfig as C                       # noqa: E402
import json, time                         # noqa: E402
from fractions import Fraction as Fr      # noqa: E402
from multiprocessing import Pool          # noqa: E402
import rr4                                # noqa: E402  (research/widths, unchanged)
import bexact as X                        # noqa: E402
from flint import arb, arb_mat            # noqa: E402
from wchart import F2a, EZC, EZR, ZERO    # noqa: E402  (research/widths, unchanged)

SX = C.SX
SPLITS = (1, 2, 4, 8, 16, 32, 64)
STEPS0, STEPS_MAX, ORDER = 800, 6400, 12


def return_time(r):
    """Return-time guess of a leaf: midpoint of the Krawczyk T-enclosure."""
    lo, hi = (Fr(v) for v in r['K_out'][1])
    return '%.6f' % float((lo + hi) / 2)


def piece(a, b, clo, chi, T):
    """Section block of the first-return derivative over
    {(0, -1, c) : c in [clo, chi]} x slab x [a, b] x N.
    Returns (tr, det, steps) or (None, reason, steps)."""
    cm, hc = (clo + chi) / 2, (chi - clo) / 2
    if a == 0:
        ch = rr4.Chart4(+1, F2a(a).union(F2a(b)))
        c0 = [ZERO, arb(-1), F2a(cm).mid(), SX.EM, EZC]
        M0 = arb_mat([[0, 0, 0], [0, 0, 0], [F2a(hc) + F2a(cm).rad(), 0, 0], [0, arb(SX.G_HALF), 0],
                      [0, 0, EZR]])
    else:
        ch = rr4.Chart5(+1)
        dm, hd = (a + b) / 2, (b - a) / 2
        c0 = [ZERO, arb(-1), F2a(cm).mid(), SX.EM, F2a(dm).mid(), EZC]
        M0 = arb_mat([[0, 0, 0, 0], [0, 0, 0, 0], [F2a(hc) + F2a(cm).rad(), 0, 0, 0],
                      [0, arb(SX.G_HALF), 0, 0], [0, 0, F2a(hd) + F2a(dm).rad(), 0], [0, 0, 0, EZR]])
    steps = STEPS0
    while True:
        try:
            out = rr4.first_return4(ch, c0, M0, [ZERO] * len(c0), arb(T), steps, order=ORDER)
            break
        except ArithmeticError as ex:
            if any(t in str(ex) for t in ('step too large', 'tube', 'domain', 'tangency')) and steps < STEPS_MAX:
                steps *= 2
                continue
            return None, str(ex)[:60], steps
    D = out['DP']
    return D[1, 1] + D[2, 2], D[1, 1] * D[2, 2] - D[1, 2] * D[2, 1], steps


def piece_record(a, b, clo, chi, T):
    tr, det, steps = piece(a, b, clo, chi, T)
    if tr is None:
        return dict(a=str(a), b=str(b), ok=False, why=det, steps=steps)
    t, d = X.outward(tr), X.outward(det)
    return dict(a=str(a), b=str(b), steps=steps, ok=bool(tr > 0 and det < 1 and Fr(t[0]) > 0 and Fr(d[1]) < 1),
                tr_out=t, det_out=d, tr_lower='%.10f' % float(Fr(t[0])), det_upper='%.10f' % float(Fr(d[1])))


def one(r):
    """The certificate of a UNIQUE leaf: the first n of SPLITS for which every
    one of the n equal delta-pieces certifies."""
    t0 = time.time()
    d0, d1 = Fr(r['d0']), Fr(r['d1'])
    clo, chi = (Fr(v) for v in r['K_out'][0])
    T = return_time(r)
    base = dict(d0=r['d0'], d1=r['d1'], c=list(r['K_out'][0]), T=T)
    last = None
    for n in SPLITS:
        P = []
        for i in range(n):
            q = piece_record(d0 + (d1 - d0) * i / n, d0 + (d1 - d0) * (i + 1) / n, clo, chi, T)
            if not q['ok']:
                last = q
                break
            P.append(q)
        else:
            return dict(base, ok=True, n=n, tr_lo=str(min(Fr(q['tr_out'][0]) for q in P)),
                        det_hi=str(max(Fr(q['det_out'][1]) for q in P)), pieces=P,
                        sec=round(time.time() - t0, 1))
    return dict(base, ok=False, n=None, failed_piece=last, sec=round(time.time() - t0, 1))


def replay_one(q):
    """Recompute every recorded piece of an entry (not the search over n)."""
    clo, chi = (Fr(v) for v in q['c'])
    return [piece_record(Fr(u['a']), Fr(u['b']), clo, chi, q['T']) for u in q['pieces']]


def tasks():
    L = json.load(open(os.path.join(C.OUT, 'bchart_ledger.json')))['leaves']
    L.sort(key=lambda r: Fr(r['d0']))
    return [r for r in L if r['status'] == 'UNIQUE']


if __name__ == '__main__':
    G = tasks()
    if len(sys.argv) > 1 and sys.argv[1] == 'test':
        for i in map(int, sys.argv[2:]):
            q = one(G[i])
            print(i, q['d0'], q['d1'], q['ok'], q.get('n'), q['pieces'][0]['tr_lower'] if q['ok'] else q.get('failed_piece'),
                  q['pieces'][0]['det_upper'] if q['ok'] else '', q['sec'], flush=True)
        raise SystemExit(0)
    with Pool(int(os.environ.get('PROCS', '4'))) as pool:
        out = []
        for q in pool.imap(one, G, chunksize=1):
            print(q['d0'], q['d1'], q['ok'], q.get('n'), float(Fr(q['tr_lo'])) if q['ok'] else q.get('failed_piece'),
                  float(Fr(q['det_hi'])) if q['ok'] else '', q['sec'], flush=True)
            out.append(q)
    out.sort(key=lambda q: Fr(q['d0']))
    json.dump([{k: v for k, v in q.items() if k != 'sec'} for q in out],
              open(os.path.join(C.OUT, 'floquet_b.json'), 'w'), indent=0)
    bad = [q for q in out if not q['ok']]
    print(len(out), 'cells; failing', len(bad), '; pieces', sum(len(q.get('pieces', [])) for q in out))
    if out and len(bad) < len(out):
        print('tr min', min(float(Fr(q['tr_lo'])) for q in out if q['ok']),
              'det max', max(float(Fr(q['det_hi'])) for q in out if q['ok']))
    print('BA_FLOQUET_PASS' if not bad else 'BA_FLOQUET_FAIL')
    if bad:
        raise SystemExit(1)
