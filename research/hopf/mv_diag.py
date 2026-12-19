"""Diagnostic for FAILED.md F8 (no proof weight is claimed from its output).

1. Reduced displacement g~ = (P_y - y) - a (P_z - z) on physical boxes
   [y0, y0 + 1.25e-4] x [fence z-band] x S2 with the validated rr4 box return:
   centre value and mean-value remainder (Arb balls).
2. Floating-point central differences of the return derivative at a nearby
   point, to compare the true variation of DP with the width of its box enclosure.
Usage: python mv_diag.py > logs/f8_reduced.log
"""
import sys, time
import cells_s2  # noqa: F401  (installs the S2 configuration)
import s2config as C
import slab_cells as SC
from fractions import Fraction as Fr
from flint import arb

print('1. reduced displacement on physical boxes (validated enclosures)')
for y0 in ('7.9555', '7.9600', '7.9654', '7.9700'):
    t0 = time.time()
    y0 = Fr(y0)
    y1 = y0 + Fr(125, 10**6)
    b, why = SC.band(y0, y1, max(SC.PAD_MIN, min(2e-3, float(y1 - y0) / 8)))
    zl, zh = b[0], b[1]
    out = SC.section(y0, y1, zl, zh, C.B, C.E_TOP)
    DP, Pc, c0, M0 = out['DP'], out['Pc'], out['c0'], out['M0']
    a = (DP[1, 2] / (DP[2, 2] - 1)).mid()
    gc = (Pc[1, 0] - c0[1]) - a * (Pc[2, 0] - c0[2])
    gy = (DP[1, 1] - 1) - a * DP[2, 1]
    gz = DP[1, 2] - a * (DP[2, 2] - 1)
    ge = DP[1, 3] - a * DP[2, 3]
    rem = gy * arb(0, 1) * M0[1, 0] + gz * arb(0, 1) * M0[2, 1] + ge * arb(0, 1) * M0[3, 2]
    print('y0 %.4f  z-band %.3e  DP radii yy %.3e yz %.3e ye %.3e  g~(c) %s  remainder %s  (%.1f s)' % (
        float(y0), float(zh - zl), float(DP[1, 1].rad()), float(DP[1, 2].rad()), float(DP[1, 3].rad()),
        gc.str(4, radius=True), rem.str(3, radius=True), time.time() - t0), flush=True)

print('2. floating-point return derivative and its variation (central differences)')
import numpy as np
from scipy.integrate import solve_ivp
E = 0.43


def f(t, X, e):
    x, y, z = X
    H = (x * (10 - y) - np.tanh(y / E)) / 2
    return [z * (1 - x) - x, H, e * np.tanh(z / E) * H + 1 - z]


def P(y, z, e):
    ev = lambda t, X, e: X[0] - 0.5
    ev.direction = 1
    s = solve_ivp(f, (0, 60), [0.5, y, z], args=(e,), method='DOP853', rtol=1e-13, atol=1e-15, events=ev)
    k = [i for i, t in enumerate(s.t_events[0]) if t > 1][0]
    return s.y_events[0][k][1:]


def DPf(y, z, e, h=1e-6):
    D = np.zeros((2, 3))
    for j, dv in enumerate(np.eye(3) * h):
        D[:, j] = (P(y + dv[0], z + dv[1], e + dv[2]) - P(y - dv[0], z - dv[1], e - dv[2])) / (2 * h)
    return D


e, y, z = 5.292434, 7.96, 1.0175
for _ in range(30):
    z = P(y, z, e)[1]
D0 = DPf(y, z, e)
print('DP at (y, z, e) = (%.4f, %.8f, %.6f):' % (y, z, e))
print(np.array2string(D0, precision=6))
for d in ((1e-4, 0, 0), (0, 1e-4, 0), (0, 0, 1e-5)):
    D1 = DPf(y + d[0], z + d[1], e + d[2])
    print('difference quotient of DP along', d, ':', np.array2string((D1 - D0) / max(d), precision=3))
