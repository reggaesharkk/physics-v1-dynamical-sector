"""Cell classification of the lower ray uniformly over the gain slab S.

For a cell [y0, y1] of the ray R = {x = 1/2, y < p_y, z > 1}:

Stage 1 (section, rr4).  Order fences (Lemma F, gain ball S) bound every point
of the global attractor on {x = 1/2, y in [y0, y1]} to a band zl < z < zh,
for every e in S.  Fixed points of the first return P_e with e in S and y in
the cell lie in B = [y0, y1] x [zl, zh] x S and in P(B).  Iterating

  * thinning:  y-, z-range  <-  range  intersected with  P(B),
  * Krawczyk contraction in the unknowns (z, e) with parameter y for
    D(y, z, e) = P_e(y, z) - (y, z):  W  <-  K(W) intersected with W,

either empties the box (cell EXCLUDED: no periodic orbit of any e in S meets
R in the cell) or produces a small box Sigma_box containing every such fixed
point.

Stage 2 (shooting, c2flow).  On a box U around Sigma_box (with the period T in
the return-time enclosure), the parametric Krawczyk test for the shooting
residual R(y, z, T, e) proves that for each y in the cell there is exactly one
zero of R in U, giving a C^2 curve u(y) that contains every point of Sigma
over the cell.  The second-order flow encloses e'(y) and e''(y) along it.  The
cell is labelled CONVEX (e'' > 0), DEC (e' < 0) or INC (e' > 0); otherwise it is
split.

Usage: PROCS=4 python slab_cells.py
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import fpenv
fpenv.ensure()
import json, os, sys, time
from fractions import Fraction as Fr
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import slab_exterior as SX                    # sets the gain ball on exterior.py
X = SX.X
import rr4
import c2flow as C2
import graphnum
from flint import arb, arb_mat

F2a, PY = X.F2a, X.PY
S_LO, S_HI = SX.lo, SX.hi
EM, G_HALF = SX.EM, SX.G_HALF
Y_FOLD = 7.96543831600854272845      # float guide only
PAD_MIN = 1e-4


def hull(lo, hi):
    return lo.union(hi)


def fr_lo(x, den=10**15):
    return Fr(int((x.lower() * den).floor().unique_fmpz()), den)


def fr_hi(x, den=10**15):
    return Fr(int((x.upper() * den).ceil().unique_fmpz()), den)


def band(y0, y1, pad):
    r0, r1 = X.ridge(float(y0)), X.ridge(float(y1))
    if r0 is None or r1 is None:
        return None, 'ridge'
    zh, zl = X.dec(r0 + pad, 12), X.dec(r1 - pad, 12)
    fu = X.fence(y0, zh, +1)
    fl = X.fence(y1, zl, -1)
    if not (fu['ok'] and fl['ok']):
        return None, 'fence'
    return (zl, zh, fu, fl), None


def section(ylo, yhi, zlo, zhi, elo, ehi):
    """rr4 return of the box (exact rational bounds) -> dict or None."""
    ym, zm, em = (ylo + yhi) / 2, (zlo + zhi) / 2, (elo + ehi) / 2
    hy, hz, he = (yhi - ylo) / 2, (zhi - zlo) / 2, (ehi - elo) / 2
    T, _, _ = X.ret_float(float(ym), float(zm))
    cy, cz, ce = F2a(ym) - PY, F2a(zm) - 1, F2a(em)
    c0 = [arb(0), cy.mid(), cz.mid(), ce.mid()]
    M0 = arb_mat([[0, 0, 0], [F2a(hy) + cy.rad(), 0, 0], [0, F2a(hz) + cz.rad(), 0],
                  [0, 0, F2a(he) + ce.rad()]])
    steps = max(320, int(T * 4 * (float(zhi) + 1)) + 1)
    while True:
        try:
            out = rr4.first_return4(rr4.Chart4(+1), c0, M0, [arb(0)] * 4, arb(T), steps, order=X.ORDER)
            break
        except ArithmeticError as ex:
            if any(r in str(ex) for r in ('step too large', 'tube', 'domain', 'tangency')) and steps < 3000:
                steps *= 2
                continue
            return dict(ok=False, why=str(ex)[:40])
    out.update(ok=True, c0=c0, M0=M0, steps=steps)
    return out


def stage1(y0, y1, zl, zh, rounds=6):
    """Thinning + (z, e) Krawczyk contraction. Returns (status, data)."""
    ylo, yhi, zlo, zhi, elo, ehi = y0, y1, zl, zh, SX.E_MINUS, SX.E_PLUS
    hist = []
    for k in range(rounds):
        out = section(ylo, yhi, zlo, zhi, elo, ehi)
        if not out['ok']:
            return 'FAIL', dict(why=out['why'], hist=hist)
        img, DP, Pc, c0 = out['img'], out['DP'], out['Pc'], out['c0']
        Py, Pz = img[1, 0] + PY, img[2, 0] + 1
        Y, Z = F2a(ylo).union(F2a(yhi)), F2a(zlo).union(F2a(zhi))
        Ebox = F2a(elo).union(F2a(ehi))
        rec = dict(box=[str(ylo), str(yhi), str(zlo), str(zhi), str(elo), str(ehi)],
                   Py=[float(Py.lower()), float(Py.upper())], Pz=[float(Pz.lower()), float(Pz.upper())])
        if not Py.overlaps(Y) or not Pz.overlaps(Z):
            rec['test'] = 'C0'
            hist.append(rec)
            return 'EXCLUDED', dict(hist=hist)
        # thinning (fixed points lie in P(B))
        nylo, nyhi = max(ylo, fr_lo(Py)), min(yhi, fr_hi(Py))
        nzlo, nzhi = max(zlo, fr_lo(Pz)), min(zhi, fr_hi(Pz))
        # Krawczyk in (z, e), parameter y
        J = arb_mat([[DP[1, 2], DP[1, 3]], [DP[2, 2] - 1, DP[2, 3]]])
        Dy = arb_mat([[DP[1, 1] - 1], [DP[2, 1]]])
        Dc = arb_mat([[Pc[1, 0] - c0[1]], [Pc[2, 0] - c0[2]]])
        try:
            Cm = arb_mat([[J[i, j].mid() for j in range(2)] for i in range(2)]).inv()
        except ZeroDivisionError:
            Cm = None
        if Cm is not None:
            ycen = c0[1] + PY
            Wz, We = Z - (c0[2] + 1), Ebox - c0[3]
            K = arb_mat([[c0[2] + 1], [c0[3]]]) - Cm * Dc - (Cm * Dy) * arb_mat([[Y - ycen]]) \
                + (arb_mat([[1, 0], [0, 1]]) - Cm * J) * arb_mat([[Wz], [We]])
            Kz, Ke = K[0, 0], K[1, 0]
            rec['K'] = [Kz.str(6, radius=True), Ke.str(6, radius=True)]
            if not Kz.overlaps(Z) or not Ke.overlaps(Ebox):
                rec['test'] = 'K'
                hist.append(rec)
                return 'EXCLUDED', dict(hist=hist)
            nzlo, nzhi = max(nzlo, fr_lo(Kz)), min(nzhi, fr_hi(Kz))
            nelo, nehi = max(elo, fr_lo(Ke, 10**18)), min(ehi, fr_hi(Ke, 10**18))
        else:
            nelo, nehi = elo, ehi
        if nylo > nyhi or nzlo > nzhi or nelo > nehi:
            rec['test'] = 'empty'
            hist.append(rec)
            return 'EXCLUDED', dict(hist=hist)
        rec['tau'] = [float(out['tau'].lower()), float(out['tau'].upper())]
        hist.append(rec)
        shrink = (nzhi - nzlo) < Fr(9, 10) * (zhi - zlo) or (nehi - nelo) < Fr(9, 10) * (ehi - elo) \
            or (nyhi - nylo) < Fr(9, 10) * (yhi - ylo)
        ylo, yhi, zlo, zhi, elo, ehi = nylo, nyhi, nzlo, nzhi, nelo, nehi
        if not shrink:
            break
    tau = out['tau']
    if (ehi - elo) > Fr(9, 10) * (SX.E_PLUS - SX.E_MINUS):
        # thinning is sound without gain contraction: sigma still contains every
        # fixed point over the cell; the caller decides whether to try stage 2
        return 'UNCONTRACTED', dict(why='no gain contraction', hist=hist,
                                    sigma=[str(v) for v in (ylo, yhi, zlo, zhi, elo, ehi)],
                                    tau=[str(fr_lo(tau, 10**12)), str(fr_hi(tau, 10**12))])
    return 'LOCALISED', dict(hist=hist, sigma=[str(v) for v in (ylo, yhi, zlo, zhi, elo, ehi)],
                             tau=[str(fr_lo(tau, 10**12)), str(fr_hi(tau, 10**12))])


def krawczyk_R(res, yc, Ybox, U, uc):
    """Parametric Krawczyk for R(y, u) = 0 on U (u = (z, T, e)), y in Ybox."""
    D1 = res['D1']
    B = arb_mat([[D1[i, j] for j in (1, 2, 3)] for i in range(3)])
    Ry = arb_mat([[D1[i, 0]] for i in range(3)])
    Cm = arb_mat([[B[i, j].mid() for j in range(3)] for i in range(3)]).inv()
    I3 = arb_mat([[1 if i == j else 0 for j in range(3)] for i in range(3)])
    dU = arb_mat([[U[i] - uc[i]] for i in range(3)])
    L = I3 - Cm * B
    K = arb_mat([[uc[i]] for i in range(3)]) - Cm * res['R0'] - (Cm * Ry) * arb_mat([[Ybox - yc]]) + L * dU
    inside = all(K[i, 0].lower() > U[i].lower() and K[i, 0].upper() < U[i].upper() for i in range(3))
    return K, inside


def stage2(y0, y1, sigma, tau):
    """Second-order classification of a localised cell."""
    ylo, yhi, zlo, zhi, elo, ehi = map(Fr, sigma)
    tlo, thi = map(Fr, tau)
    yc = (y0 + y1) / 2
    zc, Tc, ec = graphnum.graph_point(float(yc))
    # centre (exact rationals) and radii covering Sigma_box, the period window and the cell
    cen = [yc, Fr(float(zc)), Fr(float(Tc)), Fr(float(ec))]
    lo = [y0, zlo, tlo, elo]
    hi = [y1, zhi, thi, ehi]
    rad = [max(abs(c - a), abs(b - c)) * Fr(101, 100) + Fr(1, 10**15) for c, a, b in zip(cen, lo, hi)]
    cs = [F2a(v) for v in cen]
    t0 = time.time()
    try:
        res = C2.shooting_box(cs[0], cs[1], cs[2], cs[3], F2a(rad[0]), F2a(rad[1]), F2a(rad[2]), F2a(rad[3]),
                              steps=800, order=10)
    except ArithmeticError as ex:
        return 'FAIL', dict(why='c2 box ' + str(ex)[:30])
    except ZeroDivisionError:
        return 'FAIL', dict(why='c2 box singular')
    cm = res['centre']
    ycen = cm[1] + PY
    uc = [cm[2] + 1, cm[4], cm[3]]                         # (z, T, e) at the centre
    U = [F2a(cen[1]) + arb(0, 1) * F2a(rad[1]), F2a(cen[2]) + arb(0, 1) * F2a(rad[2]),
         F2a(cen[3]) + arb(0, 1) * F2a(rad[3])]
    Ybox = F2a(y0).union(F2a(y1))
    try:
        K, inside = krawczyk_R(res, ycen, Ybox, U, uc)
        cu = C2.curvature(res)
    except ZeroDivisionError:
        return 'FAIL', dict(why='singular B')
    rec = dict(U=[[str(fr_lo(u)), str(fr_hi(u))] for u in U], rad=[str(r) for r in rad],
               K=[K[i, 0].str(8, radius=True) for i in range(3)],
               d2e=[float(cu['d2e'].lower()), float(cu['d2e'].upper())],
               de_box=[float(cu['de'].lower()), float(cu['de'].upper())], c2sec=round(time.time() - t0, 1))
    if not inside:
        return 'FAIL', dict(why='krawczyk', **rec)
    # endpoint enclosures for the joins
    Kl, _ = krawczyk_R(res, ycen, F2a(y0), U, uc)
    Kr, _ = krawczyk_R(res, ycen, F2a(y1), U, uc)
    rec['K_y0'] = [[str(fr_lo(Kl[i, 0])), str(fr_hi(Kl[i, 0]))] for i in range(3)]
    rec['K_y1'] = [[str(fr_lo(Kr[i, 0])), str(fr_hi(Kr[i, 0]))] for i in range(3)]
    if cu['d2e'] > 0:
        return 'CONVEX', rec
    # e' at the centre zero (tight run) and mean value along the curve
    rho = Fr(1, 10**11)
    try:
        rt = C2.shooting_box(cs[0], cs[1], cs[2], cs[3], F2a(Fr(1, 10**30)), F2a(rho), F2a(rho), F2a(rho),
                             steps=TIGHT_STEPS, order=10)
        Ut = [F2a(cen[i]) + arb(0, 1) * F2a(rho) for i in (1, 2, 3)]
        cmt = rt['centre']
        Kt, ins_t = krawczyk_R(rt, cmt[1] + PY, F2a(yc), Ut, [cmt[2] + 1, cmt[4], cmt[3]])
        ct = C2.curvature(rt)
    except (ArithmeticError, ZeroDivisionError) as ex:
        return 'FAIL', dict(why='tight ' + str(ex)[:30], **rec)
    if not ins_t:
        return 'FAIL', dict(why='tight krawczyk', **rec)
    de_mv = ct['de'] + cu['d2e'] * arb(0, 1) * F2a(rad[0])
    rec['de_c'] = ct['de'].str(8, radius=True)
    rec['de_mv'] = [float(de_mv.lower()), float(de_mv.upper())]
    if de_mv < 0:
        return 'DEC', rec
    if de_mv > 0:
        return 'INC', rec
    # Second curvature box.  For y in [y0, y1] the unique zero of R(y, .) in U lies
    # in the Krawczyk image K, so the zero curve lies in U2 := K + pad.  The
    # second derivative of e along the curve is enclosed on U2 instead of U.
    Kx = [[fr_lo(K[i, 0]), fr_hi(K[i, 0])] for i in range(3)]
    U2 = [[a - (b - a) / 10 - Fr(1, 10**15), b + (b - a) / 10 + Fr(1, 10**15)] for a, b in Kx]
    c2 = [(a + b) / 2 for a, b in U2]
    r2 = [(b - a) / 2 for a, b in U2]
    try:
        res2 = C2.shooting_box(cs[0], F2a(c2[0]), F2a(c2[1]), F2a(c2[2]), F2a(rad[0]), F2a(r2[0]), F2a(r2[1]),
                               F2a(r2[2]), steps=800, order=10)
        cu2 = C2.curvature(res2)
    except (ArithmeticError, ZeroDivisionError) as ex:
        return 'FAIL', dict(why='sign; U2 ' + str(ex)[:30], **rec)
    rec['K_exact'] = [[str(a), str(b)] for a, b in Kx]
    rec['U2'] = [[str(a), str(b)] for a, b in U2]
    rec['d2e_U2'] = [float(cu2['d2e'].lower()), float(cu2['d2e'].upper())]
    if cu2['d2e'] > 0:
        rec['curv_box'] = 'U2'
        return 'CONVEX', rec
    de_mv = ct['de'] + cu2['d2e'] * arb(0, 1) * F2a(rad[0])
    rec['de_mv_U2'] = [float(de_mv.lower()), float(de_mv.upper())]
    rec['curv_box'] = 'U2'
    if de_mv < 0:
        return 'DEC', rec
    if de_mv > 0:
        return 'INC', rec
    return 'FAIL', dict(why='sign', **rec)


def test_cell(task):
    y0, y1 = Fr(task['y0']), Fr(task['y1'])
    t0 = time.time()
    rec = dict(y0=str(y0), y1=str(y1))
    pad = max(PAD_MIN, min(2e-3, float(y1 - y0) / 8))
    b, why = band(y0, y1, pad)
    if b is None:
        rec.update(status='OPEN', why=why, sec=round(time.time() - t0, 1))
        return rec
    zl, zh, fu, fl = b
    rec.update(zl=str(zl), zh=str(zh), upper=fu, lower=fl)
    st, d = stage1(y0, y1, zl, zh)
    rec['stage1'] = d
    if st == 'EXCLUDED':
        rec.update(status='EXCLUDED', sec=round(time.time() - t0, 1))
        return rec
    if st == 'UNCONTRACTED':
        # heuristic switch only (no proof weight): try stage 2 when the floating-point
        # graph gain at the cell centre is within 2e-6 of the slab
        eg = float(graphnum.graph_point(float((y0 + y1) / 2))[2])
        if not (float(SX.E_MINUS) - 2e-6 <= eg <= float(SX.E_PLUS) + 2e-6):
            st = 'FAIL'
        else:
            rec['stage1_uncontracted'] = True
    if st == 'FAIL':
        rec.update(status='OPEN', why='stage1 ' + d['why'], sec=round(time.time() - t0, 1))
        return rec
    lab, d2 = stage2(y0, y1, d['sigma'], d['tau'])
    rec['stage2'] = d2
    rec.update(status=lab if lab != 'FAIL' else 'OPEN', sec=round(time.time() - t0, 1))
    if lab == 'FAIL':
        rec['why'] = 'stage2 ' + d2.get('why', '')
    return rec


TIGHT_STEPS = 400              # centre run (radius 1e-11); cells recorded before 2026-12-16 used 800
Y_SWITCH = 7.959784030551      # first-pass cells below this ordinate were run with factor 5e-4


def width_rule(y):
    # The mean-value error of e' is about 2.3e6 r^2 against |e'| ~ 0.106 d, so
    # r = c sqrt(d) gives a d-independent ratio; c = 3e-4 keeps it near 1/2.
    d = abs(float(y) - Y_FOLD)
    c = 5e-4 if float(y) < Y_SWITCH - 1e-13 else 3e-4
    return max(1e-7, c * d ** 0.5)


def initial_cells(ylo, yhi, graph_lo=Fr(79525, 10**4), graph_hi=Fr(79845, 10**4), far=Fr(1, 4000)):
    out = []
    y = ylo
    while y < yhi:
        if graph_lo <= y < graph_hi:
            w = Fr(width_rule(y)).limit_denominator(10**12)
        else:
            w = far
        nxt = min(yhi, Fr(int((y + w) * 10**12), 10**12))
        if nxt <= y:
            nxt = min(yhi, y + Fr(1, 10**12))
        if y < graph_lo < nxt:
            nxt = graph_lo
        if y < graph_hi < nxt:
            nxt = graph_hi
        out.append(dict(y0=str(y), y1=str(nxt)))
        y = nxt
    return out


def run(cells, results, procs=4, min_w=Fr(1, 10**9)):
    done = {}
    if os.path.exists(results):
        for line in open(results):
            d = json.loads(line)
            done[(d['y0'], d['y1'])] = d
    todo, leaves = cells, []
    while todo:
        new = [t for t in todo if (t['y0'], t['y1']) not in done]
        if new:
            print('running', len(new), 'cells', flush=True)
            with Pool(procs) as pool, open(results, 'a') as f:
                for rec in pool.imap_unordered(test_cell, new, chunksize=1):
                    f.write(json.dumps(rec) + '\n')
                    f.flush()
                    done[(rec['y0'], rec['y1'])] = rec
        nxt = []
        for t in todo:
            rec = done[(t['y0'], t['y1'])]
            if rec['status'] != 'OPEN':
                leaves.append(rec)
            elif Fr(rec['y1']) - Fr(rec['y0']) > min_w:
                y0, y1 = Fr(rec['y0']), Fr(rec['y1'])
                ym = (y0 + y1) / 2
                nxt += [dict(y0=str(y0), y1=str(ym)), dict(y0=str(ym), y1=str(y1))]
            else:
                leaves.append(rec)
        todo = nxt
    leaves.sort(key=lambda r: Fr(r['y0']))
    return leaves


if __name__ == '__main__':
    ylo = Fr(sys.argv[1]) if len(sys.argv) > 1 else X.Y_B
    yhi = Fr(sys.argv[2]) if len(sys.argv) > 2 else Fr(7995, 1000)
    tag = sys.argv[3] if len(sys.argv) > 3 else 'cells'
    res = os.path.join(HERE, tag + '_results.jsonl')
    leaves = run(initial_cells(ylo, yhi), res, procs=int(os.environ.get('PROCS', '4')))
    json.dump(dict(gain=[str(SX.E_MINUS), str(SX.E_PLUS)], ylo=str(ylo), yhi=str(yhi), leaves=leaves),
              open(os.path.join(HERE, tag + '_ledger.json'), 'w'))
    from collections import Counter
    print(Counter(r['status'] for r in leaves))
