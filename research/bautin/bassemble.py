"""Exact assembly of the Bautin-box ledgers (BAUTIN.md, Section 9): rational
arithmetic on the recorded enclosures, no flow is computed here.

Box BA = [2/5, 23/50] x [431041/10^6, 4312/10^4] (wconfig.BOXES['BA']),
slab kappa in [K_LO, K_TOP] = [51923059/10^7, 1622597/312500].

G  global pieces, as research/widths/wassemble.py sections 0-2: absorbing box
   bound Y_L, zone P- cone parts, exterior strips on [Y_L, Y_B] (all EXCLUDED),
   physical cells on [Y_B, Y_STAR] (no cell holds an orbit with kappa in the slab).
D  delta-chart on [0, D_TOP] (bchart_ledger.json): every leaf UNIQUE, OUTSIDE or
   EXCLUDED; U0 (exact) contains the c-window and the slab (the return-time
   window is inside U0 by the assertion of wchart.cell, re-executed by the
   complete replay); det B > 0; OUTSIDE gains miss the slab.  The leaves before DELTA_LINK
   are UNIQUE, the leaves from DELTA_LINK on are OUTSIDE or EXCLUDED, the first
   of them OUTSIDE.  Joins (I2): at the common end of consecutive leaves the
   end enclosure of one leaf lies in U0 or in the final Krawczyk box U of the
   other (the two zero curves coincide there).
S  s-chart (schart_ledger.json, schart_joins.jsonl): in every E_z column the
   leaves tile [0, S_TOP], read CONVEX+ INC+ (K'' > 0, then K' > 0), consecutive
   leaves joined (point Krawczyk box inside both cell boxes), d delta+/d rho > 0
   on every leaf; kappa_H(E_y) in the gain enclosure of the first leaf; K_sE > 0
   on the first leaf; the crossing distance of the last leaf is >= DELTA_LINK;
   every gain lower bound is > K_LO.
A  anchor at s = 0 = delta: the first s-leaf of every column has (gamma, 2 Tb,
   kappa) inside the U0 of the first delta-leaf.
B  the direct Bautin bracket (bpoint.json): K'(0; a) < 0 < K'(0; b), and
   [a, b] contains the closed-form bracket of bautin_locate.json.
F  every UNIQUE delta-leaf has trace > 0 and determinant < 1 (floquet_b.json,
   bfloquet.py: delta-pieces of the leaf in the blow-up chart, starting set
   {(0, -1, c) : c in K_out[0]} x slab x piece x N).
Outputs box_BA/assembly.json (per-column fold enclosures, separation, scaling
constants).  Prints BA_ASSEMBLY_PASS or raises AssertionError.
"""
import json, os, re, sys
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wconfig as C                       # noqa: E402  (this directory)
from wassemble import need, tiles, ball, gain_cell   # noqa: E402  (research/widths, unchanged)
from wslab import Y_STAR_W as Y_STAR, D_EXT as D_TOP  # noqa: E402
import bexact as X                        # noqa: E402

KH = (Fr(135, 26), Fr(135, 26) + Fr(1, 10**13))      # Lemma H-kappa over [2/5, 23/50]


def iv(t):
    return X.interval(t)


def isqrt_lower(q, digits=15):
    """A rational r <= sqrt(q) (q >= 0) with 10^-digits accuracy."""
    from math import isqrt
    N = 10 ** digits
    return Fr(isqrt(q.numerator * N * N // q.denominator), N)


def sub(a, b):
    """[a] inside [b] for (lo, hi) pairs."""
    return b[0] <= a[0] and a[1] <= b[1]


def global_pieces(d, K_LO, K_TOP, box):
    """wassemble.py sections 0-2, verbatim in logic."""
    def meets(lo, hi):
        return not (hi < K_LO or lo > K_TOP)

    def load(name):
        L = json.load(open(os.path.join(d, name)))
        need(L['box']['box'] == box and L['box']['kappa'] == [str(K_LO), str(K_TOP)], 'box/slab of', name)
        return L
    ext, cel = load('exterior_ledger.json'), load('cells_ledger.json')
    Y_L = C.KBOX['yl']
    need(Fr(ext['Y_L']) == Y_L, 'Y_L differs from the absorbing box')
    saved = C.OUT
    C.OUT = d
    try:
        knots = C.load_cone_parts()
    except (OSError, ArithmeticError) as ex:
        raise AssertionError('cone parts: %s' % ex)
    finally:
        C.OUT = saved
    Y_B = Fr(ext['Y_TOP'])
    xs = tiles(ext['leaves'], Y_L, Y_B, 'y0', 'y1')
    need(all(r['status'] == 'EXCLUDED' for r in xs), 'exterior not all excluded')
    need(Fr(cel['ylo']) == Y_B and Fr(cel['yhi']) == Y_STAR, 'cell ledger range')
    ys = tiles(cel['leaves'], Y_B, Y_STAR, 'y0', 'y1')
    labels = [r['status'] for r in ys]
    OK = {'EXCLUDED', 'DEC', 'CONVEX', 'INC', 'OUTSIDE'}
    need(set(labels) <= OK, 'unresolved cells', sorted(set(labels) - OK))
    for i, r in enumerate(ys):
        if labels[i] == 'EXCLUDED':
            continue
        s2r = r['stage2']
        sig = [Fr(v) for v in r['stage1']['sigma']]
        U = s2r['U']
        need(sig[0] >= Fr(r['y0']) and sig[1] <= Fr(r['y1']), 'sigma y range', r['y0'])
        for k, (a, b) in enumerate(((sig[2], sig[3]), (Fr(r['stage1']['tau'][0]), Fr(r['stage1']['tau'][1])),
                                     (sig[4], sig[5]))):
            need(Fr(U[k][0]) <= a and b <= Fr(U[k][1]), 'localisation box not inside U at', r['y0'], k)
        need(K_LO <= sig[4] and sig[5] <= K_TOP, 'sigma gain outside the slab', r['y0'])
        if labels[i] == 'OUTSIDE':
            glo, ghi = gain_cell(r)
            need(Fr(s2r['gain_cell'][0]) == glo and Fr(s2r['gain_cell'][1]) == ghi, 'gain enclosure', r['y0'])
            need(ghi < K_LO or glo > K_TOP, 'OUTSIDE cell gain meets the slab', r['y0'])
            continue
        elo, ehi = ball(s2r['K'][2])
        need(not meets(elo, ehi), 'physical graph cell meets the slab', r['y0'])
    return dict(exterior=len(xs), cells=len(ys), cell_labels={k: labels.count(k) for k in sorted(set(labels))},
                Y_L=str(Y_L), Y_B=str(Y_B), cone_knots={k: len(v) for k, v in knots.items()})


def delta_chart(d, K_LO, K_TOP):
    L = json.load(open(os.path.join(d, 'bchart_ledger.json')))
    need(Fr(L['top']) == D_TOP, 'delta-chart top')
    zs = tiles(L['leaves'], Fr(0), D_TOP, 'd0', 'd1')
    st = [r['status'] for r in zs]
    need(set(st) <= {'UNIQUE', 'OUTSIDE', 'EXCLUDED'}, 'unresolved delta-chart cells', sorted(set(st)))
    GAIN = (K_LO, K_TOP)
    for r in zs:
        if r['status'] == 'EXCLUDED':
            continue
        U0 = [iv(t) for t in r['U0_exact']]
        clo, chi = Fr(r['window'][0]), Fr(r['window'][1])
        need(Fr(r['c_bounds'][0]) <= clo and chi <= Fr(r['c_bounds'][1]), 'window outside c-bounds', r['d0'])
        need(sub((clo, chi), U0[0]), 'c-window not in U0', r['d0'])
        # the return-time enclosure tau of the validated first return lies in U0[1]:
        # asserted on the Arb ball in wchart.cell (UT = tau u [predictor +- 10^-4]) and
        # re-executed by the complete delta-chart replay; the record keeps tau only as
        # a display ball with its radius rounded up, so here only consistency is checked
        wt = ball(r['window'][2])
        need(U0[1][0] <= (wt[0] + wt[1]) / 2 <= U0[1][1], 'return window inconsistent with U0', r['d0'])
        need(sub(GAIN, U0[2]), 'slab not in U0', r['d0'])
        need(iv(r['detB_out'])[0] > 0, 'det B not positive', r['d0'])
        # the Krawczyk test K(U) in int U, re-checked on the exact records
        U = [iv(t) for t in r['U_exact']]
        need(all(U[k][0] < iv(r['K_out'][k])[0] and iv(r['K_out'][k])[1] < U[k][1] for k in range(3)),
             'Krawczyk image not inside U', r['d0'])
        need(all(sub(iv(r['K_ends_out'][j][k]), U[k]) for j in range(2) for k in range(3)),
             'end enclosure not inside U', r['d0'])
        gk = iv(r['K_out'][2])
        if r['status'] == 'OUTSIDE':
            need(gk[1] < K_LO or gk[0] > K_TOP, 'OUTSIDE delta cell meets the slab', r['d0'])
    # DELTA_LINK: left end of the first leaf from which every leaf is OUTSIDE or
    # EXCLUDED; before it every leaf carries a Krawczyk zero curve (UNIQUE or OUTSIDE)
    last_u = max(i for i, x in enumerate(st) if x == 'UNIQUE')
    nL = last_u + 1
    need(all(x in ('UNIQUE', 'OUTSIDE') for x in st[:nL]), 'an EXCLUDED leaf before DELTA_LINK')
    need(nL < len(zs), 'no leaf beyond the last UNIQUE leaf')
    link = Fr(zs[nL]['d0'])
    need(link <= Fr(L['d_force']), 'DELTA_LINK beyond the forcing threshold')
    # (I2) the zero curves of consecutive leaves agree at the common end: the
    # right-end enclosure of the left leaf lies in U0 or in the final box U of
    # the right leaf (a zero in U0 stays in U; the zero in U is unique), or the
    # left-end enclosure of the right leaf lies in the final box U of the left leaf
    njoin = {'U0': 0, 'U_right': 0, 'U_left': 0}
    for a, b in zip(zs[:nL], zs[1:nL]):
        ea = [iv(t) for t in a['K_ends_out'][1]]
        eb = [iv(t) for t in b['K_ends_out'][0]]
        if all(sub(ea[k], iv(b['U0_exact'][k])) for k in range(3)):
            njoin['U0'] += 1
        elif all(sub(ea[k], iv(b['U_exact'][k])) for k in range(3)):
            njoin['U_right'] += 1
        elif all(sub(eb[k], iv(a['U_exact'][k])) for k in range(3)):
            njoin['U_left'] += 1
        else:
            need(False, 'delta join fails at', a['d1'])
    delta_chart.joins = njoin
    return zs, nL, link


def k_upper(r, wE):
    """An upper bound of K(s; E) at the cell centre s = s_c for every E of the
    column: the point enclosure at (s_c, E_c) plus sup |K_E| (cell enclosure of
    (y_E)_kappa) times the half-width of the column; and the cell enclosure."""
    ke = iv(r['yE'][5])
    return min(iv(r['K'][5])[1], iv(r['K_centre'][5])[1] + max(abs(ke[0]), abs(ke[1])) * wE / 2)


def s_chart(d, K_LO, K_TOP, link):
    L = json.load(open(os.path.join(d, 'schart_ledger.json')))
    cols = [Fr(e) for e in L['E_cols']]
    s_top = Fr(L['s_top'])
    need(cols[0] == Fr(431041, 10**6) and cols[-1] == Fr(4312, 10**4), 'columns do not cover N')
    need(all(a < b for a, b in zip(cols, cols[1:])), 'columns not increasing')
    J = {}
    for line in open(os.path.join(d, 'schart_joins.jsonl')):
        q = json.loads(line)
        J[(q['E0'], q['s'])] = q
    out = []
    for E0, E1 in zip(cols, cols[1:]):
        col = [r for r in L['leaves'] if Fr(r['E0']) == E0]
        need(col and all(Fr(r['E1']) == E1 for r in col), 'column', E0)
        xs = tiles(col, Fr(0), s_top, 's0', 's1')
        st = [r['status'] for r in xs]
        word = ''.join({'CONVEX': 'C', 'INC': 'I'}.get(x, '?') for x in st)
        need(re.fullmatch(r'C+I+', word) is not None, 'column label word', E0, word)
        for r in xs:
            if r['status'] == 'CONVEX':
                need(iv(r['Kpp'])[0] > 0, "CONVEX K''", E0, r['s0'])
            else:
                need(iv(r['Kp'])[0] > 0, "INC K'", E0, r['s0'])
            need(iv(r['ddelta_drho'])[0] > 0, 'd delta/d rho', E0, r['s0'])
            need(iv(r['c'])[0] > 0, 'crossing slope not positive', E0, r['s0'])
            # flight times T1, T2 = Tb +- rho dT > 0 (rho <= 3/100 for s <= 9/10^4)
            need(Fr(r['s1']) <= Fr(9, 10**4), 's-cell beyond 9/10^4', E0, r['s0'])
            dT = iv(r['K'][4])
            need(iv(r['K'][3])[0] > Fr(3, 100) * max(abs(dT[0]), abs(dT[1])), 'flight times', E0, r['s0'])
            # the recorded Krawczyk image lies in the recorded box (K(Y) in int Y)
            need(all(iv(r['Y'][k])[0] < iv(r['K'][k])[0] and iv(r['K'][k])[1] < iv(r['Y'][k])[1] for k in range(6)),
                 'Krawczyk image not inside Y', E0, r['s0'])
            # the zero at the cell centre (point box, used for K'(s_c) and for the fold
            # upper bound) is the zero of the cell: its enclosure lies in Y
            need(all(sub(iv(r['K_centre'][k]), iv(r['Y'][k])) for k in range(6)),
                 'centre zero not inside the cell box', E0, r['s0'])
        for a, b in zip(xs, xs[1:]):
            q = J.get((a['E0'], a['s1']))
            need(q is not None and q['inside'] and q['E1'] == a['E1'], 's join missing/failing', E0, a['s1'])
            need(q['Ya'] == a['Y'] and q['Yb'] == b['Y'], 's join boxes differ from the cells', E0, a['s1'])
            need(all(iv(q['Y'][k])[0] < iv(q['K'][k])[0] and iv(q['K'][k])[1] < iv(q['Y'][k])[1] for k in range(6)),
                 's join Krawczyk image not inside its box', E0, a['s1'])
            need(all(sub(iv(q['K'][k]), iv(a['Y'][k])) and sub(iv(q['K'][k]), iv(b['Y'][k])) for k in range(6)),
                 's join box not inside both cells', E0, a['s1'])
        first = xs[0]
        need(Fr(first['s0']) == 0, 'first cell at s = 0')
        k5 = iv(first['K'][5])
        need(k5[0] <= KH[0] and KH[1] <= k5[1], 'kappa_H not in the s = 0 gain enclosure', E0)
        need(iv(first['KsE'])[0] > 0, 'K_sE not positive at s = 0', E0)
        # delta+(S_TOP) = sqrt(S_TOP) - S_TOP beta_y(S_TOP) >= r - S_TOP sup beta_y (r^2 <= S_TOP)
        r = isqrt_lower(s_top)
        need(r * r <= s_top, 'square-root bound')
        dtop = r - s_top * iv(xs[-1]['K'][1])[1]
        need(dtop >= link, 'the s-chart does not reach DELTA_LINK', E0, float(dtop), float(link))
        nC = word.index('I')
        conv = xs[:nC]
        out.append(dict(E0=E0, E1=E1, leaves=xs, word=word, nC=nC,
                        m=min(iv(r['Kpp'])[0] for r in conv), M=max(iv(r['Kpp'])[1] for r in conv),
                        k=(min(iv(r['KsE'])[0] for r in conv), max(iv(r['KsE'])[1] for r in conv)),
                        q=(iv(first['KsE'])[0], iv(first['KsE'])[1]),
                        # fold value: lower bound min of the cell enclosures; upper bound
                        # min over cells of an upper bound of K(s_c; E) valid for every E of
                        # the column (kappa_F(E) <= K(s_c; E) for every s_c)
                        gmin=(min(iv(r['K'][5])[0] for r in xs), min(k_upper(r, E1 - E0) for r in xs)),
                        conv_end=Fr(conv[-1]['s1']),
                        fold_cells=[r for r in conv if iv(r['Kp'])[0] <= 0 <= iv(r['Kp'])[1]], delta_top=dtop))
    # E-joins at s = 0: adjacent columns carry the same zero at (0, E*), so that
    # K_s(0; .) is one C^1 function on N (BAUTIN.md, Section 6)
    EJ = {}
    for line in open(os.path.join(d, 'schart_ejoins.jsonl')):
        q = json.loads(line)
        EJ[q['E']] = q
    for lo_c, hi_c in zip(out, out[1:]):
        q = EJ.get(str(hi_c['E0']))
        need(q is not None and q['inside'], 'E join missing/failing', hi_c['E0'])
        ya, yb = lo_c['leaves'][0]['Y'], hi_c['leaves'][0]['Y']
        need(q['Ya'] == ya and q['Yb'] == yb, 'E join boxes differ from the first cells', hi_c['E0'])
        need(all(iv(q['Y'][k])[0] < iv(q['K'][k])[0] and iv(q['K'][k])[1] < iv(q['Y'][k])[1] for k in range(6)),
             'E join Krawczyk image not inside its box', hi_c['E0'])
        need(all(sub(iv(q['K'][k]), iv(ya[k])) and sub(iv(q['K'][k]), iv(yb[k])) for k in range(6)),
             'E join box not inside both first cells', hi_c['E0'])
    need(len(EJ) == len(out) - 1, 'E joins: unexpected records')
    return cols, s_top, out


def main(d=None, loc_path=None):
    d = d or C.OUT
    loc_path = loc_path or os.path.join(HERE, 'bautin_locate.json')
    K_LO, K_TOP = C.SLAB_FULL
    need((C.K_LO, C.K_TOP) == C.SLAB_FULL, 'assembly must run on the full slab')
    need(C.TAG == 'BA', 'box tag')
    box = C.describe()['box']
    info = dict(box=box, kappa=[str(K_LO), str(K_TOP)])
    info['global'] = global_pieces(d, K_LO, K_TOP, box)
    zs, nL, link = delta_chart(d, K_LO, K_TOP)
    info['delta_chart'] = dict(leaves=len(zs), unique_run=nL, delta_link=str(link), joins=delta_chart.joins,
                               labels={k: [r['status'] for r in zs].count(k) for k in ('UNIQUE', 'OUTSIDE', 'EXCLUDED')})
    cols, s_top, C_out = s_chart(d, K_LO, K_TOP, link)
    # A: anchor at s = 0 = delta
    U0 = [iv(t) for t in zs[0]['U0_exact']]
    need(Fr(zs[0]['d0']) == 0, 'first delta leaf at 0')
    for c in C_out:
        f = c['leaves'][0]
        # crossing slope c+, return time 2 Tb and gain over the first s-cell
        need(sub(iv(f['c']), U0[0]) and sub(iv(f['T']), U0[1]) and sub(iv(f['K'][5]), U0[2]),
             'anchor not in U0', c['E0'])
    # B: direct Bautin bracket
    bp = json.load(open(os.path.join(d, 'bpoint.json')))
    loc = json.load(open(loc_path))
    a, b = Fr(bp['a']), Fr(bp['b'])
    El, Eh = Fr(loc['bracket']['E_lo']), Fr(loc['bracket']['E_hi'])
    need(iv(bp['Kp_at_a'])[1] < 0 and iv(bp['Kp_at_b'])[0] > 0, "K'(0) does not change sign on [a, b]")
    need(a <= El and Eh <= b and cols[0] < a and b < cols[-1], 'Bautin brackets')
    # the zeros at (0, a), (0, b) of bpoint.py are those of the s-chart column
    for E, Yk, Kk in ((a, 'Y_a', 'K_box_a'), (b, 'Y_b', 'K_box_b')):
        cc = [c for c in C_out if c['E0'] <= E <= c['E1']]
        need(len(cc) >= 1, 'bracket point outside the columns')
        Yf = cc[0]['leaves'][0]['Y']
        need(all(iv(bp[Yk][k])[0] < iv(bp[Kk][k])[0] and iv(bp[Kk][k])[1] < iv(bp[Yk][k])[1] for k in range(6)),
             'bpoint Krawczyk image not inside its box', str(E))
        need(all(sub(iv(bp[Kk][k]), iv(Yf[k])) for k in range(6)), 'bpoint zero not in the first s-cell box', str(E))
    need(all(iv(bp['Y_ab'][k])[0] < iv(bp['K_box_ab'][k])[0] and iv(bp['K_box_ab'][k])[1] < iv(bp['Y_ab'][k])[1]
             for k in range(6)), 'bpoint jet box')
    cc = [c for c in C_out if c['E0'] <= a and b <= c['E1']]
    need(len(cc) == 1 and all(sub(iv(bp['K_box_ab'][k]), iv(cc[0]['leaves'][0]['Y'][k])) for k in range(6)),
         'bpoint jet zeros not in the first s-cell box')
    # F: Floquet bounds on every UNIQUE delta leaf, in the blow-up chart of the
    # delta-chart (bfloquet.py): the delta-pieces tile the leaf, every piece
    # starts on {(0, -1, c) : c in K_out[0]} (the Krawczyk image of the leaf,
    # which contains the crossing of every cycle of the leaf with gain in the
    # slab) and has exact outward trace and determinant ends with tr > 0, det < 1
    F_KEYS = {'d0', 'd1', 'c', 'T', 'ok', 'n', 'tr_lo', 'det_hi', 'pieces'}
    P_KEYS = {'a', 'b', 'steps', 'ok', 'tr_out', 'det_out', 'tr_lower', 'det_upper'}
    FL = json.load(open(os.path.join(d, 'floquet_b.json')))
    flq = {q['d0']: q for q in FL}
    uniq = [r for r in zs[:nL] if r['status'] == 'UNIQUE']   # an OUTSIDE leaf holds no cycle with gain in the slab
    need(len(FL) == len(flq) == len(uniq) and set(flq) == {r['d0'] for r in uniq}, 'floquet entries do not match the UNIQUE leaves')
    trmin, detmax = None, None
    for r in uniq:
        q = flq[r['d0']]
        need(set(q) == F_KEYS and q['d1'] == r['d1'] and q['c'] == r['K_out'][0] and q['ok'] is True,
             'floquet entry', r['d0'])
        P = q['pieces']
        need(len(P) == q['n'] >= 1 and all(set(u) == P_KEYS and u['ok'] is True for u in P), 'floquet pieces', r['d0'])
        need(Fr(P[0]['a']) == Fr(r['d0']) and Fr(P[-1]['b']) == Fr(r['d1'])
             and all(Fr(u['b']) == Fr(v['a']) for u, v in zip(P, P[1:])) and all(Fr(u['a']) < Fr(u['b']) for u in P),
             'floquet pieces do not tile the leaf', r['d0'])
        for u in P:
            tl, th = (Fr(v) for v in u['tr_out'])
            dl, dh = (Fr(v) for v in u['det_out'])
            need(0 < tl <= th and dl <= dh < 1, 'floquet piece bounds', r['d0'], u['a'])
        tl = min(Fr(u['tr_out'][0]) for u in P)
        dh = max(Fr(u['det_out'][1]) for u in P)
        need(Fr(q['tr_lo']) == tl and Fr(q['det_hi']) == dh, 'floquet entry bounds differ from its pieces', r['d0'])
        trmin = tl if trmin is None else min(trmin, tl)
        detmax = dh if detmax is None else max(detmax, dh)
    need(D_TOP >= Fr(8) + Fr(1, 10**13) - Y_STAR, 'chart does not reach the cell ledger')
    # derived quantities
    m = min(c['m'] for c in C_out)
    M = max(c['M'] for c in C_out)
    q1 = min(c['q'][0] for c in C_out)
    q2 = max(c['q'][1] for c in C_out)
    # K_sE over the CONVEX blocks (they contain [0, s_F]); with K_E(0; E) = 0,
    # d kappa_F/d E_z = K_E(s_F; E) = int_0^{s_F} K_sE in [k1, k2] s_F
    k1 = min(c['k'][0] for c in C_out)
    k2 = max(c['k'][1] for c in C_out)
    need(k1 > 0, 'K_sE not positive on the CONVEX blocks')
    # gain floor (BAUTIN.md, proof of Theorem BA): on [0, s_C] Taylor's formula
    # gives K(s; E) >= kappa_H + K_s(0; E) s + m s^2/2 >= kappa_H - K_s(0; E)^2/(2m),
    # K increases on [s_C, S_TOP] (INC cells), and |K_s(0; E)| <= q2 (E_B - E_z)
    # for E_z < E_B (mean value theorem, K_s(0; E_B) = 0), K_s(0; E) >= 0 above;
    # so K >= kappa_H - q2^2 (E_hi - 431041/10^6)^2/(2m) on [0, S_TOP] x BA.  The
    # cell enclosures of K (about 6e-6 wide) are not used for this bound.
    need(m > 0 and q2 > 0 and Eh > cols[0], 'gain floor data')
    floor = KH[0] - q2 * q2 * (Eh - cols[0]) ** 2 / (2 * m)
    need(floor > K_LO, 'fold-gain floor not above K_LO', float(floor))
    info['gain_floor'] = dict(value=str(floor), float=float(floor), margin_float=float(floor - K_LO))
    cols_out = []
    for c in C_out:
        below = c['E1'] <= a                         # the whole column lies below the Bautin bracket
        e = dict(E_z=[str(c['E0']), str(c['E1'])], word='C%d I%d' % (c['nC'], len(c['word']) - c['nC']),
                 convex_block_end=str(c['conv_end']), Kpp=[float(c['m']), float(c['M'])],
                 KsE_at_0=[float(c['q'][0]), float(c['q'][1])])
        if c['fold_cells']:
            e['fold_cells_s'] = [c['fold_cells'][0]['s0'], c['fold_cells'][-1]['s1']]
            # envelope theorem: d kappa_F/d E_z = K_E(s_F, E_z), s_F in a fold cell
            e['dkappaF_dEz'] = [str(min(iv(r['yE'][5])[0] for r in c['fold_cells'])),
                                str(max(iv(r['yE'][5])[1] for r in c['fold_cells']))]
            e['fold_delta'] = [str(min(iv(r['delta'])[0] for r in c['fold_cells'])),
                               str(max(iv(r['delta'])[1] for r in c['fold_cells']))]
        if below:
            # E_B - E_z in [E_lo - E1, E_hi - E0] on the column; Section 9 gives
            # kappa_H - kappa_F in [q1^2 (E_lo - E1)^2/(2 M_c), q2^2 (E_hi - E0)^2/(2 m_c)],
            # intersected with the cell bounds kappa_F in [gmin0, gmin1], kappa_H in KH
            t_lo = q1 * q1 * (El - c['E1']) ** 2 / (2 * c['M'])
            t_hi = q2 * q2 * (Eh - c['E0']) ** 2 / (2 * c['m'])
            kf = (max(c['gmin'][0], KH[0] - t_hi), min(c['gmin'][1], KH[1] - t_lo))
            sp = (max(KH[0] - c['gmin'][1], t_lo), min(KH[1] - c['gmin'][0], t_hi))
            need(kf[0] <= kf[1] and 0 < sp[0] <= sp[1], 'fold bounds of a column inconsistent', c['E0'])
            e['kappa_F'] = [str(kf[0]), str(kf[1])]
            e['sep'] = [str(sp[0]), str(sp[1])]
            e['sep_float'] = [float(sp[0]), float(sp[1])]
        cols_out.append(e)
    info['s_chart'] = dict(columns=len(C_out), leaves=sum(len(c['leaves']) for c in C_out), s_top=str(s_top),
                           Kpp_convex=[str(m), str(M)], KsE_at_0=[str(q1), str(q2)],
                           sep_constant=[str(q1 * q1 / (2 * M)), str(q2 * q2 / (2 * m))],
                           sep_constant_float=[float(q1 * q1 / (2 * M)), float(q2 * q2 / (2 * m))],
                           amp_constant=[str(q1 / M), str(q2 / m)], amp_constant_float=[float(q1 / M), float(q2 / m)],
                           KsE_convex=[str(k1), str(k2)],
                           slope_constant=[str(k1 * q1 / M), str(k2 * q2 / m)],
                           slope_constant_float=[float(k1 * q1 / M), float(k2 * q2 / m)],
                           reach=[dict(E0=str(c['E0']), delta_top=str(c['delta_top'])) for c in C_out],
                           per_column=cols_out)
    info['bautin'] = dict(E_B_closed_form=[str(El), str(Eh)], E_B_direct=[str(a), str(b)],
                          Kss=bp['Kss'], KsE=bp['KsE'], C_sep=bp['C_sep'], C_amp=bp['C_amp'],
                          normal_form=bp['normal_form'])
    info['floquet'] = dict(cells=len(uniq), pieces=sum(len(flq[r['d0']]['pieces']) for r in uniq),
                           tr_lo=str(trmin), det_hi=str(detmax), tr_lower=float(trmin), det_upper=float(detmax))
    print(json.dumps(dict((k, info[k]) for k in ('global', 'delta_chart')), indent=1))
    print(json.dumps(dict((k, v) for k, v in info['s_chart'].items() if k != 'per_column'), indent=1))
    print('BA_ASSEMBLY_PASS')
    return info


if __name__ == '__main__':
    out = main()
    json.dump(out, open(os.path.join(C.OUT, 'assembly.json'), 'w'), indent=1)
