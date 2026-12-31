"""Hostile controls for the replay mechanisms of the Bautin box: a replay
that accepted whatever it is given would make the complete replays of CI
vacuous.  Each control corrupts one recorded entry and runs the replay
function of CI on it; every corrupted entry must be rejected, and the
uncorrupted entry must be accepted.

  s-cell   (schart_run.replay_cell): gain enclosure narrowed; status
           relabelled; uniqueness box Y shrunk (the recorded box is reused
           by the replay, so a box that does not pass the Krawczyk test must
           fail); uncorrupted.
  s-join   (schart_run.replay_join): Krawczyk image moved.
  E-join   (schart_run.replay_ejoin): first-cell box of one column replaced
           by a box that misses the zero.
  delta    (breplay.replay, bchart): status of an EXCLUDED leaf relabelled
           OUTSIDE; uncorrupted.
  Floquet  (breplay.replay, floquet): trace enclosure of a piece raised; c-range
           of an entry widened beyond the Krawczyk image; an uncorrupted entry
           accepted.
Usage: BOX_TAG=BA python replay_hostile.py   (prints BA_REPLAY_HOSTILE_PASS)"""
import copy, json, os, sys, time
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault('BOX_TAG', 'BA')
import wconfig as C                       # noqa: E402
import schart_run as R                    # noqa: E402
import breplay as BR                      # noqa: E402


def narrow(t):
    """an outward record [lo, hi] (strings) narrowed to its lower end"""
    return [t[0], t[0]]


def main():
    out = []
    t0 = time.time()
    L = json.load(open(os.path.join(C.OUT, 'schart_ledger.json')))['leaves']
    r = next(x for x in L if x['status'] == 'CONVEX' and Fr(x['s0']) > 0)
    q = copy.deepcopy(r)
    q['K'][5] = narrow(q['K'][5])
    out.append(('s-cell, gain enclosure narrowed', R.replay_cell(q)[0], False))
    q = copy.deepcopy(r)
    q['status'] = 'INC'
    q['flags'] = dict(q['flags'], inc=True, convex=False)
    out.append(('s-cell, status relabelled INC', R.replay_cell(q)[0], False))
    q = copy.deepcopy(r)
    lo, hi = (Fr(v) for v in q['Y'][5])
    m = (lo + hi) / 2
    q['Y'][5] = [str(m - (hi - lo) / 10**6), str(m + (hi - lo) / 10**6)]
    out.append(('s-cell, uniqueness box shrunk', R.replay_cell(q)[0], False))
    out.append(('s-cell, uncorrupted', R.replay_cell(r)[0], True))
    J = [json.loads(l) for l in open(os.path.join(C.OUT, 'schart_joins.jsonl'))]
    q = copy.deepcopy(J[0])
    q['K'][5] = narrow(q['K'][5])
    out.append(('s-join, Krawczyk image narrowed', R.replay_join(q)[0], False))
    EJ = [json.loads(l) for l in open(os.path.join(C.OUT, 'schart_ejoins.jsonl'))]
    q = copy.deepcopy(EJ[0])
    lo, hi = (Fr(v) for v in q['Ya'][5])
    q['Ya'][5] = [str(hi + (hi - lo)), str(hi + 2 * (hi - lo))]
    out.append(('E-join, first-cell box of one column moved off the zero', R.replay_ejoin(q)[0], False))
    D = json.load(open(os.path.join(C.OUT, 'bchart_ledger.json')))['leaves']
    x = next(v for v in D if v['status'] == 'EXCLUDED')
    q = copy.deepcopy(x)
    q['status'] = 'OUTSIDE'
    out.append(('delta leaf, EXCLUDED relabelled OUTSIDE', BR.replay(('bchart', q))[0], False))
    out.append(('delta leaf, uncorrupted', BR.replay(('bchart', x))[0], True))
    F = json.load(open(os.path.join(C.OUT, 'floquet_b.json')))
    q = copy.deepcopy(F[0])
    u = q['pieces'][0]
    u['tr_out'] = [str(Fr(u['tr_out'][0]) + 1), str(Fr(u['tr_out'][1]) + 1)]
    out.append(('Floquet piece, trace enclosure raised', BR.replay(('floquet', q))[0], False))
    q = copy.deepcopy(F[1])
    lo, hi = (Fr(v) for v in q['c'])
    q['c'] = [str(lo), str(hi + (hi - lo))]
    out.append(('Floquet entry, c-range widened beyond the Krawczyk image', BR.replay(('floquet', q))[0], False))
    out.append(('Floquet entry, uncorrupted', BR.replay(('floquet', F[2]))[0], True))
    bad = 0
    for name, got, want in out:
        ok = got == want
        bad += not ok
        print('ok      ' if ok else 'FAILED  ', name, '| replay accepted:', got, flush=True)
    print(len(out), 'replay controls,', bad, 'failed, %.0f s' % (time.time() - t0))
    if bad:
        raise SystemExit(1)
    print('BA_REPLAY_HOSTILE_PASS')


if __name__ == '__main__':
    main()
