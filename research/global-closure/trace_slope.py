"""Floating-point model of the trace slope dz/dy on x = 1/2 (used only to
choose comparison-curve slopes; every slope is then checked rigorously)."""
import numpy as np, json
from numtrace import trace_point, frame
if __name__ == '__main__':
    pts = []
    for y in np.linspace(7.9500, 7.99995, 120):
        y2, z2, T, DP = trace_point(y)
        lam, u, s = frame(DP)
        pts.append((y2, z2, u[1] / u[0], T, lam))
    pts.sort()
    a = np.array(pts)
    c = np.polyfit(a[:, 0] - 7.97, a[:, 2], 6)
    cz = np.polyfit(a[:, 0] - 7.97, a[:, 1], 8)
    resid = np.max(np.abs(np.polyval(c, a[:, 0] - 7.97) - a[:, 2]))
    residz = np.max(np.abs(np.polyval(cz, a[:, 0] - 7.97) - a[:, 1]))
    json.dump(dict(slope=list(c), z=list(cz), resid=resid, residz=residz, pts=pts), open('trace_model.json', 'w'), indent=1)
    print('slope fit residual', resid, 'z fit residual', residz)
