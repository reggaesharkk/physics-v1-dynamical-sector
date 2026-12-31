"""Independent floating-point check of the s-chart (no proof weight).

The s-chart (capd/schart.cpp, schart.py) solves the doubled half-period
system in the blown-up variables (a, b) with the gate functions carried as
extra states.  This script does not use that code: for recorded s-cells it
takes the floating-point Newton zero at the cell centre (record field
y_center = (gamma, beta_y, beta_z, Tb, dT, kappa) at s_c, E_c) and integrates
the ORIGINAL three-dimensional system with scipy (DOP853, rtol 1e-13) from
    W+ = p + rho (0, -1, gamma) + s (0, beta_y, beta_z)
for the time T1 = Tb + rho dT, then from W- for T2 = Tb - rho dT, and reports
the defects |phi_T1(W+) - W-| / rho and |phi_T2(W-) - W+| / rho, and the number
of crossings of the plane x = 1/2 along one period (two are expected).  A
wrong vector field or a wrong closing condition in the s-chart would show up
as defects of order one.  E_y = 43/100 (the E_y-dependence of the orbit is
below 10^-14 on the box).
Usage: python check_orbits_float.py [step]   (every step-th record; default 25); fails if a
defect exceeds 1e-8 rho or an interior crossing occurs."""
import json, math, os, sys
from fractions import Fraction as Fr
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
HERE = os.path.dirname(os.path.abspath(__file__))
EY = 0.43


def field(e, Ez):
    def f(t, u):
        x, y, z = u
        H = (x * (10 - y) - math.tanh(y / EY)) / 2
        return [z * (1 - x) - x, H, e * math.tanh(z / Ez) * H + 1 - z]
    return f


def main(step=25):
    py = brentq(lambda y: (10 - y) / 2 - math.tanh(y / EY), 7, 9, xtol=1e-16)
    recs = [json.loads(l) for l in open(os.path.join(HERE, 'box_BA', 'schart_results.jsonl'))]
    recs = [r for r in recs if r['status'] in ('CONVEX', 'INC')]
    worst = 0.0
    out = []
    for r in recs[::step] + recs[-1:]:
        s = float((Fr(r['s0']) + Fr(r['s1'])) / 2)
        Ez = float((Fr(r['E0']) + Fr(r['E1'])) / 2)
        if s == 0:
            continue
        g, by, bz, Tb, dT, k = (float.fromhex(v) for v in r['y_center'])
        rho = math.sqrt(s)
        e = k / math.tanh(1 / Ez)
        Wp = np.array([0.5, py - rho + s * by, 1 + rho * g + s * bz])
        Wm = np.array([0.5, py + rho + s * by, 1 - rho * g + s * bz])
        T1, T2 = Tb + rho * dT, Tb - rho * dT
        f = field(e, Ez)
        ev = lambda t, u: u[0] - 0.5
        a = solve_ivp(f, (0, T1), Wp, method='DOP853', rtol=1e-13, atol=1e-15, events=ev, dense_output=False)
        b = solve_ivp(f, (0, T2), Wm, method='DOP853', rtol=1e-13, atol=1e-15, events=ev, dense_output=False)
        d1 = np.linalg.norm(a.y[:, -1] - Wm) / rho
        d2 = np.linalg.norm(b.y[:, -1] - Wp) / rho
        # crossings strictly inside the two flights (the start and end points lie on x = 1/2)
        n1 = sum(1 for t in a.t_events[0] if 1e-6 < t < T1 - 1e-6)
        n2 = sum(1 for t in b.t_events[0] if 1e-6 < t < T2 - 1e-6)
        worst = max(worst, d1, d2)
        out.append((r['E0'], r['s0'], d1, d2, n1, n2))
        print('E0 %.6f s %.3e rho %.4f  defect/rho %.2e %.2e  interior crossings %d %d'
              % (float(Fr(r['E0'])), s, rho, d1, d2, n1, n2), flush=True)
    print('records checked', len(out), 'worst defect/rho %.2e' % worst,
          'interior crossings', sorted(set((o[4], o[5]) for o in out)))
    return worst, out


if __name__ == '__main__':
    worst, out = main(int(sys.argv[1]) if len(sys.argv) > 1 else 25)
    if worst > 1e-8 or any(o[4] or o[5] for o in out):
        raise SystemExit('the s-chart zeros are not periodic orbits of the original system')
    print('BA_FLOAT_ORBIT_CHECK_PASS (numerical support, no proof weight)')
