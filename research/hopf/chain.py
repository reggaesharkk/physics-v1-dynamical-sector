"""Blow-up chart cells on the near-equilibrium ray for every gain in S2.

Chart: lower-ray point (1/2, p_y - delta, 1 + delta c) <-> xi = (0, -1, c) at
scale delta.  A periodic orbit of gain e crossing the ray there is a zero of
the shooting residual R(delta; c, T, e) of c2eps.py with T its period
(= first-return time, by the section lemma).

For a cell [d0, d1] (d0 >= 0):
  1. c-range: zone P- cone (S2 ledger) for d1 <= 447/50000, order fences
     (Lemma F, gain ball S2) beyond.  Valid for every attractor point, all e in S2.
  2. One validated first return (rr4, Chart4 with the delta ball, gain ball S2)
     over {xi = (0, -1, c)}: if P_2 misses -1 the cell is EXCLUDED; otherwise
     c is thinned by P_3 and the first-return time window tau is recorded.
  3. Box U = (c-range, T-range, e-range) with c-range and T-range containing
     the thinned range and tau, e-range containing S2 and the predicted gain
     range over the cell; interval Krawczyk for R(delta; .) uniformly in
     delta in the cell, iterated on K cap U.  K(U) in int U: for every delta
     in the cell exactly one zero in U (UNIQUE); K cap U empty: none (EXCLUDED).
  4. For UNIQUE cells, the branch slope: h'(delta_c) from value Jacobians at
     the cell centre over K, and h'' on the cell from the eps-jet values
     (u'' = -B^{-1} D^2R[dv, dv], dv = (1, u')); DEC if
     h'(delta_c) + [-r, r] sup h'' < 0, CONCAVE0 (cell starting at 0) if
     sup h'' < 0.
  5. Endpoint enclosures K_left, K_right for gluing neighbouring cells.
Every number recorded is an outward-rounded decimal string of an Arb ball.
"""
import s2config as C
C.use_s2_cone()
import json, os, sys, time
from fractions import Fraction as Fr
from multiprocessing import Pool
import rr4
import blowup_p as BP
import blowup_ext as BX
from flint import arb, arb_mat
import c2eps as CE
from predictor import solve, U0, return_time

F2a = lambda q: arb(q.numerator) / arb(q.denominator)
SX = C.SX
GAIN = SX.S
I3 = arb_mat([[int(i == j) for j in range(3)] for i in range(3)])
STEPS, ORDER = 800, 10
# chain_ext.py sets EARLY_INFLATE: the plain iteration is stopped after four steps
# and the epsilon-inflation steps follow at once (F9); chain.py keeps the original
# eight steps, so its records replay unchanged
EARLY_INFLATE = False


def s(x, n=20):
    return x.str(n, radius=True)


def ball(lo, hi):
    return arb(lo).union(arb(hi))


def c_bounds(d0, d1):
    return BX.c_bounds(d0, d1)


def first_return_piece(d0, d1, clo, chi, T):
    """Validated first return of {(0, -1, c) : c in [clo, chi]} x S2 at the
    scales delta in [d0, d1]: returns (Py, Pz, tau, steps).  For d0 > 0 the
    scale is a tracked state (rr4.Chart5, mean-value column); for d0 = 0 it is
    a ball parameter (rr4.Chart4), as in slab/blowup_p.py."""
    cm, hc = (clo + chi) / 2, (chi - clo) / 2
    if d0 == 0:
        ch = rr4.Chart4(+1, F2a(d0).union(F2a(d1)))
        c0 = [arb(0), arb(-1), F2a(cm).mid(), SX.EM]
        M0 = arb_mat([[0, 0], [0, 0], [F2a(hc) + F2a(cm).rad(), 0], [0, arb(SX.G_HALF)]])
    else:
        ch = rr4.Chart5(+1)
        dm, hd = (d0 + d1) / 2, (d1 - d0) / 2
        c0 = [arb(0), arb(-1), F2a(cm).mid(), SX.EM, F2a(dm).mid()]
        M0 = arb_mat([[0, 0, 0], [0, 0, 0], [F2a(hc) + F2a(cm).rad(), 0, 0],
                      [0, arb(SX.G_HALF), 0], [0, 0, F2a(hd) + F2a(dm).rad()]])
    steps = 800
    retimed = False
    while True:
        try:
            out = rr4.first_return4(ch, c0, M0, [arb(0)] * len(c0), arb(T), steps, order=12)
            return out['img'][1, 0], out['img'][2, 0], out['tau'], steps
        except ArithmeticError as ex:
            if any(r in str(ex) for r in ('step too large', 'tube', 'domain', 'tangency')) and steps < 6400:
                steps *= 2
                continue
            if any(r in str(ex) for r in ('return window', 'return speed', 'return tube')) and not retimed:
                # integration horizon from the floating-point return time of the
                # piece centre (no proof weight; the validated return checks it)
                T = round(return_time(float((d0 + d1) / 2), float(cm), float(SX.EM)), 6)
                retimed = True
                continue
            raise


def first_return_window(d0, d1, clo, chi, T, piece=Fr(4, 1000), depth=0):
    """Fixed points of the first return with e in S2, delta in [d0, d1], c in
    [clo, chi]: thinned c-range and first-return-time window (union over
    pieces of width <= piece; a piece whose P_2 misses -1 or whose thinned
    range is empty contains none)."""
    n = max(1, int(-(-(chi - clo) // piece)))
    hist, keep = [], []
    for i in range(n):
        a, b = clo + (chi - clo) * i / n, clo + (chi - clo) * (i + 1) / n
        for k in range(6):
            try:
                Py, Pz, tau, steps = first_return_piece(d0, d1, a, b, T)
            except ArithmeticError as ex:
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
    """One Krawczyk step on the delta-cell dc +- rd and box U = [c, T, e]."""
    uc = [x.mid() for x in U]
    R0 = CE.first_order_box(dc, *uc, arb(0), arb(0), arb(0), arb(0), steps=STEPS, order=ORDER)['R0']
    B, Rd = CE.value_jacobian(dc, *U, rd, arb(0), arb(0), arb(0), steps=STEPS, order=ORDER)
    Cm = arb_mat([[B[i, j].mid() for j in range(3)] for i in range(3)]).inv()
    dU = arb_mat([[U[i] - uc[i]] for i in range(3)])
    base = CE.col(uc) - Cm * R0 + (I3 - Cm * B) * dU
    K = base - (Cm * Rd) * arb_mat([[arb(0, rd.upper())]])
    Ke = [base - (Cm * Rd) * arb_mat([[e - dc]]) for e in ends]
    return K, Ke, B, Rd


def centre_box(dcm, Kb, iters=3):
    """Krawczyk at the single scale dcm, started from the cell box Kb, which contains
    the zero at dcm.  Returns a box containing it (intersections keep validity)."""
    U = list(Kb)
    for _ in range(iters):
        K, _, _, _ = krawczyk(dcm, arb(0), U, [])
        new = []
        for i in range(3):
            lo, hi = max(K[i, 0].lower(), U[i].lower()), min(K[i, 0].upper(), U[i].upper())
            if lo > hi:
                raise ArithmeticError('centre solve: empty intersection')
            new.append(ball(lo, hi))
        if all(new[i].rad() > 0.5 * U[i].rad() for i in range(3)):
            U = new
            break
        U = new
    return U


def cell(task):
    d0, d1 = Fr(task['d0']), Fr(task['d1'])
    t0 = time.time()
    rec = dict(d0=str(d0), d1=str(d1))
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
        # float predictor (no proof weight) for the e- and T-ranges along the branch
        pr = [solve(float(x), U0) for x in (d0, d1)]
        ce = 4e-7 + 1e-3 * float(d1 - d0)
        Uc = ball(F2a(clo).lower(), F2a(chi).upper()).union(arb(min(p[0] for p in pr) - 1e-5)).union(arb(max(p[0] for p in pr) + 1e-5))
        UT = tau.union(arb(min(p[1] for p in pr) - 1e-4)).union(arb(max(p[1] for p in pr) + 1e-4))
        Ue = GAIN.union(arb(min(p[2] for p in pr) - ce)).union(arb(max(p[2] for p in pr) + ce))
        U = [Uc, UT, Ue]
        assert Uc.lower() <= F2a(clo).lower() and F2a(chi).upper() <= Uc.upper()
        assert UT.lower() <= tau.lower() and tau.upper() <= UT.upper()
        assert Ue.lower() <= GAIN.lower() and GAIN.upper() <= Ue.upper()
        rec['U0'] = [s(x, 16) for x in U]
        it = []
        status = None
        for k in range(8):
            K, Ke, B, Rd = krawczyk(dcm, rd, U, ends)
            inside = [K[i, 0].lower() > U[i].lower() and K[i, 0].upper() < U[i].upper() for i in range(3)]
            it.append(dict(K=[s(K[i, 0], 16) for i in range(3)], U=[s(x, 16) for x in U], inside=inside))
            if all(inside):
                status = 'UNIQUE'
                break
            new = []
            for i in range(3):
                lo, hi = max(K[i, 0].lower(), U[i].lower()), min(K[i, 0].upper(), U[i].upper())
                if lo > hi:
                    status = 'EXCLUDED'
                    break
                new.append(ball(lo, hi))
            if status:
                break
            if EARLY_INFLATE and k >= 3:
                break
            if k >= 2 and inside[0] and inside[1] and not inside[2]:
                # all zeros of U lie in K: the e-range may be replaced by K_e itself
                new[2] = K[2, 0] + arb(0, (K[2, 0].rad() / 10).upper())
            U = new
        if status is None:
            # epsilon-inflation (FAILED.md F9): the iteration above can stagnate with
            # K = U on some rows, so strict inclusion is never reached.  Every zero in
            # the current U lies in K; the box K inflated by 10% of its radius in every
            # row therefore still contains all zeros of U0, and K(U) in int U on it
            # certifies uniqueness.  Only reached when the iteration above failed.
            for k in range(4):
                U = [K[i, 0] + arb(0, (K[i, 0].rad() / 10 + 1e-15).upper()) for i in range(3)]
                K, Ke, B, Rd = krawczyk(dcm, rd, U, ends)
                inside = [K[i, 0].lower() > U[i].lower() and K[i, 0].upper() < U[i].upper() for i in range(3)]
                it.append(dict(K=[s(K[i, 0], 16) for i in range(3)], U=[s(x, 16) for x in U], inside=inside,
                               inflated=True))
                if all(inside):
                    status = 'UNIQUE'
                    break
                if any(K[i, 0].upper() < U[i].lower() or K[i, 0].lower() > U[i].upper() for i in range(3)):
                    status = 'EXCLUDED'
                    break
        rec['krawczyk'] = it
        if status != 'UNIQUE':
            rec.update(status=status or 'OPEN', why=None if status else 'krawczyk', sec=round(time.time() - t0, 1))
            return rec
        Kb = [K[i, 0] for i in range(3)]
        rec['K'] = [s(x, 20) for x in Kb]
        rec['U'] = [s(x, 20) for x in U]
        rec['K_ends'] = [[s(Ke[j][i, 0], 20) for i in range(3)] for j in range(2)]
        rec['detB'] = s(B.det(), 10)
        # slope at the centre: a point Krawczyk solve at delta = dcm inside K (the zero at
        # dcm lies in K), then value Jacobians over {dcm} x Kc
        Kc = centre_box(dcm, Kb)
        rec['K_centre'] = [s(x, 20) for x in Kc]
        B0, R0d = CE.value_jacobian(dcm, *Kc, arb(0), arb(0), arb(0), arb(0), steps=STEPS, order=ORDER)
        up0 = -B0.solve(R0d)
        rec['u1_centre'] = [s(up0[i, 0], 12) for i in range(3)]
        # second order on the cell; dv box must contain u'(delta) for delta in the cell
        U2 = [arb(0, 1), arb(0, 100), arb(0, 1)]
        r = F2a((d1 - d0) / 2)
        for k in range(4):
            dvb = [up0[i, 0] + U2[i] * arb(0, r.upper()) for i in range(3)]
            jr = CE.jet_box(dcm, *Kb, rd, arb(0), arb(0), arb(0), *dvb, steps=STEPS, order=ORDER)
            Un = -B.solve(jr['Q2'] * 2)
            Un = [Un[i, 0] for i in range(3)]
            ok = all(Un[i].lower() > U2[i].lower() and Un[i].upper() < U2[i].upper() for i in range(3))
            if ok:
                break
            U2 = [Un[i] + arb(0, (abs(Un[i]).upper() * 0.5 + 1e-3)) for i in range(3)]
        rec['u2_cell'] = [s(x, 12) for x in Un]
        rec['u2_valid'] = ok
        h1 = up0[2, 0]
        h2 = Un[2]
        slope = h1 + h2 * arb(0, r.upper())
        rec['h1_cell'] = s(slope, 10)
        rec['h1_cell_bounds'] = [slope.lower().str(12, radius=False), slope.upper().str(12, radius=False)]
        rec['h2_cell_bounds'] = [h2.lower().str(12, radius=False), h2.upper().str(12, radius=False)]
        if not ok:
            lab = 'OPEN'
        elif d0 == 0 and h2 < 0:
            lab = 'CONCAVE0'
        elif slope < 0:
            lab = 'DEC'
        else:
            lab = 'OPEN'
        rec.update(status=lab, sec=round(time.time() - t0, 1))
        return rec
    except ArithmeticError as ex:
        rec.update(status='OPEN', why=str(ex)[:120], sec=round(time.time() - t0, 1))
        return rec


def initial_cells(top=Fr(25, 1000) + Fr(1, 10**13)):
    out, d = [], Fr(0)
    w = Fr(1, 10**5)
    while d < top:
        nxt = min(top, d + w)
        out.append(dict(d0=str(d), d1=str(nxt)))
        d = nxt
        # the second-order enclosure of h'' widens about linearly with the cell width
        # (|h''|-wrapping ~ 450 w), so the mean-value test h'(dc) + h''[-r, r] < 0 with
        # |h'(dc)| ~ 0.0655 d needs w^2 << 3e-4 d: w = min(10^-3, d/4, 0.8 sqrt(2.9e-4 d))
        # beyond delta = 42659/10^7 the gain row of the Krawczyk operator does not
        # contract on cells of width 10^-3 (FAILED.md F6): cap 5*10^-4 there
        cap = Fr(1, 1000) if d < Fr(42659, 10**7) else Fr(1, 2000)
        w = min(cap, max(w, d / 4), Fr(0.8 * (2.9e-4 * float(d)) ** 0.5).limit_denominator(10**7))
        w = Fr(int(w * 10**7), 10**7)
    return out


def run(cells, results, procs):
    done = {}
    if os.path.exists(results):
        for line in open(results):
            d = json.loads(line)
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
                    print(rec['status'], rec['d0'], rec['d1'], rec.get('h1_cell'), rec.get('why'), rec['sec'], flush=True)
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


if __name__ == '__main__':
    top = Fr(sys.argv[1]) if len(sys.argv) > 1 else Fr(25, 1000) + Fr(1, 10**13)
    res = os.path.join(C.HERE, 'chain_results.jsonl')
    leaves = run(initial_cells(top), res, int(os.environ.get('PROCS', '4')))
    json.dump(dict(gain=[str(C.B), str(C.E_TOP)], top=str(top), leaves=leaves),
              open(os.path.join(C.HERE, 'chain_ledger.json'), 'w'))
    from collections import Counter
    print(Counter(r['status'] for r in leaves))
