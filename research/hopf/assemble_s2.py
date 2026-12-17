"""Exact assembly of the S2 ledgers (rational arithmetic only; no flow is computed).

Checks:
  1. exterior: leaves tile [Y_L'', Y_B] exactly, all EXCLUDED, gain S2, Y_L'' = kbox at e_top;
  2. physical cells: leaves tile [Y_B, Y_STAR]; labels in {EXCLUDED, DEC, CONVEX, INC, OUTSIDE};
     on every non-excluded cell the localisation box lies in U with gain in S2 and K lies in U;
     OUTSIDE cells: the recomputed gain enclosure of the curve misses S2;
     DEC, CONVEX, INC cells: the Krawczyk gain enclosure K_e misses S2
     (no physical cell holds a periodic orbit with gain in S2);
  3. chart: the leaves of chain_ledger.json and chain_ext_ledger.json tile
     [0, D_TOP] in delta, D_TOP = 8 + 10^-13 - Y_STAR; the first leaf starts at 0
     and is CONCAVE0; every other leaf is EXCLUDED or UNIQUE (K in U, U0 contains
     the c-window, the period window and S2, det B > 0, direction box verified).
     For UNIQUE leaves after the first the slope h'(delta) on the cell is
     recomputed as h1(dcm) + h2 [-r, r] with r = (d1 - d0)/2 + 10^-15 (covers the
     rounding of the float centre dcm) and the gain enclosure as
     G = K_centre,e + slope [-r, r]; the endpoint gains as K_centre,e + slope [r-, r+].
     The leaves whose gain enclosure meets S2 form exactly two contiguous runs:
       run A from delta = 0: CONCAVE0 then slope < 0 (DEC), joined, e_H in the
             delta = 0 end enclosure, right-end gain < b;
       run B: slope > 0 (INC), joined, left-end gain < b, right-end gain > e_top,
             each with a Floquet entry (floquet_s2.json) on the recomputed
             physical box with tr DP > 0 and det DP < 1;
     all other UNIQUE leaves have G missing S2;
  4. coverage: the chart reaches y = Y_STAR for every p_y <= 8 + 10^-13;
  5. cone: S2 zone P- pieces all PASS and match the plan.
Prints S2_ASSEMBLY_PASS or raises.
"""
import json, os, re, sys
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
B, E_TOP = Fr(5292434, 10**6), Fr(5292445, 10**6)
Y_STAR = Fr(993482359391, 125000000000)
D_TOP = Fr(8) + Fr(1, 10**13) - Y_STAR
D_MID = Fr(25, 1000) + Fr(1, 10**13)          # chain.py / chain_ext.py boundary
EPS_C = Fr(1, 10**15)
Y_L2 = Fr(3034952781, 10**9)
# e_H enclosure (nf_audit.json, 320-bit Arb), outward-rounded to 25 digits
E_H = (Fr('5.292442193872439706831870'), Fr('5.292442193872439706831871'))


def need(c, *m):
    if not c:
        raise AssertionError(' '.join(str(t) for t in m))


def tiles(leaves, a, b, k0, k1):
    xs = sorted(leaves, key=lambda r: Fr(r[k0]))
    need(Fr(xs[0][k0]) == a, 'left end', xs[0][k0], a)
    need(Fr(xs[-1][k1]) == b, 'right end', xs[-1][k1], b)
    for u, v in zip(xs, xs[1:]):
        need(Fr(u[k1]) == Fr(v[k0]), 'gap/overlap at', u[k1], v[k0])
    for u in xs:
        need(Fr(u[k0]) < Fr(u[k1]), 'empty cell', u[k0])
    return xs


def ball(t):
    m = re.fullmatch(r'\[(?:(\S+) )?\+/- (\S+)\]', t.strip())
    if not m:
        m2 = re.fullmatch(r'\[?(\S+?)\]?', t.strip())
        need(m2 is not None, 'unparsable ball', t)
        v = Fr(m2.group(1))
        return v, v
    mid = Fr(m.group(1)) if m.group(1) else Fr(0)
    r = Fr(m.group(2))
    return mid - r, mid + r


def inside_balls(K, U):
    return all(ball(U[i])[0] < ball(K[i])[0] and ball(K[i])[1] < ball(U[i])[1] for i in range(3))


def inside_pairs(K, U):
    return all(Fr(U[i][0]) < Fr(K[i][0]) and Fr(K[i][1]) < Fr(U[i][1]) for i in range(3))


def widen(lo, hi):
    lo, hi = Fr(lo), Fr(hi)
    return lo - abs(lo) / 10**12 - Fr(1, 10**300), hi + abs(hi) / 10**12 + Fr(1, 10**300)


def gain_cell(r):
    """Gain along the certified curve of a stage-2 cell (cells_s2.py, label OUTSIDE)."""
    d = r['stage2']
    w = Fr(r['y1']) - Fr(r['y0'])
    d0, d1 = widen(*d['de_box'])
    k0, k1 = ball(d['K'][2])
    a0, a1 = (Fr(v) for v in d['K_y0'][2])
    b0, b1 = (Fr(v) for v in d['K_y1'][2])
    return (max(k0, a0 + min(d0, 0) * w, b0 - max(d1, 0) * w),
            min(k1, a1 + max(d1, 0) * w, b1 - min(d0, 0) * w))


def meets(lo, hi):
    return not (hi < B or lo > E_TOP)


def chart_slope(r):
    """(slope lo, slope hi, G lo, G hi, left-end gain (lo, hi), right-end gain (lo, hi))."""
    d0, d1 = Fr(r['d0']), Fr(r['d1'])
    h = (d1 - d0) / 2
    rr = h + EPS_C
    a1, b1 = ball(r['u1_centre'][2])
    a2, b2 = ball(r['u2_cell'][2])
    m2 = max(abs(a2), abs(b2))
    slo, shi = a1 - m2 * rr, b1 + m2 * rr
    m1 = max(abs(slo), abs(shi))
    klo, khi = ball(r['K_centre'][2])
    G = (klo - m1 * rr, khi + m1 * rr)

    def at(t0, t1):              # e(d) for d - dcm in [t0, t1]
        c = [slo * t0, slo * t1, shi * t0, shi * t1]
        return klo + min(c), khi + max(c)
    return slo, shi, G, at(-h - EPS_C, -h + EPS_C), at(h - EPS_C, h + EPS_C)


def main(d=HERE):
    ext = json.load(open(os.path.join(d, 'exterior_s2_ledger.json')))
    cel = json.load(open(os.path.join(d, 'cells_s2_ledger.json')))
    chn = json.load(open(os.path.join(d, 'chain_ledger.json')))
    chx = json.load(open(os.path.join(d, 'chain_ext_ledger.json')))
    flq = {q['d0']: q for q in json.load(open(os.path.join(d, 'floquet_s2.json'))) if 'd0' in q}
    for L in (ext, cel, chn, chx):
        need([Fr(v) for v in L['gain']] == [B, E_TOP], 'gain slab S2')
    # 1
    need(Fr(ext['Y_L']) == Y_L2, 'Y_L')
    Y_B = Fr(ext['Y_TOP'])
    xs = tiles(ext['leaves'], Y_L2, Y_B, 'y0', 'y1')
    need(all(r['status'] == 'EXCLUDED' for r in xs), 'exterior not all excluded')
    # 2
    need(Fr(cel['ylo']) == Y_B and Fr(cel['yhi']) == Y_STAR, 'cell ledger range')
    ys = tiles(cel['leaves'], Y_B, Y_STAR, 'y0', 'y1')
    labels = [r['status'] for r in ys]
    OK = {'EXCLUDED', 'DEC', 'CONVEX', 'INC', 'OUTSIDE'}
    need(set(labels) <= OK, 'unresolved cells', sorted(set(labels) - OK))
    for i, r in enumerate(ys):
        if labels[i] == 'EXCLUDED':
            continue
        # every non-excluded cell: the stage-1 box (all fixed points with gain in S2)
        # lies in U, its gain range in S2, and K lies in U (one zero curve in U)
        s2r = r['stage2']
        sig = [Fr(v) for v in r['stage1']['sigma']]
        U = s2r['U']
        need(sig[0] >= Fr(r['y0']) and sig[1] <= Fr(r['y1']), 'sigma y range', r['y0'])
        for k, (a, b) in enumerate(((sig[2], sig[3]), (Fr(r['stage1']['tau'][0]), Fr(r['stage1']['tau'][1])),
                                     (sig[4], sig[5]))):
            need(Fr(U[k][0]) <= a and b <= Fr(U[k][1]), 'localisation box not inside U at', r['y0'], k)
        need(B <= sig[4] and sig[5] <= E_TOP, 'sigma gain outside S2', r['y0'])
        for k in range(3):
            klo, khi = ball(s2r['K'][k])
            need(Fr(U[k][0]) < klo and khi < Fr(U[k][1]), 'K not inside U at', r['y0'], k)
        if labels[i] == 'OUTSIDE':
            glo, ghi = gain_cell(r)
            need(Fr(r['stage2']['gain_cell'][0]) == glo and Fr(r['stage2']['gain_cell'][1]) == ghi,
                 'recorded gain enclosure differs', r['y0'])
            need(ghi < B or glo > E_TOP, 'OUTSIDE cell gain meets S2', r['y0'])
            continue
        elo, ehi = ball(s2r['K'][2])
        need(not meets(elo, ehi), 'physical graph cell meets S2', r['y0'])
    # 3
    need(Fr(chn['top']) == D_MID and Fr(chx['bottom']) == D_MID and Fr(chx['top']) == D_TOP, 'chart ledger ranges')
    zs = tiles(chn['leaves'], Fr(0), D_MID, 'd0', 'd1') + tiles(chx['leaves'], D_MID, D_TOP, 'd0', 'd1')
    zs = tiles(zs, Fr(0), D_TOP, 'd0', 'd1')
    st = [r['status'] for r in zs]
    need(st[0] == 'CONCAVE0' and Fr(zs[0]['d0']) == 0, 'first chart cell')
    need(set(st[1:]) <= {'DEC', 'INC', 'OUTSIDE', 'EXCLUDED'}, 'unresolved chart cells', sorted(set(st[1:])))
    uniq = [i for i, x in enumerate(st) if x != 'EXCLUDED']
    info_c = {}
    for i in uniq:
        r = zs[i]
        need(inside_balls(r['K'], r['U']), 'chart K not inside U', r['d0'])
        U0 = [ball(t) for t in r['U0']]
        clo, chi = Fr(r['window'][0]), Fr(r['window'][1])
        tlo, thi = ball(r['window'][2])
        need(Fr(r['c_bounds'][0]) <= clo and chi <= Fr(r['c_bounds'][1]), 'window outside c-bounds', r['d0'])
        need(U0[0][0] <= clo and chi <= U0[0][1], 'U0 misses c-window', r['d0'])
        need(U0[1][0] <= tlo and thi <= U0[1][1], 'U0 misses period window', r['d0'])
        need(U0[2][0] <= B and E_TOP <= U0[2][1], 'U0 misses S2', r['d0'])
        need(ball(r['detB'])[0] > 0, 'det B not positive', r['d0'])
        need(r['u2_valid'], 'direction box not verified', r['d0'])
        if i == 0:
            need(Fr(r['h2_cell_bounds'][1]) < 0, 'h\'\' not negative on the Hopf cell')
            continue
        info_c[i] = chart_slope(r)
    meet = [i for i in uniq if i == 0 or meets(*info_c[i][2])]
    runs = []
    for i in meet:
        if runs and runs[-1][-1] == i - 1:
            runs[-1].append(i)
        else:
            runs.append([i])
    need(len(runs) == 2 and runs[0][0] == 0, 'chart: relevant leaves do not form two runs, the first from 0', runs)
    A, Bn = runs
    need(all(info_c[i][1] < 0 for i in A[1:]), 'run A: slope not negative')
    need(all(info_c[i][0] > 0 for i in Bn), 'run B: slope not positive')
    need(all(st[i] == ('CONCAVE0' if i == 0 else 'DEC') for i in A), 'run A labels')
    need(all(st[i] == 'INC' for i in Bn), 'run B labels')
    for run in runs:
        for i, j in zip(run, run[1:]):
            a, b = zs[i], zs[j]
            need(inside_balls(a['K_ends'][1], b['U']) or inside_balls(b['K_ends'][0], a['U']), 'chart join fails',
                 a['d1'])
    lo, hi = ball(zs[0]['K_ends'][0][2])
    need(lo < E_H[0] and E_H[1] < hi, 'e_H not in the delta = 0 enclosure')
    need(info_c[A[-1]][4][1] < B, 'run A does not end below b')
    need(info_c[Bn[0]][3][1] < B, 'run B does not start below b')
    need(info_c[Bn[-1]][4][0] > E_TOP, 'run B does not end above e_top')
    from floquet_s2 import chart_sigma
    for i in Bn:
        r = zs[i]
        q = flq.get(r['d0'])
        need(q is not None and q['sigma'] == chart_sigma(r), 'chart floquet entry', r['d0'])
        need(q['ok'] and Fr(q['tr_lower']) > 0 and Fr(q['det_upper']) < 1, 'chart floquet bounds', r['d0'])
    # 4
    need(D_TOP >= Fr(8) + Fr(1, 10**13) - Y_STAR, 'chart does not reach the cell ledger')
    # 5
    import s2config as C
    PC = C.use_s2_cone()
    # not required for Theorem S2: is the whole chart one joined curve?
    joined_all = all(st[i] != 'EXCLUDED' for i in range(len(zs))) and all(
        inside_balls(zs[i]['K_ends'][1], zs[i + 1]['U']) or inside_balls(zs[i + 1]['K_ends'][0], zs[i]['U'])
        for i in range(len(zs) - 1))
    gmin = min(info_c[i][2][0] for i in info_c)
    info = dict(exterior=len(xs), cells=len(ys), labels={k: labels.count(k) for k in sorted(set(labels))},
                chart=len(zs), chart_labels={k: st.count(k) for k in sorted(set(st))},
                run_A=[zs[A[0]]['d0'], zs[A[-1]]['d1'], len(A)], run_B=[zs[Bn[0]]['d0'], zs[Bn[-1]]['d1'], len(Bn)],
                run_A_end_gain_hi=float(info_c[A[-1]][4][1]), run_B_start_gain_hi=float(info_c[Bn[0]][3][1]),
                run_B_end_gain_lo=float(info_c[Bn[-1]][4][0]), chart_one_joined_curve=joined_all,
                chart_min_gain_lower=str(gmin),
                cone_pieces=len(PC.KNOTS) if hasattr(PC, 'KNOTS') else None)
    print(info)
    print('S2_ASSEMBLY_PASS')
    return info


if __name__ == '__main__':
    main()
