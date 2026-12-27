"""Blow-up chart cells on the near-equilibrium ray, uniformly over a width box
and a kappa slab.

Chart: lower-ray point (1/2, p_y - delta, 1 + delta c) <-> xi = (0, -1, c) at
scale delta.  A periodic orbit of gain kappa crossing the ray there is a zero
of the shooting residual R(delta; c, T, kappa; E) of c2eps.py (width version)
with T its period (first-return time, section lemma).  E_y is an untracked
ball in every enclosure (its effect near p is O(1e-14)); E_z is a tracked
constant state with a mean-value column.

For a cell [d0, d1] (d0 >= 0):
  1. c-range: zone P- cone (ledger of this box) for d1 <= 447/50000, order
     fences (Lemma F, kappa slab, width balls) beyond.
  2. One validated first return (rr4, Chart4 with the delta ball or Chart5
     with delta a state; E_z a state) over {xi = (0, -1, c)}: if P_2 misses -1
     the cell is EXCLUDED; otherwise c is thinned and the return-time window
     recorded.
  3. Box U = (c, T, kappa) containing the thinned c-range, the return window
     and the kappa slab; parametric Krawczyk operator
        K = u_c - C R(u_c; delta_c, Ez_c) + (I - C B)(U - u_c)
              - C R_delta [-r_d, r_d] - C R_Ez [-r_z, r_z],
     with B, R_delta, R_Ez enclosed over U x cell x width box (mean value
     theorem along segments; R_Ez is the column added in this directory).
     K in int U: for every delta in the cell and every width in the box,
     exactly one zero in U (UNIQUE).
  4. Labels, from the certified data, uniformly over the width box:
       OUTSIDE   K_kappa misses the slab (no orbit with kappa in the slab);
     otherwise second order as in hopf/chain.py: h'(delta_c) at the centre and
     h'' over the cell from eps-jet values (u'' = -B^{-1} D^2R[dv, dv],
     dv = (1, u'), E_z fixed along dv), uniformly over the width box:
       CONCAVE0  d0 = 0 and sup h'' < 0;
       DEC/INC   h'(delta_c) + h''[-r, r] has a sign;
       CONVEX    no sign, but inf h'' > 0 (fold block); here also
                 d kappa/d E_z along the branch over K x cell x box (hz_box);
       CONCAVE   no sign, but sup h'' < 0; usable only in the initial
                 concave block next to the Hopf cell, where h'(0) = 0 gives
                 h' < 0 (WIDTHS.md, Lemma U; position checked by wassemble).
  5. Endpoint enclosures K_left, K_right (gluing, joins).
Every number recorded is an outward-rounded decimal string of an Arb ball.

Usage: PROCS=4 python wchart.py [run|test D0 D1]
"""
import wconfig as C
C.use_s2_cone()
import json, os, sys, time
from fractions import Fraction as Fr
from multiprocessing import Pool
import rr4
import blowup_p as BP
import blowup_ext as BX
from flint import arb, arb_mat
import c2eps as CE
import widths as W
from predictor import solve, U0, return_time

F2a = C.F2a
SX = C.SX
GAIN = SX.S
I3 = arb_mat([[int(i == j) for j in range(3)] for i in range(3)])
STEPS, ORDER = 400, 10
EZC, EZR = CE.EZC, CE.EZR
ZERO = arb(0)


def s(x, n=20):
    """Recorded ball: midpoint with n digits even where they are not all
    accurate (more=True), radius rounded up; the printed ball contains x.
    Without more=True Arb drops inaccurate midpoint digits, which over a width
    box loses the sign of thin slopes and the side of gain enclosures
    (FAILED.md W6)."""
    return x.str(n, radius=True, more=True)


def ball(lo, hi):
    return arb(lo).union(arb(hi))


def c_bounds(d0, d1):
    return BX.c_bounds(d0, d1)


def first_return_piece(d0, d1, clo, chi, T):
    """Validated first return of {(0, -1, c) : c in [clo, chi]} x slab x E_z box
    at the scales delta in [d0, d1]: returns (Py, Pz, tau, steps)."""
    cm, hc = (clo + chi) / 2, (chi - clo) / 2
    if d0 == 0:
        ch = rr4.Chart4(+1, F2a(d0).union(F2a(d1)))
        c0 = [ZERO, arb(-1), F2a(cm).mid(), SX.EM, EZC]
        M0 = arb_mat([[0, 0, 0], [0, 0, 0], [F2a(hc) + F2a(cm).rad(), 0, 0], [0, arb(SX.G_HALF), 0],
                      [0, 0, EZR]])
    else:
        ch = rr4.Chart5(+1)
        dm, hd = (d0 + d1) / 2, (d1 - d0) / 2
        c0 = [ZERO, arb(-1), F2a(cm).mid(), SX.EM, F2a(dm).mid(), EZC]
        M0 = arb_mat([[0, 0, 0, 0], [0, 0, 0, 0], [F2a(hc) + F2a(cm).rad(), 0, 0, 0],
                      [0, arb(SX.G_HALF), 0, 0], [0, 0, F2a(hd) + F2a(dm).rad(), 0], [0, 0, 0, EZR]])
    steps = 800
    retimed = False
    while True:
        try:
            out = rr4.first_return4(ch, c0, M0, [ZERO] * len(c0), arb(T), steps, order=12)
            return out['img'][1, 0], out['img'][2, 0], out['tau'], steps
        except ArithmeticError as ex:
            if any(r in str(ex) for r in ('step too large', 'tube', 'domain', 'tangency')) and steps < 6400:
                steps *= 2
                continue
            if any(r in str(ex) for r in ('return window', 'return speed', 'return tube')) and not retimed:
                T = round(return_time(float((d0 + d1) / 2), float(cm), float(SX.EM)), 6)
                retimed = True
                continue
            raise


def first_return_window(d0, d1, clo, chi, T, piece=Fr(4, 1000), depth=0):
    """Fixed points of the first return with kappa in the slab, delta in
    [d0, d1], c in [clo, chi], E in the box: thinned c-range and return-time
    window (union over pieces; a piece whose P_2 misses -1 or whose thinned
    range is empty contains none)."""
    n = max(1, int(-(-(chi - clo) // piece)))
    hist, keep = [], []
    for i in range(n):
        a, b = clo + (chi - clo) * i / n, clo + (chi - clo) * (i + 1) / n
        for k in range(6):
            try:
                Py, Pz, tau, steps = first_return_piece(d0, d1, a, b, T)
            except ArithmeticError:
                if depth < 3 and b - a > Fr(1, 10**6):
                    st, w, h = first_return_window(d0, d1, a, b, T, (b - a) / 4, depth + 1)
                    hist.extend(h)
                    if st == 'WINDOW':
                        keep.append(w)
                    break
                raise
            hist.append(dict(c=[str(a), str(b)], Py1=s(Py + 1, 8), Pz=s(Pz, 12), tau=s(tau, 12), steps=steps))
            if not Py.contains(-1):
                break
            nlo = max(a, Fr(int((Pz.lower() * 10**15).floor().unique_fmpz()), 10**15))
            nhi = min(b, Fr(int((Pz.upper() * 10**15).ceil().unique_fmpz()), 10**15))
            if nlo > nhi:
                break
            stall = (nhi - nlo) > Fr(9, 10) * (b - a)
            if stall or k == 5:
                keep.append((nlo, nhi, tau))
                break
            a, b = nlo, nhi
    if not keep:
        return 'EXCLUDED', None, hist
    lo = min(w[0] for w in keep)
    hi = max(w[1] for w in keep)
    tau = keep[0][2]
    for w in keep[1:]:
        tau = tau.union(w[2])
    return 'WINDOW', (lo, hi, tau), hist


def krawczyk(dc, rd, U, ends):
    """One parametric Krawczyk step on the delta-cell dc +- rd, the E_z box and U."""
    uc = [x.mid() for x in U]
    R0 = CE.first_order_box(dc, *uc, ZERO, ZERO, ZERO, ZERO, steps=STEPS, order=ORDER)['R0']
    B, Rd, Rz = CE.value_jacobian(dc, *U, rd, ZERO, ZERO, ZERO, steps=STEPS, order=ORDER, with_ez=True)
    Cm = arb_mat([[B[i, j].mid() for j in range(3)] for i in range(3)]).inv()
    dU = arb_mat([[U[i] - uc[i]] for i in range(3)])
    zt = (Cm * Rz) * arb_mat([[arb(0, EZR.upper())]])
    base = CE.col(uc) - Cm * R0 + (I3 - Cm * B) * dU - zt
    K = base - (Cm * Rd) * arb_mat([[arb(0, rd.upper())]])
    Ke = [base - (Cm * Rd) * arb_mat([[e - dc]]) for e in ends]
    return K, Ke, B, Rd, Rz


def centre_box(dcm, Kb, iters=3):
    """Krawczyk at the single scale dcm (all E in the box), started from Kb."""
    U = list(Kb)
    for _ in range(iters):
        K = krawczyk(dcm, ZERO, U, [])[0]
        new = []
        for i in range(3):
            lo, hi = max(K[i, 0].lower(), U[i].lower()), min(K[i, 0].upper(), U[i].upper())
            if lo > hi:
                raise ArithmeticError('centre solve: empty intersection')
            new.append(ball(lo, hi))
        stop = all(new[i].rad() > 0.5 * U[i].rad() for i in range(3))
        U = new
        if stop:
            break
    return U


def krawczyk_cell(dcm, rd, U, ends, it):
    """Iterate K cap U (plain steps, then epsilon-inflation as hopf FAILED.md F9)."""
    status = None
    K = Ke = B = Rd = Rz = None
    for k in range(5):
        K, Ke, B, Rd, Rz = krawczyk(dcm, rd, U, ends)
        inside = [K[i, 0].lower() > U[i].lower() and K[i, 0].upper() < U[i].upper() for i in range(3)]
        it.append(dict(K=[s(K[i, 0], 16) for i in range(3)], U=[s(x, 16) for x in U], inside=inside))
        if all(inside):
            return 'UNIQUE', U, K, Ke, B, Rd, Rz
        new = []
        for i in range(3):
            lo, hi = max(K[i, 0].lower(), U[i].lower()), min(K[i, 0].upper(), U[i].upper())
            if lo > hi:
                return 'EXCLUDED', U, K, Ke, B, Rd, Rz
            new.append(ball(lo, hi))
        if k >= 2 and inside[0] and inside[1] and not inside[2]:
            new[2] = K[2, 0] + arb(0, (K[2, 0].rad() / 10).upper())
        U = new
    for k in range(4):
        U = [K[i, 0] + arb(0, (K[i, 0].rad() / 10 + 1e-15).upper()) for i in range(3)]
        K, Ke, B, Rd, Rz = krawczyk(dcm, rd, U, ends)
        inside = [K[i, 0].lower() > U[i].lower() and K[i, 0].upper() < U[i].upper() for i in range(3)]
        it.append(dict(K=[s(K[i, 0], 16) for i in range(3)], U=[s(x, 16) for x in U], inside=inside,
                       inflated=True))
        if all(inside):
            return 'UNIQUE', U, K, Ke, B, Rd, Rz
        if any(K[i, 0].upper() < U[i].lower() or K[i, 0].lower() > U[i].upper() for i in range(3)):
            return 'EXCLUDED', U, K, Ke, B, Rd, Rz
    return status, U, K, Ke, B, Rd, Rz


def second_order(d0, d1, dcm, Kb, B, rec):
    """h'(delta_c) (all E) and h'' on the cell (all E); fills rec, returns (h1, h2, ok)."""
    Kc = centre_box(dcm, Kb)
    rec['K_centre'] = [s(x, 20) for x in Kc]
    B0, R0d = CE.value_jacobian(dcm, *Kc, ZERO, ZERO, ZERO, ZERO, steps=STEPS, order=ORDER)
    up0 = -B0.solve(R0d)
    rec['u1_centre'] = [s(up0[i, 0], 12) for i in range(3)]
    U2 = [arb(0, 1), arb(0, 100), arb(0, 1)]
    r = F2a((d1 - d0) / 2) + abs(F2a((d0 + d1) / 2) - dcm)
    ok = False
    for k in range(4):
        dvb = [up0[i, 0] + U2[i] * arb(0, r.upper()) for i in range(3)]
        jr = CE.jet_box(dcm, *Kb, arb(r.upper()), ZERO, ZERO, ZERO, *dvb, steps=STEPS, order=ORDER)
        Un = -B.solve(jr['Q2'] * 2)
        Un = [Un[i, 0] for i in range(3)]
        ok = all(Un[i].lower() > U2[i].lower() and Un[i].upper() < U2[i].upper() for i in range(3))
        if ok:
            break
        U2 = [Un[i] + arb(0, (abs(Un[i]).upper() * 0.5 + 1e-3)) for i in range(3)]
    rec['u2_cell'] = [s(x, 12) for x in Un]
    rec['u2_valid'] = ok
    return up0[2, 0], Un[2], ok, r


def cell(task):
    d0, d1 = Fr(task['d0']), Fr(task['d1'])
    t0 = time.time()
    rec = dict(d0=str(d0), d1=str(d1), box=C.TAG)
    try:
        clo, chi = c_bounds(d0, d1)
        rec['c_bounds'] = [str(clo), str(chi)]
        Tg = solve(float((d0 + d1) / 2), U0)[1]
        st, win, hist = first_return_window(d0, d1, clo, chi, Tg)
        rec['return'] = hist
        if st == 'EXCLUDED':
            rec.update(status='EXCLUDED', test='return', sec=round(time.time() - t0, 1))
            return rec
        clo, chi, tau = win
        rec['window'] = [str(clo), str(chi), s(tau, 16)]
        dc = F2a((d0 + d1) / 2)
        dcm = dc.mid()
        rd = arb((abs(dc - dcm) + F2a((d1 - d0) / 2)).upper())
        ends = [F2a(d0), F2a(d1)]
        pr = [solve(float(x), U0) for x in (d0, d1)]
        ce = 4e-7 + 1e-3 * float(d1 - d0)
        Uc = ball(F2a(clo).lower(), F2a(chi).upper()).union(arb(min(p[0] for p in pr) - 1e-5)).union(
            arb(max(p[0] for p in pr) + 1e-5))
        UT = tau.union(arb(min(p[1] for p in pr) - 1e-4)).union(arb(max(p[1] for p in pr) + 1e-4))
        Ue = GAIN.union(arb(min(p[2] for p in pr) - ce)).union(arb(max(p[2] for p in pr) + ce))
        U = [Uc, UT, Ue]
        assert Uc.lower() <= F2a(clo).lower() and F2a(chi).upper() <= Uc.upper()
        assert UT.lower() <= tau.lower() and tau.upper() <= UT.upper()
        assert Ue.lower() <= GAIN.lower() and GAIN.upper() <= Ue.upper()
        rec['U0'] = [s(x, 16) for x in U]
        it = []
        status, U, K, Ke, B, Rd, Rz = krawczyk_cell(dcm, rd, U, ends, it)
        rec['krawczyk'] = it
        if status != 'UNIQUE':
            rec.update(status=status or 'OPEN', why=None if status else 'krawczyk', sec=round(time.time() - t0, 1))
            return rec
        Kb = [K[i, 0] for i in range(3)]
        rec['K'] = [s(x, 20) for x in Kb]
        rec['U'] = [s(x, 20) for x in U]
        rec['K_ends'] = [[s(Ke[j][i, 0], 20) for i in range(3)] for j in range(2)]
        rec['detB'] = s(B.det(), 10)
        # gain enclosure over the cell and the width box: the K box itself
        if Kb[2].upper() < GAIN.lower() or Kb[2].lower() > GAIN.upper():
            rec.update(status='OUTSIDE', test='K', sec=round(time.time() - t0, 1))
            return rec
        h1, h2, ok, r = second_order(d0, d1, dcm, Kb, B, rec)
        slope = h1 + h2 * arb(0, r.upper())
        rec['h1_cell_bounds'] = [slope.lower().str(12, radius=False), slope.upper().str(12, radius=False)]
        rec['h2_cell_bounds'] = [h2.lower().str(12, radius=False), h2.upper().str(12, radius=False)]
        if not ok:
            lab = 'OPEN'
        elif d0 == 0 and h2 < 0:
            lab = 'CONCAVE0'
        elif slope < 0:
            lab = 'DEC'
        elif slope > 0:
            lab = 'INC'
        elif h2 > 0:
            lab = 'CONVEX'
        elif h2 < 0:
            # h'' < 0 on the cell; h' < 0 there only if the cell belongs to the
            # initial concave block [0, .] (h'(0) = 0 for every width,
            # Proposition H): the assembly enforces the position (Lemma U)
            lab = 'CONCAVE'
        else:
            lab = 'OPEN'
        lab2 = assembly_label(rec, lab)
        if lab2 != lab:
            rec['why'] = 'label %s not re-derived from the rounded record (FAILED.md W20)' % lab
            lab = lab2
        if lab == 'CONVEX':
            # d kappa/d E_z along the branch on the fold cell (envelope theorem:
            # equals d kappa_F/d E_z at the fold): value Jacobians over K x cell x box
            B1, Rd1, Rz1 = CE.value_jacobian(dcm, *Kb, rd, ZERO, ZERO, ZERO, steps=STEPS, order=ORDER, with_ez=True)
            hz = (-B1.solve(Rz1))[2, 0]
            rec['hz_box'] = [hz.lower().str(12, radius=False), hz.upper().str(12, radius=False)]
        rec.update(status=lab, test='second-order', sec=round(time.time() - t0, 1))
        return rec
    except ArithmeticError as ex:
        rec.update(status='OPEN', why=str(ex)[:120], sec=round(time.time() - t0, 1))
        return rec


def assembly_label(rec, lab):
    """The label as the exact assembly (wassemble.py) re-derives it from the
    outward-rounded record (centre slope and curvature balls printed with
    3-digit radii).  The Arb label above uses the unrounded radii and can be
    slightly stronger; a cell whose gain enclosure meets the slab is used by the
    assembly and must carry a label it accepts, otherwise it is OPEN and halved
    (FAILED.md W20).  Cells whose gains miss the slab keep their label: the
    assembly does not use it, so ledgers that pass the assembly are unchanged."""
    if lab not in ('DEC', 'INC', 'CONVEX', 'CONCAVE'):
        return lab
    import wassemble as W
    slo, shi, G, _le, _re, h2lo, h2hi = W.chart_slope(rec)
    k_lo, k_top = C.SLAB_FULL
    if G[1] < k_lo or G[0] > k_top:
        return lab
    ok = {'DEC': shi < 0, 'INC': slo > 0, 'CONVEX': h2lo > 0, 'CONCAVE': h2hi < 0}[lab]
    return lab if ok else 'OPEN'


def run(cells, results, procs):
    """Run the cells (resuming from the results file); OPEN cells are halved."""
    done = {}
    if os.path.exists(results):
        for line in open(results):
            d = json.loads(line)
            lab = assembly_label(d, d['status'])
            if lab != d['status']:          # records written before the check (FAILED.md W20)
                d = dict(d, status=lab, why='label %s not re-derived from the rounded record (FAILED.md W20)' % d['status'])
            done[(d['d0'], d['d1'])] = d
    todo, leaves = cells, []
    while todo:
        new = [t for t in todo if (t['d0'], t['d1']) not in done]
        if new:
            print('running', len(new), 'cells', flush=True)
            with Pool(procs) as pool, open(results, 'a') as f:
                for rec in pool.imap_unordered(cell, new, chunksize=1):
                    f.write(json.dumps(rec) + '\n')
                    f.flush()
                    done[(rec['d0'], rec['d1'])] = rec
                    print(rec['status'], rec['d0'], rec['d1'], rec.get('h1_cell_bounds'), rec.get('h2_cell_bounds'),
                          rec.get('why'), rec['sec'], flush=True)
        nxt = []
        for t in todo:
            rec = done[(t['d0'], t['d1'])]
            a, b = Fr(rec['d0']), Fr(rec['d1'])
            if rec['status'] == 'OPEN' and b - a > Fr(1, 10**8):
                m = (a + b) / 2
                nxt += [dict(d0=str(a), d1=str(m)), dict(d0=str(m), d1=str(b))]
            else:
                leaves.append(rec)
        todo = nxt
    leaves.sort(key=lambda r: Fr(r['d0']))
    return leaves


# Over a width box the physical C^2 cells next to the chart top do not resolve
# (their integrator carries the widths as untracked balls; FAILED.md W4, W7),
# so the chart is continued by CHART_EXT (2/100; 27/1000 for B10; 58/1000 for B11, B12) in delta
# beyond D_TOP: it covers p_y - y <= D_EXT and the physical ledger ends at
# Y_STAR_W = Y_STAR - CHART_EXT
# (wslab.py).  The c-bounds there are the order fences (blowup_ext.fence_c),
# and the Cauchy bounds of c2eps.wbounds hold for |delta| <= 0.12.
from wslab import D_TOP, D_EXT, Y_STAR_W
# Boxes whose chart grid starts with the Hopf cell [0, 1/(2*10^5)] instead of
# [0, 1/10^5].  Toward E_B the curvature h''(0) (proportional to l1) shrinks, and
# the upper bound of h'' on the cell [0, 1/10^5] rose from -0.00437 (B18) to
# -0.00037 (B21); over B21 the half cell [0, 1/(2*10^5)] gives
# h'' in [-0.00929, -0.00537] (box_B21/logs/hopf_cell_halving_test.json), the
# Krawczyk box on the full cell being about fifty times wider in the gain.
HOPF_SPLIT = {'B22', 'B23', 'B24', 'B25'}

FOLD_BLOCK = {'B2': (Fr(300, 10**4), Fr(390, 10**4)),
              'B3': (Fr(270, 10**4), Fr(360, 10**4)),    # delta_F ~ (1.12 (E_B - E_z))^(1/2) in [0.030, 0.033]
              'B4': (Fr(240, 10**4), Fr(330, 10**4)),    # delta_F in about [0.027, 0.030]
              'B5': (Fr(325, 10**4), Fr(435, 10**4)),    # delta_F in about [0.0347, 0.0421]
              'B8': (Fr(315, 10**4), Fr(430, 10**4)),    # delta_F in about [0.0347, 0.0392]
              'B9': (Fr(365, 10**4), Fr(460, 10**4)),    # delta_F in about [0.0392, 0.0421]
              'B10': (Fr(395, 10**4), Fr(485, 10**4)),   # delta_F in about [0.0421, 0.0448]
              'B11': (Fr(420, 10**4), Fr(505, 10**4)),   # delta_F in about [0.0448, 0.0474]
              'B12': (Fr(445, 10**4), Fr(510, 10**4)),   # delta_F in about [0.0474, 0.0487]
              'B13': (Fr(205, 10**4), Fr(290, 10**4)),   # delta_F in about [0.0234, 0.0261]
              'B14': (Fr(185, 10**4), Fr(265, 10**4)),   # delta_F in about [0.0210, 0.0234]
              'B15': (Fr(165, 10**4), Fr(240, 10**4)),   # delta_F in about [0.0189, 0.0210]
              'B16': (Fr(150, 10**4), Fr(220, 10**4)),   # delta_F in about [0.0179, 0.0197]
              'B17': (Fr(135, 10**4), Fr(205, 10**4)),   # delta_F in about [0.0161, 0.0177]
              'B18': (Fr(120, 10**4), Fr(190, 10**4)),   # delta_F in about [0.0148, 0.0163]
              'B19': (Fr(105, 10**4), Fr(175, 10**4)),   # delta_F in about [0.0137, 0.0148]; certified [0.0124, 0.0147]
              'B20': (Fr(90, 10**4), Fr(160, 10**4)),    # delta_F in about [0.0112, 0.0135] (B19 scaled); certified [0.0111, 0.0136]
              'B21': (Fr(80, 10**4), Fr(150, 10**4)),    # delta_F in about [0.0103, 0.0123] (B20 scaled)
              'B22': (Fr(75, 10**4), Fr(140, 10**4)),    # delta_F in about [0.0098, 0.0114] (B20 scaled); certified [0.0101, 0.0110]
              'B23': (Fr(70, 10**4), Fr(125, 10**4)),    # delta_F ~ 0.981 (E_B - E_z)^(1/2) in about [0.0094, 0.0101] (B22 scaled)
              'B24': (Fr(64, 10**4), Fr(116, 10**4)),    # delta_F in about [0.0087, 0.0094]
              'B25': (Fr(58, 10**4), Fr(108, 10**4))}    # delta_F in about [0.0080, 0.0087]
assert Y_STAR_W == Fr(8) + Fr(1, 10**13) - D_EXT


def initial_cells(top=D_EXT):
    """Cell grid: the hopf/chain.py grid on [0, 25/1000 + 1e-13] (same cells as
    the S2 ledger at E = 43/100), then width 1/2000 up to D_TOP, with a refined
    block of width 1/8000 on [343/10^4, 349/10^4] around the fold scales of the
    box, then width 1/2000 from D_TOP to top = D_EXT (40 cells).  Over B2 (E_z range ten
    times wider) the slope enclosure near the fold is ten times wider, so the
    refined block is [300/10^4, 390/10^4], where h'' > 0 (CONVEX labels)."""
    out, d = [], Fr(0)
    w = Fr(1, 10**5)
    lo = Fr(25, 1000) + Fr(1, 10**13)
    while d < lo:                                   # hopf/chain.py initial_cells
        nxt = min(lo, d + w)
        out.append(dict(d0=str(d), d1=str(nxt)))
        d = nxt
        cap = Fr(1, 1000) if d < Fr(42659, 10**7) else Fr(1, 2000)
        w = min(cap, max(w, d / 4), Fr(0.8 * (2.9e-4 * float(d)) ** 0.5).limit_denominator(10**7))
        w = Fr(int(w * 10**7), 10**7)
    fold = FOLD_BLOCK.get(C.TAG, (Fr(343, 10**4), Fr(349, 10**4)))
    while d < D_TOP:
        if fold[0] <= d < fold[1]:
            nxt = min(d + Fr(1, 8000), fold[1])
        else:
            nxt = min(d + Fr(1, 2000), D_TOP, fold[0] if d < fold[0] else D_TOP)
        out.append(dict(d0=str(d), d1=str(nxt)))
        d = nxt
    while d < top:
        nxt = min(d + Fr(1, 2000), top)
        out.append(dict(d0=str(d), d1=str(nxt)))
        d = nxt
    if C.TAG in HOPF_SPLIT:
        # first cell [0, 1/10^5] replaced by its two halves (HOPF_SPLIT)
        a, b = Fr(out[0]['d0']), Fr(out[0]['d1'])
        out[:1] = [dict(d0=str(a), d1=str((a + b) / 2)), dict(d0=str((a + b) / 2), d1=str(b))]
    if C.TAG in PRESPLIT:
        out = presplit(out, PRESPLIT[C.TAG])
    return out


# Boxes whose initial grid is refined on given delta intervals (FAILED.md W24: the
# fold block above acts only beyond 25/1000 + 1e-13).  Each entry (a, b, n): every
# cell meeting [a, b] is cut at a and b, and each piece inside [a, b] is divided
# into n equal parts, as n = 2^k halvings of OPEN cells would divide it.  The
# grids of B1-B23 are unchanged.  B24: the leaf widths of the B23 chart, with
# the fold zone moved down by 7/10^4 (delta_F ~ 0.981 (E_B - E_z)^(1/2)).
PRESPLIT = {'B24': [(Fr(7266, 10**7), Fr(22171, 10**7), 2), (Fr(22171, 10**7), Fr(42659, 10**7), 4),
                    (Fr(42659, 10**7), Fr(72659, 10**7), 2), (Fr(72659, 10**7), Fr(82659, 10**7), 4),
                    (Fr(82659, 10**7), Fr(102659, 10**7), 8), (Fr(102659, 10**7), Fr(112659, 10**7), 4),
                    (Fr(112659, 10**7), Fr(137659, 10**7), 2)],
            # B25: the leaf widths of the B24 chart (first two halving rounds) with the
            # fold zone moved down by a further 5/10^4
            'B25': [(Fr(5813, 10**7), Fr(7266, 10**7), 2),
                    (Fr(7266, 10**7), Fr(22171, 10**7), 2), (Fr(22171, 10**7), Fr(42659, 10**7), 4),
                    (Fr(42659, 10**7), Fr(62659, 10**7), 2), (Fr(62659, 10**7), Fr(77659, 10**7), 4),
                    (Fr(77659, 10**7), Fr(92659, 10**7), 16), (Fr(92659, 10**7), Fr(97659, 10**7), 8),
                    (Fr(97659, 10**7), Fr(107659, 10**7), 4), (Fr(107659, 10**7), Fr(132659, 10**7), 2)]}


def presplit(cells, blocks):
    out = []
    for c in cells:
        pieces = [(Fr(c['d0']), Fr(c['d1']))]
        for a, b, k in blocks:
            nxt = []
            for u, v in pieces:
                cuts = sorted({u, v} | {x for x in (a, b) if u < x < v})
                for p, q in zip(cuts, cuts[1:]):
                    if a <= p and q <= b:
                        nxt += [(p + (q - p) * i / k, p + (q - p) * (i + 1) / k) for i in range(k)]
                    else:
                        nxt.append((p, q))
            pieces = nxt
        out += [dict(d0=str(p), d1=str(q)) for p, q in pieces]
    for u, v in zip(out, out[1:]):
        assert u['d1'] == v['d0']
    assert out[0]['d0'] == cells[0]['d0'] and out[-1]['d1'] == cells[-1]['d1']
    return out


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'run'
    if mode == 'test':
        rec = cell(dict(d0=sys.argv[2], d1=sys.argv[3]))
        rec.pop('return', None)
        print(json.dumps(rec, indent=1))
    else:
        res = os.path.join(C.OUT, 'chart_results.jsonl')
        leaves = run(initial_cells(), res, int(os.environ.get('PROCS', '4')))
        json.dump(dict(box=C.describe(), top=str(D_EXT), leaves=leaves),
                  open(os.path.join(C.OUT, 'chart_ledger.json'), 'w'))
        from collections import Counter
        print(Counter(r['status'] for r in leaves))
        if any(r['status'] == 'OPEN' for r in leaves):
            raise SystemExit(1)      # stops run_box.sh (FAILED.md W14)
