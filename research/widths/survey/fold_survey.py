"""Floating-point survey of the fold of the blown-up small-cycle branch over
the Proposition W box (NUMERICAL EVIDENCE ONLY, no proof weight).

For widths (E_y, E_z) the chart branch delta -> (c, T, kappa)(delta) of
predictor.py (q = p + delta (0, -1, c), section x = 1/2) is continued from
the Hopf point; the fold kappa_F = min_delta kappa(delta) is located by a
golden-section search on the continued branch.  kappa_H(E_y) = 135/26 up to
3.6e-14 (WIDTHS.md, Lemma H-kappa), so the separation is kappa_H - kappa_F.
Usage: python survey/fold_survey.py > survey/fold_survey.json"""
import json, math, os, sys
import numpy as np
from scipy.integrate import solve_ivp

U0 = (0.43269230769230844, 16.019042244414084, 135 / 26)
KH = 135 / 26


def make(EY, EZ):
    CP = 1 - math.tanh(8 / EY) ** 2
    TZ = math.tanh(1 / EZ)

    def field(t, X, k, d):
        a, b, c = X
        G = (a * 2 - b / 2 - CP * b / EY - d * a * b) / 2
        rho = math.tanh((1 + d * c) / EZ) / TZ
        return [-2 * a + c / 2 - d * a * c, G, k * rho * G - c]

    def residual(u, d):
        c, T, k = u
        s = solve_ivp(field, (0, T), [0, -1, c], args=(k, d), method='DOP853', rtol=1e-12, atol=1e-14)
        X = s.y[:, -1]
        return np.array([X[0], X[1] + 1, X[2] - c])

    def solve(d, u):
        u = np.array(u, float)
        for _ in range(30):
            r = residual(u, d)
            J = np.zeros((3, 3))
            for j, h in enumerate((1e-6, 1e-6, 1e-7)):
                du = np.zeros(3)
                du[j] = h
                J[:, j] = (residual(u + du, d) - residual(u - du, d)) / (2 * h)
            st = np.linalg.solve(J, -r)
            u = u + st
            if np.max(abs(st)) < 1e-13:
                break
        return u
    return solve


def fold(EY, EZ, dmax=0.09, step=0.0025):
    solve = make(EY, EZ)
    u = np.array(U0)
    pts = []
    d = 0.0
    while d < dmax:
        d += step
        u = solve(d, u)
        pts.append((d, u.copy()))
        if len(pts) > 2 and pts[-1][1][2] > pts[-2][1][2] and pts[-2][1][2] < pts[-3][1][2]:
            break
    if not (len(pts) > 2 and pts[-2][1][2] < pts[-1][1][2]):
        return dict(E_y=EY, E_z=EZ, fold=None, kappa_min_on_grid=min(p[1][2] for p in pts))
    i = min(range(len(pts)), key=lambda j: pts[j][1][2])
    a, b = pts[max(i - 1, 0)][0], pts[min(i + 1, len(pts) - 1)][0]
    cache = {}

    def h(x):
        if x not in cache:
            near = min(pts, key=lambda p: abs(p[0] - x))[1]
            cache[x] = solve(x, near)
        return cache[x][2]
    g = (math.sqrt(5) - 1) / 2
    x1, x2 = b - g * (b - a), a + g * (b - a)
    for _ in range(40):
        if h(x1) < h(x2):
            b, x2 = x2, x1
            x1 = b - g * (b - a)
        else:
            a, x1 = x1, x2
            x2 = a + g * (b - a)
    dF = (a + b) / 2
    kF = h(dF)
    t = math.tanh(1 / EZ)
    return dict(E_y=EY, E_z=EZ, delta_F=dF, kappa_F=kF, sep_kappa=KH - kF,
                e_F=kF / t, e_H=KH / t, sep_e=(KH - kF) / t)


if __name__ == '__main__':
    EZS = [0.429, 0.4295, 0.42999, 0.43, 0.43001, 0.4301, 0.4305, 0.4308, 0.431]
    EYS = [0.4, 0.43, 0.46]
    out = []
    for ez in EZS:
        for ey in (EYS if ez in (0.429, 0.43, 0.431) else [0.43]):
            r = fold(ey, ez)
            print(json.dumps(r), file=sys.stderr, flush=True)
            out.append(r)
    json.dump(dict(note='floating point, no proof weight', rows=out), sys.stdout, indent=1)
