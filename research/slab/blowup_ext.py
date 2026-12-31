"""Blow-up exclusion on the outer part of the near-equilibrium ray,
5e-3 + 1e-14 <= s <= 155/10^4 + 1e-14 (s = p_y - y), for every gain in S.

Same cell procedure as blowup5.py (scale tracked as a state, Y- and L-tests).
Beyond the cone coverage (s > 447/50000) the range of c = (z - 1)/s is taken
from the order fences of Lemma F: attractor points on R with
y in [8 - s2, 8 + 1e-14 - s1] have z in the fence band [zl, zh]
(slab_cells.band), so c lies in [(zl - 1)/s2, (zh - 1)/s1].

Usage: PROCS=4 python blowup_ext.py   -> blowup_ext_ledger.json
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import fpenv
fpenv.ensure()
import json, os, sys, time
from fractions import Fraction as Fr
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import blowup5 as B5
import blowup_p as BP
import slab_cells as SC

LO = Fr(5, 10**3) + Fr(1, 10**14)
TOP = Fr(155, 10**4) + Fr(1, 10**14)        # s = p_y - 7.9845 <= 0.0155 + 1e-14
_cone = BP.c_bounds


def fence_c(s1, s2):
    y0, y1 = Fr(8) - s2, Fr(8) + Fr(1, 10**14) - s1
    b, why = SC.band(y0, y1, SC.PAD_MIN)
    if b is None:
        raise ArithmeticError('fence band ' + why)
    zl, zh = b[0], b[1]
    return (zl - 1) / s2, (zh - 1) / s1


def c_bounds(s1, s2):
    return _cone(s1, s2) if s2 <= BP.CONE_TOP else fence_c(s1, s2)


BP.c_bounds = c_bounds


def knots():
    k = [LO]
    while k[-1] < TOP:
        k.append(min(Fr(int((k[-1] + Fr(5, 10**5)) * 10**5), 10**5), TOP))
    return k


def one(ab):
    a, b = Fr(ab[0]), Fr(ab[1])
    t0 = time.time()
    try:
        st, d = B5.cell(a, b)
    except ArithmeticError as ex:
        st, d = 'OPEN', dict(why=str(ex)[:40], hist=[])
    d.update(s=[str(a), str(b)], status=st, sec=round(time.time() - t0, 1),
             cbounds='cone' if b <= BP.CONE_TOP else 'fences')
    return d


if __name__ == '__main__':
    k = knots()
    tasks = [(str(a), str(b)) for a, b in zip(k, k[1:])]
    with Pool(int(os.environ.get('PROCS', '4'))) as pool:
        out = []
        for d in pool.imap(one, tasks):
            out.append(d)
            print(d['status'], d['s'], d.get('test'), d.get('why'), d['sec'], flush=True)
    json.dump(out, open(os.path.join(HERE, 'blowup_ext_ledger.json'), 'w'), indent=1)
    print('BLOWUP_EXT_PASS' if all(o['status'] == 'EXCLUDED' for o in out) else 'BLOWUP_EXT_INCOMPLETE')
