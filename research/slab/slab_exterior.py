"""Exterior exclusion uniformly over the gain slab S = [E_MINUS, E_PLUS].

Reruns the Stage II strip procedure (global-closure/exterior.py) with the gain
replaced by the ball enclosing S, so that every validated flow, fence and
ribbon test is a statement for all e in S simultaneously.  The attractor box
K' remains valid for every e in (0, E_PLUS] by gain monotonicity (SLAB.md,
Lemma K'-mono).  Floating-point guides still use the single gain E_PLUS and
carry no proof weight.

Usage: PROCS=4 python slab_exterior.py [y_top]
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import fpenv
fpenv.ensure()
import json, os, sys
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'global-closure'))
import exterior as X
from flint import arb

E_MINUS = Fr(52924245, 10**7)
E_PLUS = Fr(5292434, 10**6)
lo = arb(E_MINUS.numerator) / E_MINUS.denominator
hi = arb(E_PLUS.numerator) / E_PLUS.denominator
S = lo.union(hi)
assert S.lower() <= lo.lower() and S.upper() >= hi.upper()
X.GAIN = S
import rr4
from flint import arb_mat
EM = (lo + hi) / 2
EM = EM.mid()
G_HALF = max(abs(S.upper() - EM).upper(), abs(EM - S.lower()).upper())


def ribbon_box(y0, y1, zl, zh):
    """X.ribbon_box with the gain adjoined as a fourth state (rr4)."""
    F2a, PY = X.F2a, X.PY
    ym, zm = (y0 + y1) / 2, (zl + zh) / 2
    hy, hz = (y1 - y0) / 2, (zh - zl) / 2
    T, Pf, D = X.ret_float(float(ym), float(zm))
    cy, cz = F2a(ym) - PY, F2a(zm) - 1
    c0 = [arb(0), cy.mid(), cz.mid(), EM]
    r0 = [arb(0), arb(0, cy.rad()), arb(0, cz.rad()), arb(0)]
    M0 = arb_mat([[0, 0, 0], [F2a(hy), 0, 0], [0, F2a(hz), 0], [0, 0, arb(G_HALF)]])
    steps = max(320, int(T * 4 * (float(zh) + 1)) + 1)
    while True:
        try:
            out = rr4.first_return4(rr4.Chart4(+1), c0, M0, r0, arb(T), steps, order=X.ORDER)
            break
        except ArithmeticError as ex:
            retry = ('step too large', 'tube', 'domain', 'tangency')
            if any(r in str(ex) for r in retry) and steps < 3000:
                steps *= 2
                continue
            return dict(ok=False, why=str(ex)[:50], T=T)
    img = out['img']
    Py = img[1, 0] + PY
    rec = dict(T=T, steps=steps, Py=[float(Py.lower()), float(Py.upper())])
    if Py < F2a(y0) or Py > F2a(y1):
        rec.update(ok=True, test='C0')
        return rec
    l = X.lrow(D)
    la = [F2a(l[0]), F2a(l[1])]
    DP, Pc = out['DP'], out['Pc']
    DM, Dr = DP * M0, DP * rr4.col(r0)
    U = arb(0, 1)
    G = la[0] * (Pc[1, 0] - c0[1]) + la[1] * (Pc[2, 0] - c0[2])
    for j in range(3):
        G += (la[0] * (DM[1, j] - M0[1, j]) + la[1] * (DM[2, j] - M0[2, j])) * U
    G += la[0] * (Dr[1, 0] - r0[1]) + la[1] * (Dr[2, 0] - r0[2])
    rec.update(l=[str(t) for t in l], G=[float(G.lower()), float(G.upper())])
    rec.update(ok=not G.contains(0), test='L')
    return rec


X.ribbon_box = ribbon_box

Y_TOP = X.Y_B


def initial_strips():
    knots = [X.Y_L, Fr(7, 2), Fr(6), Fr(7), Fr(15, 2), Fr(78, 10), Fr(786, 100), Y_TOP]
    widths = [Fr(1, 20), Fr(1, 20), Fr(1, 40), Fr(1, 80), Fr(1, 200), Fr(1, 800), Fr(1, 4000)]
    out = []
    for a, b, w in zip(knots, knots[1:], widths):
        if b <= a:
            continue
        n = int(-(-(b - a) // w))
        for i in range(n):
            out.append(dict(y0=str(a + (b - a) * i / n), y1=str(a + (b - a) * (i + 1) / n)))
    return out


X.initial_strips = initial_strips

if __name__ == '__main__':
    if len(sys.argv) > 1:
        Y_TOP = Fr(sys.argv[1])
    res = os.path.join(HERE, 'exterior_slab_results.jsonl')
    leaves = X.run(results=res, procs=int(os.environ.get('PROCS', '4')), min_w=Fr(1, 10**6))
    bad = [r for r in leaves if r['status'] != 'EXCLUDED']
    json.dump(dict(gain=[str(E_MINUS), str(E_PLUS)], Y_L=str(X.Y_L), Y_TOP=str(Y_TOP),
                   leaves=leaves), open(os.path.join(HERE, 'exterior_slab_ledger.json'), 'w'))
    print('leaves', len(leaves), 'open', len(bad))
    for r in bad[:20]:
        print('OPEN', r['y0'], r['y1'], r.get('why'))
    print('SLAB_EXTERIOR_PASS' if not bad else 'SLAB_EXTERIOR_INCOMPLETE')
