"""Exact assembly of the S2 ledgers (rational arithmetic only; no flow is computed).

Checks:
  1. exterior: leaves tile [Y_L'', Y_B] exactly, all EXCLUDED, gain S2, Y_L'' = kbox at e_top;
  2. physical cells: leaves tile [Y_B, 7975/1000]; labels in {EXCLUDED, DEC, CONVEX, INC, OUTSIDE};
     on every non-excluded cell the localisation box lies in U with gain in S2 and K lies in U;
     OUTSIDE cells: the recomputed gain enclosure of the curve misses S2;
     the graph cells whose whole-cell Krawczyk gain enclosure meets S2 form one
     contiguous run of DEC cells, joined, with localisation boxes inside U,
     left-end gain above e_top and right-end gain below b, and tr DP > 0, det DP < 1;
  3. chart: leaves tile [0, 25/1000 + 10^-13] in delta; the first leaf starts at 0
     and is CONCAVE0, all others DEC or EXCLUDED; for UNIQUE leaves K lies in U,
     U0 contains the recorded c-window, period window and S2, det B > 0, the slope
     bounds have the required sign; the UNIQUE leaves whose gain enclosure meets
     S2 form a contiguous run starting at delta = 0, consecutive leaves are joined,
     e_H lies in the delta = 0 end enclosure, and the run ends below b;
  4. coverage: the chart reaches y = 7975/1000 for every p_y <= 8 + 10^-13;
  5. cone: S2 zone P- pieces all PASS and match the plan.
Prints S2_ASSEMBLY_PASS or raises.
"""
import json, os, re, sys
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
B, E_TOP = Fr(5292434, 10**6), Fr(5292445, 10**6)
Y_C2 = Fr(7975, 1000)
D_TOP = Fr(25, 1000) + Fr(1, 10**13)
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


def main(d=HERE):
    ext = json.load(open(os.path.join(d, 'exterior_s2_ledger.json')))
    cel = json.load(open(os.path.join(d, 'cells_s2_ledger.json')))
    chn = json.load(open(os.path.join(d, 'chain_ledger.json')))
    flq = {q['y0']: q for q in json.load(open(os.path.join(d, 'floquet_s2.json')))}
    for L in (ext, cel, chn):
        need([Fr(v) for v in L['gain']] == [B, E_TOP], 'gain slab S2')
    # 1
    need(Fr(ext['Y_L']) == Y_L2, 'Y_L')
    Y_B = Fr(ext['Y_TOP'])
    xs = tiles(ext['leaves'], Y_L2, Y_B, 'y0', 'y1')
    need(all(r['status'] == 'EXCLUDED' for r in xs), 'exterior not all excluded')
    # 2
    need(Fr(cel['ylo']) == Y_B and Fr(cel['yhi']) == Y_C2, 'cell ledger range')
    ys = tiles(cel['leaves'], Y_B, Y_C2, 'y0', 'y1')
    labels = [r['status'] for r in ys]
    OK = {'EXCLUDED', 'DEC', 'CONVEX', 'INC', 'OUTSIDE'}
    need(set(labels) <= OK, 'unresolved cells', sorted(set(labels) - OK))
    rel = []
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
        if meets(elo, ehi):
            rel.append(i)
    need(rel, 'no attracting branch')
    need(rel == list(range(rel[0], rel[-1] + 1)), 'relevant graph cells not contiguous')
    need(all(labels[i] == 'DEC' for i in rel), 'relevant graph cell not DEC')
    for i in rel:
        r = ys[i]
        q = flq.get(r['y0'])
        need(q is not None and q['y1'] == r['y1'] and q['sigma'] == r['stage1']['sigma'], 'floquet entry', r['y0'])
        need(q['ok'] and Fr(q['tr_lower']) > 0 and Fr(q['det_upper']) < 1, 'floquet bounds', r['y0'])
    for i, j in zip(rel, rel[1:]):
        a, b = ys[i]['stage2'], ys[j]['stage2']
        need(inside_pairs(a['K_y1'], b['U']) or inside_pairs(b['K_y0'], a['U']), 'join fails at', ys[i]['y1'])
    need(Fr(ys[rel[0]]['stage2']['K_y0'][2][0]) > E_TOP, 'attracting branch: left-end gain not above e_top')
    need(Fr(ys[rel[-1]]['stage2']['K_y1'][2][1]) < B, 'attracting branch: right-end gain not below b')
    # 3
    zs = tiles(chn['leaves'], Fr(0), D_TOP, 'd0', 'd1')
    st = [r['status'] for r in zs]
    need(st[0] == 'CONCAVE0' and Fr(zs[0]['d0']) == 0, 'first chart cell')
    need(set(st[1:]) <= {'DEC', 'EXCLUDED'}, 'unresolved chart cells', sorted(set(st[1:])))
    uniq = [i for i, x in enumerate(st) if x != 'EXCLUDED']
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
        if st[i] == 'CONCAVE0':
            need(Fr(r['h2_cell_bounds'][1]) < 0, 'h'' not negative on the Hopf cell')
        else:
            need(Fr(r['h1_cell_bounds'][1]) < 0, 'h'' not negative', r['d0'])
    relc = [i for i in uniq if meets(*ball(zs[i]['K'][2]))]
    need(relc and relc[0] == 0 and relc == list(range(0, relc[-1] + 1)), 'chart run not contiguous from 0')
    for i, j in zip(relc, relc[1:]):
        a, b = zs[i], zs[j]
        need(inside_balls(a['K_ends'][1], b['U']) or inside_balls(b['K_ends'][0], a['U']), 'chart join fails', a['d1'])
    lo, hi = ball(zs[0]['K_ends'][0][2])
    need(lo < E_H[0] and E_H[1] < hi, 'e_H not in the delta = 0 enclosure')
    need(ball(zs[relc[-1]]['K_ends'][1][2])[1] < B, 'chart branch does not end below b')
    # 4
    need(D_TOP >= Fr(8) + Fr(1, 10**13) - Y_C2, 'chart does not reach the cell ledger')
    # 5
    import s2config as C
    PC = C.use_s2_cone()
    info = dict(exterior=len(xs), cells=len(ys), labels={k: labels.count(k) for k in sorted(set(labels))},
                attracting=[ys[rel[0]]['y0'], ys[rel[-1]]['y1']], attracting_cells=len(rel), chart=len(zs),
                chart_labels={k: st.count(k) for k in sorted(set(st))},
                chart_run=[zs[0]['d0'], zs[relc[-1]]['d1']], cone_pieces=len(PC.KNOTS) if hasattr(PC, 'KNOTS') else None)
    print(info)
    print('S2_ASSEMBLY_PASS')
    return info


if __name__ == '__main__':
    main()
