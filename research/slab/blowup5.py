"""Exclusion near the equilibrium for every gain in S: blow-up chart with the
scale delta as a tracked state (rr4.Chart5).

The lower-ray point (1/2, p_y - s, 1 + zeta) is xi = (0, -1, c), c = zeta/s, at
delta = s.  Zone P- comparison curves (slab_cone.py) give c in [c_lo, c_up] on
each s-cell.  A periodic orbit of gain e in S through the point gives a fixed
point of the first return P of the chart: P_2 = -1 and P_3 = c.  The set
{(0, -1, cm + kappa (delta - dm) + ct) : |ct| <= hc, e in S, delta in [s1, s2]}
(a parallelogram in (c, delta)) is transported once per round; fixed points
satisfy ct = P_3 - cm - kappa (delta - dm), which thins hc.  The cell is
EXCLUDED when the enclosure of P_2 misses -1.

Usage: python blowup5.py   (cells [1e-8, 5e-5], then width 5e-5 up to 5e-3 + 1e-14)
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
from rr4 import arb, arb_mat, col
import slab_exterior as SX
import blowup_p as BP

F2a = BP.F2a


def cell(s1, s2, rounds=10, T=16.0195):
    clo, chi = BP.c_bounds(s1, s2)
    cm, hc = (clo + chi) / 2, (chi - clo) / 2
    dm, hd = (s1 + s2) / 2, (s2 - s1) / 2
    kappa = Fr(0)
    hist = []
    for k in range(rounds):
        c0 = [arb(0), arb(-1), F2a(cm).mid(), SX.EM, F2a(dm).mid()]
        M0 = arb_mat([[0, 0, 0], [0, 0, 0], [F2a(hc) + F2a(cm).rad(), 0, F2a(kappa) * F2a(hd)],
                      [0, arb(SX.G_HALF), 0], [0, 0, F2a(hd) + F2a(dm).rad()]])
        steps = 800
        while True:
            try:
                out = rr4.first_return4(rr4.Chart5(+1), c0, M0, [arb(0)] * 5, arb(T), steps, order=12)
                break
            except ArithmeticError as ex:
                if any(r in str(ex) for r in ('step too large', 'tube', 'domain', 'tangency')) and steps < 6400:
                    steps *= 2
                    continue
                return 'OPEN', dict(why=str(ex)[:40], hist=hist)
        Tn = float(out['tau'].mid())
        if abs(Tn - T) > 1e-7 and sum(1 for h in hist if 'retime' in h) < 3:
            T = Tn
            hist.append(dict(round=k, retime=Tn))
            continue
        Pc, DP = out['Pc'], out['DP']
        DM = DP * M0
        U = arb(0, 1)
        Py = Pc[1, 0] + sum((DM[1, j] * U for j in range(3)), arb(0))
        # ct-range of fixed points: P_3 - cm - kappa (delta - dm)
        ct = Pc[2, 0] - F2a(cm) + DM[2, 0] * U + DM[2, 1] * U + (DM[2, 2] - F2a(kappa) * F2a(hd)) * U
        rec = dict(round=k, c=[str(cm - hc), str(cm + hc)], kappa=str(kappa),
                   Py1=[float((Py + 1).lower()), float((Py + 1).upper())],
                   ct=[float(ct.lower()), float(ct.upper())], steps=steps)
        hist.append(rec)
        if not Py.contains(-1):
            return 'EXCLUDED', dict(hist=hist, test='Y')
        # L-test: l annihilates the strongly contracting direction of DP
        import numpy as np
        D2 = np.array([[float(DP[i, j].mid()) for j in (1, 2)] for i in (1, 2)])
        w, Vl = np.linalg.eig(D2.T)
        i = int(np.argmin(np.abs(w - 1)))
        lv = Vl[:, i].real
        lv = lv / np.max(np.abs(lv))
        la = [F2a(Fr(float(t)).limit_denominator(10**12)) for t in lv]
        G = la[0] * (Pc[1, 0] - c0[1]) + la[1] * (Pc[2, 0] - c0[2])
        for j in range(3):
            G += (la[0] * (DM[1, j] - M0[1, j]) + la[1] * (DM[2, j] - M0[2, j])) * U
        rec['G'] = [float(G.lower()), float(G.upper())]
        rec['l'] = [float(t) for t in lv]
        if not G.contains(0):
            rec['test'] = 'L'
            return 'EXCLUDED', dict(hist=hist, test='L')
        lo = max(-hc, Fr(int((ct.lower() * 10**16).floor().unique_fmpz()), 10**16))
        hi = min(hc, Fr(int((ct.upper() * 10**16).ceil().unique_fmpz()), 10**16))
        if lo > hi:
            return 'EXCLUDED', dict(hist=hist, test='thin')
        # recentre; new slope from the delta column of the current derivative
        dPz_dd = DP[2, 4].mid()
        dPz_dc = DP[2, 2].mid()
        newk = Fr(float(dPz_dd / (1 - dPz_dc))).limit_denominator(10**9)
        cm, hc = cm + (lo + hi) / 2, (hi - lo) / 2
        # changing kappa re-slants the box: keep it valid by widening hc
        hc = hc + abs(newk - kappa) * hd
        kappa = newk
    return 'OPEN', dict(why='rounds', hist=hist)


if __name__ == '__main__':
    top = Fr(5, 10**3) + Fr(1, 10**14)          # s = p_y - 7.995 <= 5e-3 + 1e-14
    knots = [Fr(1, 10**8), Fr(5, 10**5)]
    while knots[-1] < top:
        knots.append(min(knots[-1] + Fr(5, 10**5), top))
    if len(sys.argv) > 1:
        knots = [Fr(x) for x in sys.argv[1:]]
    out = []
    for a, b in zip(knots, knots[1:]):
        t0 = time.time()
        st, d = cell(a, b)
        d.update(s=[str(a), str(b)], status=st, sec=round(time.time() - t0, 1))
        out.append(d)
        print(st, float(a), float(b), d.get('why'), d['sec'], (d['hist'] or [None])[-1], flush=True)
    json.dump(out, open(os.path.join(HERE, 'blowup5_ledger.json'), 'w'), indent=1)
    print('BLOWUP5_PASS' if all(o['status'] == 'EXCLUDED' for o in out) else 'BLOWUP5_INCOMPLETE')
