"""Exterior ribbon test and physical stage-1 return with the widths adjoined
as states: (xi_1, xi_2, xi_3, kappa, E_z, E_y).

slab/slab_exterior.ribbon_box adjoins the gain as a fourth state of rr4;
here rr4.Chart4 gets the state (xi_1, xi_2, xi_3, kappa, E_z, E_y) and the
mean-value columns d/dE_z, d/dE_y (rr4.chart_series, width version), so the
width intervals enter through the variational matrix instead of untracked
balls (FAILED.md W2, W3: with untracked balls most ribbons fail; the y-gate
matters on orbits that reach y ~ 3).
The test itself (lrow functional, mean-value enclosure G of l.(P(q) - q)
over the ribbon, slab and width box; ok iff 0 is not in G) is unchanged.
"""
import rr4
from flint import arb, arb_mat
import c2eps as CE
import widths as W

EYC = W.EY.mid()
EYR = arb(abs(W.EY - EYC).upper())         # E_y box = EYC + [-EYR, EYR]


def install(SX, X):
    EZC, EZR = CE.EZC, CE.EZR

    def ribbon_box(y0, y1, zl, zh):
        F2a, PY = X.F2a, X.PY
        ym, zm = (y0 + y1) / 2, (zl + zh) / 2
        hy, hz = (y1 - y0) / 2, (zh - zl) / 2
        T, Pf, D = X.ret_float(float(ym), float(zm))
        cy, cz = F2a(ym) - PY, F2a(zm) - 1
        c0 = [arb(0), cy.mid(), cz.mid(), SX.EM, EZC, EYC]
        r0 = [arb(0), arb(0, cy.rad()), arb(0, cz.rad()), arb(0), arb(0), arb(0)]
        M0 = arb_mat([[0, 0, 0, 0, 0], [F2a(hy), 0, 0, 0, 0], [0, F2a(hz), 0, 0, 0],
                      [0, 0, arb(SX.G_HALF), 0, 0], [0, 0, 0, EZR, 0], [0, 0, 0, 0, EYR]])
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
        for j in range(5):
            G += (la[0] * (DM[1, j] - M0[1, j]) + la[1] * (DM[2, j] - M0[2, j])) * U
        G += la[0] * (Dr[1, 0] - r0[1]) + la[1] * (Dr[2, 0] - r0[2])
        rec.update(l=[str(t) for t in l], G=[float(G.lower()), float(G.upper())])
        rec.update(ok=not G.contains(0), test='L')
        return rec

    SX.ribbon_box = ribbon_box
    X.ribbon_box = ribbon_box


def install_cells(SC):
    """slab_cells.section with E_z, E_y adjoined as fifth and sixth states.

    stage1 uses Pc - c0 (image of the centre) as the residual at the centre of
    its (z, kappa) Krawczyk operator.  With E_z a state, the centre carries the
    centre width EZC; the returned Pc is widened by DP[:, 4] [-EZR, EZR] (mean
    value theorem in (E_z, E_y); DP encloses the derivative over the box), so
    that Pc - c0 encloses P(c0; E) - c0 for every E in the box and stage1's
    operator keeps its meaning.  img, DP (columns 0..3), tau are enclosures
    over the box including the width interval."""
    F2a, PY, X = SC.F2a, SC.PY, SC.X
    EZC, EZR = CE.EZC, CE.EZR

    def section(ylo, yhi, zlo, zhi, elo, ehi):
        ym, zm, em = (ylo + yhi) / 2, (zlo + zhi) / 2, (elo + ehi) / 2
        hy, hz, he = (yhi - ylo) / 2, (zhi - zlo) / 2, (ehi - elo) / 2
        T, _, _ = X.ret_float(float(ym), float(zm))
        cy, cz, ce = F2a(ym) - PY, F2a(zm) - 1, F2a(em)
        c0 = [arb(0), cy.mid(), cz.mid(), ce.mid(), EZC, EYC]
        M0 = arb_mat([[0, 0, 0, 0, 0], [F2a(hy) + cy.rad(), 0, 0, 0, 0], [0, F2a(hz) + cz.rad(), 0, 0, 0],
                      [0, 0, F2a(he) + ce.rad(), 0, 0], [0, 0, 0, EZR, 0], [0, 0, 0, 0, EYR]])
        steps = max(320, int(T * 4 * (float(zhi) + 1)) + 1)
        while True:
            try:
                out = rr4.first_return4(rr4.Chart4(+1), c0, M0, [arb(0)] * 6, arb(T), steps, order=X.ORDER)
                break
            except ArithmeticError as ex:
                if any(r in str(ex) for r in ('step too large', 'tube', 'domain', 'tangency')) and steps < 3000:
                    steps *= 2
                    continue
                return dict(ok=False, why=str(ex)[:40])
        DP, Pc = out['DP'], out['Pc']
        Uz, Uy = arb(0, EZR.upper()), arb(0, EYR.upper())
        out['Pc'] = arb_mat([[Pc[i, 0] + DP[i, 4] * Uz + DP[i, 5] * Uy] for i in range(6)])
        out.update(ok=True, c0=c0, M0=M0, steps=steps)
        return out

    SC.section = section
