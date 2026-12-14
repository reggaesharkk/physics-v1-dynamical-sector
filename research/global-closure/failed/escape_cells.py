"""FAILED APPROACH (kept for the record; see EXTERIOR.md section 3).

Backward-escape exclusion of attractor points on the plane x = 1/2.
Cells straddling the escape ridge z = z_s(y) cannot be certified: their
backward images stretch across two exit faces of K'.  Run from the parent
directory (it imports rigorous_return, references and kbox).


Lemma E.  Let K be a closed set containing the global attractor A and C a set of
initial points.  If for some tau >= 0 the backward solutions from C exist on
[0, tau] and Phi_{-tau}(C) is disjoint from K, then C does not meet A.
Proof: A is invariant, so q in A implies Phi_{-tau}(q) in A, a subset of K.

K is the box of Lemma K' (kbox.py, EXTERIOR.md section 1):
    m <= z <= M,  u(m) <= x <= u(M),  v(u(m)) <= y <= v(u(M)),
with m = 1/(1 + e/(2E)), M = 1 + 5e, u(s) = s/(1+s) and v(x) the root of
x(10 - y) = tanh(y/E).  All bounds below are outward-rounded enclosures.

Cells are rational rectangles {1/2} x [y0,y1] x [z0,z1]; each is transported
by the validated Taylor/QR-Lohner integrator of rigorous_return.py in reversed
time until its enclosure lies strictly outside K in one coordinate.
"""
import json, os, sys, time
from fractions import Fraction as Fr
from rigorous_return import *
from references import GAIN


def F2a(q):
    return arb(q.numerator) / arb(q.denominator)


EG = arb(GAIN)


from kbox import KBOX
KA = {k: F2a(v) for k, v in KBOX.items()}


def outside(X):
    """True if the physical enclosure X is certainly disjoint from K (Lemma K')."""
    x, y, z = X
    return (x < KA['xl'] or x > KA['xu'] or y < KA['yl'] or y > KA['yu']
            or z < KA['zl'] or z > KA['zu'])


def test_cell(cell, tau_max=Fr(6), h0=Fr(1, 50), order=16, wmax=4.0):
    """cell = (y0, y1, z0, z1) rationals.  Returns a record."""
    y0, y1, z0, z1 = cell
    t0 = time.time()
    ym, hy = (y0 + y1) / 2, (y1 - y0) / 2
    zm, hz = (z0 + z1) / 2, (z1 - z0) / 2
    cy = F2a(ym) - PY
    cz = F2a(zm) - 1
    c0 = [arb(0), cy.mid(), cz.mid()]
    r0 = [arb(0), arb(0, cy.rad()), arb(0, cz.rad())]
    M0 = arb_mat([[0, 0], [F2a(hy), 0], [0, F2a(hz)]])
    ch = BackChart(GAIN)
    rec = dict(cell=[str(c) for c in cell])
    X0 = (HALF, F2a(ym) + F2a(hy) * arb(0, 1), F2a(zm) + F2a(hz) * arb(0, 1))
    if outside(X0):
        rec.update(status='EXCLUDED', tau='0', h=None, seconds=round(time.time() - t0, 3))
        return rec
    h = h0
    while h >= Fr(1, 1600):
        state = {}

        def mon(k, V, X):
            P = ch.physical(entries(X))
            if outside(P):
                state['k'] = k
                return True
            if max(abs(v).upper() for v in entries(X)) > 1e3 or \
               max(v.rad() for v in entries(X)) > wmax:
                state['wrap'] = k
                return True
            return False
        steps = int(tau_max / h)
        try:
            Flow(ch, order).run(c0, M0, r0, F2a(h * steps), steps, monitor=mon, sections=False, domain=False)
        except ArithmeticError as ex:
            msg = str(ex)
            if 'step too large' in msg or 'tube' in msg:
                h /= 2
                continue
            rec.update(status='FAIL:' + msg[:40])
            break
        if 'k' in state:
            # monitor sees the enclosure at the start of step k, i.e. time k*h
            rec.update(status='EXCLUDED', tau=str(state['k'] * h), h=str(h))
        elif 'wrap' in state:
            rec.update(status='WRAP', tau=str(state['wrap'] * h), h=str(h))
        else:
            rec.update(status='NOESCAPE', h=str(h))
        break
    else:
        rec.update(status='FAIL:h')
    rec['seconds'] = round(time.time() - t0, 3)
    return rec


if __name__ == '__main__':
    for c in [(Fr(7), Fr(29, 4), Fr(1), Fr(5, 4)), (Fr(7), Fr(71, 10), Fr(13, 10), Fr(14, 10)),
              (Fr(3), Fr(4), Fr(2), Fr(3)), (Fr(2), Fr(3), Fr(10), Fr(20)), (Fr(78, 10), Fr(79, 10), Fr(1), Fr(11, 10))]:
        print(test_cell(c), flush=True)
