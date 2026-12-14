"""Floating-point model of the trace slope on x = 1/2 outside the attracting
cycle (y < y_a), used only to choose comparison-curve slopes for zone A-.
Points are first returns of points of the lower ray, hence lie on the slow
surface to within the strong contraction; every slope used is then checked
rigorously by the comparison lemma."""
import numpy as np, json
from numtrace import ret, frame

if __name__ == '__main__':
    pts = []
    for y in np.linspace(7.0, 7.9537, 240):
        y1, z1, _, _ = ret(y, 1 + (8 - y) * 0.43)
        y2, z2, T, DP = ret(y1, z1)
        lam, u, s = frame(DP)
        if y1 < 7.9538:
            pts.append((y1, z1, u[1] / u[0], T, lam))
    pts.sort()
    a = np.array(pts)
    c = np.polyfit(a[:, 0] - 7.85, a[:, 2], 10)
    cz = np.polyfit(a[:, 0] - 7.85, a[:, 1], 12)
    resid = np.max(np.abs(np.polyval(c, a[:, 0] - 7.85) - a[:, 2]))
    residz = np.max(np.abs(np.polyval(cz, a[:, 0] - 7.85) - a[:, 1]))
    json.dump(dict(center=7.85, slope=list(c), z=list(cz), resid=resid, residz=residz, range=[a[0, 0], a[-1, 0]], pts=pts),
              open('trace_model_outer.json', 'w'), indent=1)
    print('range', a[0, 0], a[-1, 0], 'n', len(a), 'slope fit residual', resid, 'z fit residual', residz)
