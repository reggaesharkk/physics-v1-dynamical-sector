"""Exclusion of first-return fixed points on cone-localised cells of x = 1/2.

Every nonconstant periodic orbit lies in the global attractor A and meets the
lower ray {x = 1/2, y < p_y, z > 1} exactly once (section-count.md), so it gives a
fixed point of the first upward return P on the ray.  For a y-cell [y0, y1] the
cone lemma (cone.py) confines points of A to  b_lo <= z - zline(y) <= b_hi,
zline(y) = zm + k (y - ym).  B is the parallelogram over the cell with these
strip bounds; every fixed point of P with y in the cell lies in B.

  L-test : with l a fixed row vector, l.(P(q) - q) is enclosed by the mean-value
           form  l.(P(c) - c) + l.((DP(B) - I) M0) [-1,1]^2 + l.(DP(B) - I) r0.
           If the enclosure excludes 0, B contains no fixed point.
  thinning: every fixed point in B lies in P(B); intersecting the strip range of
           B with the strip range of the enclosure of P(B) gives a thinner B'
           containing all fixed points of B.  A disjoint range excludes B.
All arithmetic is arb ball arithmetic (python-flint) at 160 bits; cell data are
exact rationals."""
import json, os, sys, time
from fractions import Fraction as Fr
import numpy as np
from multiprocessing import Pool
from rigorous_return import *
from references import CYCLES, GAIN, CH
import cone
from numtrace import ret

PIECE = cone.PIECE
ORDER = 12         # Taylor order of the cell integrations (remainder enclosed rigorously)
F2a = cone.F2a


def load_cone(path='cone_results.jsonl'):
    pieces = {}
    for line in open(path):
        d = json.loads(line)
        need(d['status'] == 'PASS', 'cone piece not certified', d['zone'], d['bound'], d['j'])
        pieces.setdefault((d['zone'], d['bound']), {})[d['j']] = d
    plan = {}
    for z in cone.zones():
        for p in cone.plan(z):
            plan[(z, p['bound'], p['j'])] = p
    out = {}
    for (zone, bound, j), p in plan.items():
        got = pieces.get((zone, bound), {}).get(j)
        need(got is not None, 'missing cone piece', zone, bound, j)
        for key in ('m', 'zeta0', 's0', 's1', 'sgn', 'ref'):
            need(got[key] == p[key], 'cone piece differs from plan', zone, bound, j, key)
    for (zone, bound), ps in pieces.items():
        n = max(ps) + 1
        need(sorted(ps) == list(range(n)), 'cone gap', zone, bound)
        knots = [Fr(0)]
        for j in range(n):
            q = ps[j]
            need(Fr(q['zeta0']) == knots[-1] and Fr(q['s0']) == j * PIECE, 'zeta chain', zone, bound, j)
            knots.append(knots[-1] + q['sgn'] * Fr(q['m']) * PIECE)
        out[(zone, bound)] = knots          # zeta at s = j*PIECE, j = 0..n
    return out


EXTRA_ZONES, EXTRA_SLOPE = {}, {}      # filled by exclusion_outer.py


def zone_info(zone):
    return EXTRA_ZONES[zone] if zone in EXTRA_ZONES else cone.zones()[zone]


def slope(zone, y):
    return EXTRA_SLOPE[zone](y) if zone in EXTRA_SLOPE else cone.slope_model(y)


def zeta_at(knots, s):
    j = int(s // PIECE)
    need(0 <= s <= (len(knots) - 1) * PIECE, 'outside cone range')
    if j == len(knots) - 1:
        return knots[-1]
    f = (s - j * PIECE) / PIECE
    return knots[j] + f * (knots[j + 1] - knots[j])


def ref_data(ref):
    """Reference point (yr, zr) and radii (ry, rz) of the box containing it."""
    if ref == 'equilibrium':
        return Fr(8), Fr(1), Fr(1, 10**14), Fr(0)      # 8 <= p_y <= 8 + 1e-14
    c = CYCLES[ref]
    ry, rz = (Fr(x) for x in cone.HULL[ref])
    return Fr(c['y']), Fr(c['z']), ry, rz


LIP = Fr(1, 2)      # |zeta'| = |m| < 1/2 for every piece (checked in strip())


def strip(cone_data, zone, y0, y1, k):
    """Exact rational (ym, zm, bmin, bmax): every point of A with y in [y0,y1]
    satisfies bmin <= z - zm - k (y - ym) <= bmax."""
    ref, sgn, tmax = zone_info(zone)
    yr, zr, ry, rz = ref_data(ref)
    up, lo = cone_data[(zone, 'upper')], cone_data[(zone, 'lower')]
    for kn in (up, lo):
        for a, b in zip(kn, kn[1:]):
            need(abs(b - a) < LIP * PIECE, 'lipschitz')
    s0, s1 = sorted((sgn * (y0 - yr), sgn * (y1 - yr)))
    # the true reference is within ry of yr: shrink the admissible s range
    need(s0 - ry > 0 and s1 + ry <= tmax, 'cell outside zone', zone)
    ym = (y0 + y1) / 2
    sm = sgn * (ym - yr)
    zm = zr + (zeta_at(up, sm) + zeta_at(lo, sm)) / 2
    ss = {s0, s1}
    for j in range(int(s0 // PIECE) + 1, int(s1 // PIECE) + 1):
        ss.add(j * PIECE)
    ss = [s for s in ss if s0 <= s <= s1]
    bmax = max(zr + zeta_at(up, s) - zm - k * (yr + sgn * s - ym) for s in ss)
    bmin = min(zr + zeta_at(lo, s) - zm - k * (yr + sgn * s - ym) for s in ss)
    # true curve: z = zr' + zeta(s'), |zr'-zr| <= rz, |s'-s| <= ry
    pad = rz + LIP * ry
    return ym, zm, bmin - pad, bmax + pad


def dec(x, n=12):
    return Fr(int(round(x * 10**n)), 10**n)


def lrow(DPn):
    w, V = np.linalg.eig(DPn)
    w, V = w.real, V.real
    i = int(np.argmax(np.abs(w)))
    l = np.linalg.inv(V)[i]
    l = l / np.max(np.abs(l))
    return [dec(l[0]), dec(l[1])]


def lower_fr(x):
    return Fr(x.lower().str(40, radius=False).replace(' ', '')) - Fr(1, 10**35)


def upper_fr(x):
    return Fr(x.upper().str(40, radius=False).replace(' ', '')) + Fr(1, 10**35)


def test_cell(cell, rounds=2):
    t0 = time.time()
    zone = cell['zone']
    y0, y1 = Fr(cell['y0']), Fr(cell['y1'])
    ymf = float((y0 + y1) / 2)
    k = dec(slope(zone, ymf), 9)
    ym, zm, bmin, bmax = strip(CONE, zone, y0, y1, k)
    hw = (y1 - y0) / 2
    yn, zn, T, DPn = ret(ymf, float(zm + (bmin + bmax) / 2))
    l = lrow(DPn)
    la = [F2a(l[0]), F2a(l[1])]
    rec = dict(cell, k=str(k), l=[str(t) for t in l], T=T)
    hist = []
    for _ in range(rounds):
        bm, bh = (bmin + bmax) / 2, (bmax - bmin) / 2
        cy = F2a(ym) - PY
        cz = F2a(zm + bm) - 1
        c0 = [arb(0), cy.mid(), cz.mid()]
        r0 = [arb(0), arb(0, cy.rad()), arb(0, cz.rad())]
        M0 = arb_mat([[0, 0], [F2a(hw), 0], [F2a(k * hw), F2a(bh)]])
        try:
            out = first_return(CH, c0, M0, r0, arb(T), 320, order=ORDER)
        except ArithmeticError as ex:
            hist.append(dict(b=[str(bmin), str(bmax)], error=str(ex)[:60]))
            rec.update(status='FAIL', hist=hist, sec=round(time.time() - t0, 2))
            return rec
        DP, Pc = out['DP'], out['Pc']
        DM = DP * M0
        Dr = DP * col(r0)
        U = arb(0, 1)
        # l.(P(q) - q)
        G = la[0] * (Pc[1, 0] - c0[1]) + la[1] * (Pc[2, 0] - c0[2])
        for j in range(2):
            G += (la[0] * (DM[1, j] - M0[1, j]) + la[1] * (DM[2, j] - M0[2, j])) * U
        G += la[0] * (Dr[1, 0] - r0[1]) + la[1] * (Dr[2, 0] - r0[2])
        hist.append(dict(b=[str(bmin), str(bmax)], Gmid=G.mid().str(8, radius=False), Grad=G.rad().str(3, radius=False)))
        if not G.contains(0):
            rec.update(status='EXCLUDED', test='L', sign=1 if G > 0 else -1, hist=hist,
                       sec=round(time.time() - t0, 2))
            return rec
        # strip coordinate of P(B), relative to zline:  b = (z - 1 - cz_line) - k (y - cy_line)
        Kk = F2a(k)
        bimg = (Pc[2, 0] - (F2a(zm) - 1)) - Kk * (Pc[1, 0] - cy)
        for j in range(2):
            bimg += (DM[2, j] - Kk * DM[1, j]) * U
        bimg += Dr[2, 0] - Kk * Dr[1, 0]
        nlo, nhi = max(bmin, lower_fr(bimg)), min(bmax, upper_fr(bimg))
        if nlo > nhi:
            rec.update(status='EXCLUDED', test='C0', hist=hist, sec=round(time.time() - t0, 2))
            return rec
        if nhi - nlo > Fr(95, 100) * (bmax - bmin):
            break
        # thinning cannot rescue a cell whose enclosure is far from excluding 0
        if G.rad() > 10 * abs(G.mid()):
            break
        bmin, bmax = nlo, nhi
    rec.update(status='OPEN', hist=hist, sec=round(time.time() - t0, 2))
    return rec


CONE = None


def init(path='cone_results.jsonl'):
    global CONE
    CONE = load_cone(path)


# ------------------------------------------------------------ cycle cells
INNER = {}


def inner_image(name):
    """Recompute the inner Krawczyk certificate (box ru=3e-9, rs=1e-13); its image
    K lies in the box, so the unique fixed point (the cycle point) lies in K.
    Check that K lies inside the axis hull HULL used by the comparison pieces."""
    if name not in INNER:
        from references import certify_cycle, frame_mats
        r = certify_cycle(name, ru='3e-9', rs='1e-13')
        a, b = (arb(t) for t in r['krawczyk'])
        ka, kb = abs(a).upper(), abs(b).upper()
        u, s, Bm, Bi = frame_mats(CYCLES[name])
        hy, hz = (arb(t) for t in cone.HULL[name])
        need(abs(u[0]) * ka + abs(s[0]) * kb < hy and abs(u[1]) * ka + abs(s[1]) * kb < hz, 'hull', name)
        INNER[name] = (ka, kb, r)
    return INNER[name]


def krawczyk_cell(name, zone, w):
    """Every point of A with 0 < sgn (y - y_c*) <= w lies in the certified
    Krawczyk parallelogram of the cycle (ru = 1e-8, rs = 1e-10), whose only fixed
    point is the cycle point itself.  y_c* is the true crossing; the reference
    lies in the inner image K (frame coordinates |alpha| <= ka, |beta| <= kb)."""
    from references import frame_mats
    c = CYCLES[name]
    u, s, Bm, Bi = frame_mats(c)
    ref, sgn, tmax = zone_info(zone)
    need(ref == name, 'zone/cycle mismatch')
    ka, kb, _ = inner_image(name)
    up, lo = CONE[(zone, 'upper')][1] / PIECE, CONE[(zone, 'lower')][1] / PIECE   # zeta/s on piece 0
    ry = Fr(cone.HULL[name][0])
    need(w + ry < PIECE, 'cycle cell longer than first piece')
    S = (arb(0, 1) + 1) * F2a(w + ry) / 2                                          # s' in [0, w + ry]
    Mm = F2a(lo) + (F2a(up) - F2a(lo)) * (arb(0, 1) + 1) / 2                      # zeta/s in [lo, up]
    # q - seed = (a' - seed) + s' (sgn, m);  a' - seed = Bm (alpha, beta)
    ab = col([arb(0, 1) * ka, arb(0, 1) * kb]) + (Bi * col([arb(sgn), Mm])) * S
    ru, rs = arb(c['ru']), arb(c['rs'])
    ok = abs(ab[0, 0]) < ru and abs(ab[1, 0]) < rs
    need(ok, 'cycle cell not inside Krawczyk box', name, ab)
    return dict(zone=zone, kind='KRAWCZYK', cycle=name, w=str(w), alpha=ab[0, 0].str(5), beta=ab[1, 0].str(5),
                inner_alpha=str(ka), inner_beta=str(kb))


# ------------------------------------------------------------ equilibrium cell
LYAP_R = '3e-8'


def equilibrium_cell(delta0):
    """p_y - delta0 <= y < p_y: attractor points there are (1/2, p_y - s, 1 + zeta)
    with zeta/s in [c_lo, c_up] (zone P-, first piece) and lie in the certified
    Lyapunov ball of lyapunov_ball.py, which no periodic orbit meets."""
    import lyapunov_ball as LB
    up, lo = CONE[('P-', 'upper')][1] / PIECE, CONE[('P-', 'lower')][1] / PIECE
    need(lo < up and delta0 <= PIECE, 'equilibrium cell')
    ok, info, Q = LB.certify(LYAP_R)
    need(ok, 'Lyapunov ball')
    s0, qn = LB.ray_radius(Q, LYAP_R, lo, up)
    # [p_y - delta0, p_y) inside (p_y - s0, p_y) and 8 - delta0 >= p_y - s0 (p_y <= 8 + 1e-14)
    need(delta0 + Fr(1, 10**14) < s0, 'equilibrium cell radius')
    return dict(zone='P-', kind='LYAPUNOV', delta0=str(delta0), s0=str(s0), Qray=qn, ball=info)


# ------------------------------------------------------------ partition and driver
W_CYC = Fr(8, 10**9)          # half-width of the cycle cells
DELTA0 = Fr(1, 10**8)         # Lyapunov ball cell at p
WMAX = {'A+': Fr(3, 10**5), 'S-': Fr(3, 10**5), 'S+': Fr(5, 10**6), 'P-': Fr(5, 10**6)}
RATIO = {'A+': 8, 'S-': 24, 'S+': 24, 'P-': 200}     # initial width <= s / RATIO
MIN_W = Fr(1, 10**13)


def segments():
    """Exact zone segments [y0, y1] tiling [y_a + W, 8 - DELTA0]."""
    ya, ys = Fr(CYCLES['attracting']['y']), Fr(CYCLES['saddle']['y'])
    m1 = dec(float((ya + ys) / 2), 6)
    m2 = dec(float((ys + 8) / 2), 6)
    return [('A+', ya + W_CYC, m1), ('S-', m1, ys - W_CYC), ('S+', ys + W_CYC, m2), ('P-', m2, 8 - DELTA0)]


def initial_cells():
    cells = []
    for zone, a, b in segments():
        ref, sgn, tmax = zone_info(zone)
        yr = ref_data(ref)[0]
        # march away from the reference
        lo_end, hi_end = (a, b)
        pos = lo_end if sgn > 0 else hi_end
        stop = hi_end if sgn > 0 else lo_end
        while pos != stop:
            s = abs(pos - yr)
            w = min(s / RATIO[zone], WMAX[zone])
            w = Fr(int(w * 10**15) or 1, 10**15)
            nxt = pos + sgn * w
            if (nxt - stop) * sgn >= 0:
                nxt = stop
            y0, y1 = sorted((pos, nxt))
            cells.append(dict(zone=zone, y0=str(y0), y1=str(y1)))
            pos = nxt
    return cells


def split(cell, rec=None):
    """Split into n equal parts; n from the recorded margin (error ~ width^2):
    n = ceil(1.3 sqrt(rad/|mid|)) clamped to [2, 16].  Deterministic in the
    recorded result, so the checkpointed frontier is reproducible."""
    import math
    y0, y1 = Fr(cell['y0']), Fr(cell['y1'])
    n = 2
    if rec and rec.get('hist') and 'Gmid' in rec['hist'][-1]:
        gm, gr = abs(float(rec['hist'][-1]['Gmid'])), float(rec['hist'][-1]['Grad'])
        if gm > 0:
            n = max(2, min(16, math.ceil(1.3 * math.sqrt(gr / gm))))
    pts = [y0 + (y1 - y0) * i / n for i in range(n + 1)]
    return [dict(zone=cell['zone'], y0=str(a), y1=str(b)) for a, b in zip(pts, pts[1:])]


def key(c):
    return (c['zone'], c['y0'], c['y1'])


def worker(cell):
    try:
        return test_cell(cell, rounds=3)
    except Exception as ex:          # any failed hypothesis -> cell is split
        return dict(cell, status='FAIL', hist=[dict(error=repr(ex)[:80])])


def run(results='exclusion_results.jsonl', procs=4):
    done = {}
    if os.path.exists(results):
        for line in open(results):
            r = json.loads(line)
            done[key(r)] = r
    frontier = initial_cells()
    leaves = []
    with Pool(procs, initializer=init) as pool, open(results, 'a') as fh:
        while frontier:
            todo = [c for c in frontier if key(c) not in done]
            print('frontier', len(frontier), 'to run', len(todo), flush=True)
            for r in pool.imap_unordered(worker, todo, chunksize=1):
                done[key(r)] = r
                fh.write(json.dumps(r) + '\n')
                fh.flush()
            nxt = []
            for c in frontier:
                r = done[key(c)]
                if r['status'] == 'EXCLUDED':
                    leaves.append(r)
                elif Fr(c['y1']) - Fr(c['y0']) > 2 * MIN_W:
                    nxt.extend(split(c, r))
                else:
                    leaves.append(dict(r, status='UNRESOLVED'))
            frontier = nxt
    return leaves


def ledger(leaves):
    """Exact coverage check and machine-readable ledger."""
    ya, ys = Fr(CYCLES['attracting']['y']), Fr(CYCLES['saddle']['y'])
    entries = []
    entries.append(dict(krawczyk_cell('attracting', 'A+', W_CYC), interval=['y_a*', str(ya + W_CYC)],
                        status='CERTIFIED_CYCLE_NEIGHBOURHOOD'))
    entries.append(dict(krawczyk_cell('saddle', 'S-', W_CYC), interval=[str(ys - W_CYC), 'y_s*'],
                        status='CERTIFIED_CYCLE_NEIGHBOURHOOD'))
    entries.append(dict(krawczyk_cell('saddle', 'S+', W_CYC), interval=['y_s*', str(ys + W_CYC)],
                        status='CERTIFIED_CYCLE_NEIGHBOURHOOD'))
    entries.append(dict(equilibrium_cell(DELTA0), interval=['p_y - %s' % DELTA0, 'p_y'],
                        status='CERTIFIED_EQUILIBRIUM_NEIGHBOURHOOD'))
    summary = {}
    for zone, a, b in segments():
        zl = sorted((l for l in leaves if l['zone'] == zone), key=lambda l: Fr(l['y0']))
        need(zl and Fr(zl[0]['y0']) == a and Fr(zl[-1]['y1']) == b, 'zone ends', zone)
        for p, q in zip(zl, zl[1:]):
            need(Fr(p['y1']) == Fr(q['y0']), 'coverage gap/overlap', zone, p['y1'], q['y0'])
        st = {}
        for l in zl:
            st[l['status']] = st.get(l['status'], 0) + 1
        summary[zone] = dict(y0=str(a), y1=str(b), cells=len(zl), status=st)
    unresolved = [l for l in leaves if l['status'] != 'EXCLUDED'] + [e for e in entries if e['status'] == 'UNRESOLVED']
    return dict(entries=entries, zones=summary, unresolved=[(l['zone'], l.get('y0'), l.get('y1')) for l in unresolved],
                accepted=not unresolved)


if __name__ == '__main__':
    t0 = time.time()
    init()
    leaves = run()
    L = ledger(leaves)
    L['seconds'] = round(time.time() - t0, 1)
    L.update(W_CYC=str(W_CYC), DELTA0=str(DELTA0), gain='5292434/1000000', E='43/100')
    json.dump(dict(L, leaves=[dict(zone=l['zone'], y0=l['y0'], y1=l['y1'], status=l['status'], test=l.get('test'))
                               for l in sorted(leaves, key=lambda l: (l['zone'], Fr(l['y0'])))]),
              open('exclusion_ledger.json', 'w'), indent=1)
    print(json.dumps(dict(zones=L['zones'], unresolved=len(L['unresolved']), accepted=L['accepted'])))
    print('EXCLUSION_PASS' if L['accepted'] else 'EXCLUSION_NOT_PASS')
