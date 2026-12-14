"""Comparison curves outside the attracting cycle (zone A-: y < y_a).

Same lemma and piece test as cone.py (run_piece is reused unchanged); only the
slope model (trace_outer.py) and the zone extent differ.  The lemma does not
assume that A meets this part of the ray: it bounds any attractor point there."""
import json, os, sys, time
from fractions import Fraction as Fr
import numpy as np
from multiprocessing import Pool
import cone
from cone import run_piece, PIECE, CYCLES

MODEL = json.load(open(os.path.join(os.path.dirname(__file__) or '.', 'trace_model_outer.json')))
EPS = {'upper': Fr(6, 1000), 'lower': Fr(3, 1000)}
T_OUT = Fr(7, 100)         # zone extent: y in [y_a - T_OUT, y_a]
# backward orbits of outer curves approach x = 0 near tau = 3.0-3.3, where the
# competitive sign structure ends; this zone uses tau* = 2.56 (128 steps, h = 1/50)
cone.TAU_STEPS, cone.TAU_END = 128, Fr(64, 25)


def slope_model(y):
    return float(np.polyval(MODEL['slope'], y - MODEL['center']))


def plan(tmax=T_OUT, eps=EPS):
    ref, sgn = 'attracting', -1
    yr = Fr(CYCLES[ref]['y'])
    n = int(-(-tmax // PIECE))
    out = []
    for bound in ('upper', 'lower'):
        zeta = Fr(0)
        for j in range(n):
            s0, s1 = j * PIECE, (j + 1) * PIECE
            ym = float(yr + sgn * (s0 + s1) / 2)
            k = Fr(int(round(slope_model(ym) * 10**12)), 10**12)
            m = k + eps[bound] if (bound == 'upper') == (sgn > 0) else k - eps[bound]
            out.append(dict(zone='A-', ref=ref, sgn=sgn, bound=bound, j=j, s0=str(s0), s1=str(s1),
                            m=str(m), zeta0=str(zeta)))
            zeta += sgn * m * PIECE
    return out


if __name__ == '__main__':
    outf = 'cone_outer_results.jsonl'
    if sys.argv[1:] and sys.argv[1] == 'probe':
        P = plan()
        for j in [int(t) for t in sys.argv[2:]]:
            for b in (0, len(P) // 2):
                r = run_piece(P[b + j])
                print(r['bound'], j, float(Fr(r['s0'])), r['status'], r['sign_step'], r['seconds'], flush=True)
        sys.exit()
    done = set()
    if os.path.exists(outf):
        for line in open(outf):
            d = json.loads(line)
            done.add((d['bound'], d['j']))
    todo = [p for p in plan() if (p['bound'], p['j']) not in done]
    print('pieces to run', len(todo), flush=True)
    procs = int(os.environ.get('PROCS', '4'))
    with Pool(procs) as pool, open(outf, 'a') as f:
        for rec in pool.imap_unordered(run_piece, todo, chunksize=4):
            f.write(json.dumps(rec) + '\n')
            f.flush()
            if rec['status'] != 'PASS':
                print('NOT PASS', rec['bound'], rec['j'], rec['status'], flush=True)
    print('done')
