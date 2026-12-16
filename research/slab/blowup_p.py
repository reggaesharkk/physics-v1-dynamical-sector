"""Exclusion near the equilibrium for every gain in S, in the blow-up chart.

In the chart q = p + delta*xi the lower-ray point (1/2, p_y - s, 1 + zeta) is
xi = (0, -1, zeta/s) with delta = s.  By the zone P- comparison curves
(slab_cone.py), attractor points satisfy zeta/s in [c_lo, c_up] (computed on each
s-interval).  A periodic orbit of gain e in S through such a point gives a fixed
point of the first return P^delta_e of the chart, with xi_2 = -1 exactly.  For a
cell delta in [s1, s2] (a ball, allowed to contain 0) we enclose P^delta over
{(0, -1, c) : c in C} x S with rr4 and require: the xi_2-component of the image
misses -1 (test Y), after thinning C by the xi_3-component of the image.

Usage: python blowup_p.py
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import fpenv
fpenv.ensure()
import json, os, sys, time
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rr4
from rr4 import arb, arb_mat
import slab_exterior as SX
import slab_pcells as PC

F2a = lambda q: arb(q.numerator) / arb(q.denominator)


CONE_TOP = Fr(447, 50000)          # zone P- comparison pieces cover 0 <= s <= 447/50000


def c_bounds(s1, s2):
    """zeta/s over s in [s1, s2] (s1 may be 0: the first piece is linear)."""
    if s2 > CONE_TOP:
        raise ArithmeticError('s beyond the cone coverage')
    pts = [s for s in [s1, s2] + [j * PC.PIECE for j in range(int(s1 // PC.PIECE) + 1, int(s2 // PC.PIECE) + 1)] if s > 0]
    if s1 == 0:
        pts.append(PC.PIECE / 2)
    # each zeta is linear on pieces, so zeta/s is monotone on each piece: endpoints suffice
    lo = min(PC.zeta('lower', s) / s for s in pts)
    hi = max(PC.zeta('upper', s) / s for s in pts)
    return lo, hi


def cell(s1, s2, rounds=8, T=16.03):
    delta = F2a(s1).union(F2a(s2))
    clo, chi = c_bounds(s1, s2)
    hist = []
    for k in range(rounds):
        cm, hc = (clo + chi) / 2, (chi - clo) / 2
        c0 = [arb(0), arb(-1), F2a(cm).mid(), SX.EM]
        M0 = arb_mat([[0, 0], [0, 0], [F2a(hc) + F2a(cm).rad(), 0], [0, arb(SX.G_HALF)]])
        steps = 400
        while True:
            try:
                out = rr4.first_return4(rr4.Chart4(+1, delta), c0, M0, [arb(0)] * 4, arb(T), steps, order=12)
                break
            except ArithmeticError as ex:
                if any(r in str(ex) for r in ('step too large', 'tube', 'domain', 'tangency')) and steps < 3200:
                    steps *= 2
                    continue
                return 'OPEN', dict(why=str(ex)[:40], hist=hist)
        Py, Pz = out['img'][1, 0], out['img'][2, 0]
        rec = dict(c=[str(clo), str(chi)], Py1=[float((Py + 1).lower()), float((Py + 1).upper())],
                   Pz=[float(Pz.lower()), float(Pz.upper())], steps=steps)
        hist.append(rec)
        if not Py.contains(-1):
            return 'EXCLUDED', dict(hist=hist, test='Y')
        nlo = max(clo, Fr(int((Pz.lower() * 10**15).floor().unique_fmpz()), 10**15))
        nhi = min(chi, Fr(int((Pz.upper() * 10**15).ceil().unique_fmpz()), 10**15))
        if nlo > nhi:
            return 'EXCLUDED', dict(hist=hist, test='thin')
        if (nhi - nlo) > Fr(9, 10) * (chi - clo):
            return 'OPEN', dict(why='no thinning', hist=hist)
        clo, chi = nlo, nhi
    return 'OPEN', dict(why='rounds', hist=hist)


if __name__ == '__main__':
    knots = [Fr(0)] + [Fr(x) for x in sys.argv[1:]] if len(sys.argv) > 1 else [Fr(0), Fr(3, 10**5), Fr(1, 10**3), Fr(5, 10**3) + Fr(1, 10**14)]
    out = []
    for a, b in zip(knots, knots[1:]):
        t0 = time.time()
        st, d = cell(a, b)
        d.update(s=[str(a), str(b)], status=st, sec=round(time.time() - t0, 1))
        out.append(d)
        print(st, float(a), float(b), d.get('why'), d['sec'], (d['hist'] or [None])[-1], flush=True)
    json.dump(out, open(os.path.join(HERE, 'blowup_p_ledger.json'), 'w'), indent=1)
    print('BLOWUP_PASS' if all(o['status'] == 'EXCLUDED' for o in out) else 'BLOWUP_INCOMPLETE')
