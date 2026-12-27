"""Exact assembly of the width-box ledgers (rational arithmetic on the recorded
outward-rounded balls; no flow is computed here).

Box W_b = [E_y-] x [E_z-] (wconfig.BOXES[tag]); slab kappa in [K_LO, K_TOP].

Checks:
  0. the ledgers carry this box and this slab; Y_L = lower y-bound of the
     absorbing box at kappa = K_TOP over W_b (recomputed by wconfig/kbox);
     the cone parts tile the slab and certify the plan (wconfig.load_cone_parts);
  1. exterior: leaves tile [Y_L, Y_B], all EXCLUDED;
  2. physical cells: leaves tile [Y_B, Y_STAR]; labels in {EXCLUDED, OUTSIDE,
     DEC, CONVEX, INC}; every non-excluded cell has its localisation box in U
     with gain range in the slab; OUTSIDE: recomputed gain enclosure misses the
     slab; DEC/CONVEX/INC: K_kappa misses the slab (no physical cell holds an
     orbit with kappa in the slab);
  3. chart: leaves tile [0, D_TOP]; first leaf [0, .] is CONCAVE0; every leaf is
     EXCLUDED or UNIQUE (c-window inside the fence/cone bounds, det B > 0);
     OUTSIDE leaves: K_kappa misses the slab; other UNIQUE leaves: direction box
     verified, slope h' on the cell recomputed as h1(dcm) + h2 [-r, r] and gain
     enclosure G = K_centre,kappa + slope [-r, r] (r = (d1 - d0)/2 + 1e-15).
     The leaves whose gain enclosure meets the slab form ONE contiguous run from
     delta = 0, labelled CONCAVE0 CONCAVE* DEC* CONVEX+ INC+, consecutive leaves joined
     (joins.json), with: kappa_H(E_y) in the delta = 0 end enclosure; DEC slope
     < 0, CONCAVE h'' < 0, CONVEX h'' > 0, INC slope > 0; right-end gain of the run > K_TOP; the
     minimum gain lower bound over the run > K_LO; every CONVEX and INC leaf
     with a Floquet entry (tr DP > 0, det DP < 1) on its physical box;
  4. the chart reaches y = Y_STAR for every p_y <= 8 + 1e-13.
Outputs the fold-surface enclosure kappa_F(E) in [min G_lo, min G_hi] over the
run, the fold scale range, the separation kappa_H - kappa_F, and the E_z
derivative enclosure of the fold surface (envelope theorem, CONVEX leaves).
Prints W_ASSEMBLY_PASS or raises.  Usage: BOX_TAG=B1 python wassemble.py
"""
import json, os, re, sys
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
from wslab import Y_STAR_W as Y_STAR, D_EXT as D_TOP     # ray split (wslab.py)
assert D_TOP == Fr(8) + Fr(1, 10**13) - Y_STAR
EPS_C = Fr(1, 10**15)
# kappa_H(E_y) = 2 a_H/TP (Lemma W, kappa form) lies in [135/26, 135/26 + 10^-13]
# for E_y in [2/5, 23/50] (WIDTHS.md, Lemma H-kappa; checked in Arb by hopf_surface.py)
KH = (Fr(135, 26), Fr(135, 26) + Fr(1, 10**13))


def meets_slab(G):
    from wslab import K_LO, K_TOP
    return not (G[1] < K_LO or G[0] > K_TOP)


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


def dec_bounds(pair):
    """Endpoints recorded as n-digit decimals of interval endpoints
    (arb.lower()/upper() printed with radius=False, rounded to nearest; n = 12
    in the chart ledger, n = 10 in the Floquet ledger, relative rounding error
    <= 5e-n): widened outward by 10^-8 relative."""
    lo, hi = Fr(pair[0]), Fr(pair[1])
    return lo - abs(lo) / 10**8, hi + abs(hi) / 10**8


def widen(lo, hi):
    lo, hi = Fr(lo), Fr(hi)
    return lo - abs(lo) / 10**12 - Fr(1, 10**300), hi + abs(hi) / 10**12 + Fr(1, 10**300)


def gain_cell(r):
    d = r['stage2']
    w = Fr(r['y1']) - Fr(r['y0'])
    d0, d1 = widen(*d['de_box'])
    k0, k1 = ball(d['K'][2])
    a0, a1 = (Fr(v) for v in d['K_y0'][2])
    b0, b1 = (Fr(v) for v in d['K_y1'][2])
    return (max(k0, a0 + min(d0, 0) * w, b0 - max(d1, 0) * w),
            min(k1, a1 + max(d1, 0) * w, b1 - min(d0, 0) * w))


def chart_slope(r):
    """(slope lo, slope hi, G, left-end gain, right-end gain, h'' lo, h'' hi)."""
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

    def at(t0, t1):
        c = [slo * t0, slo * t1, shi * t0, shi * t1]
        return klo + min(c), khi + max(c)
    return slo, shi, G, at(-h - EPS_C, -h + EPS_C), at(h - EPS_C, h + EPS_C), a2, b2


def main(d=None):
    """Assemble the ledgers in directory d (default: the box directory)."""
    import wconfig as C
    K_LO, K_TOP = C.SLAB_FULL
    need((C.K_LO, C.K_TOP) == C.SLAB_FULL, 'assembly must run on the full slab (KSLAB set?)')
    box = C.describe()['box']
    d = d or C.OUT

    def meets(lo, hi):
        return not (hi < K_LO or lo > K_TOP)

    def load(name):
        L = json.load(open(os.path.join(d, name)))
        need(L['box']['box'] == box and L['box']['kappa'] == [str(K_LO), str(K_TOP)], 'box/slab of', name)
        return L
    ext, cel, chn = load('exterior_ledger.json'), load('cells_ledger.json'), load('chart_ledger.json')
    flq = {q['d0']: q for q in json.load(open(os.path.join(d, 'floquet.json'))) if q.get('d0')}
    jn = {q['d']: q for q in json.load(open(os.path.join(d, 'joins.json')))}
    hs = json.load(open(os.path.join(d, 'hopf_surface.json')))
    need(hs['box'] == box and [Fr(v) for v in hs['kappa_H']] == list(KH), 'Hopf surface certificate')
    # 0
    Y_L = C.KBOX['yl']
    need(Fr(ext['Y_L']) == Y_L, 'Y_L differs from the absorbing box')
    saved = C.OUT
    C.OUT = d                       # cone part files of this directory
    try:
        knots = C.load_cone_parts()
    except (OSError, ArithmeticError) as ex:
        raise AssertionError('cone parts: %s' % ex)
    finally:
        C.OUT = saved
    # 1
    Y_B = Fr(ext['Y_TOP'])
    xs = tiles(ext['leaves'], Y_L, Y_B, 'y0', 'y1')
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
    # 3
    need(Fr(chn['top']) == D_TOP, 'chart top')
    zs = tiles(chn['leaves'], Fr(0), D_TOP, 'd0', 'd1')
    st = [r['status'] for r in zs]
    need(st[0] == 'CONCAVE0', 'first chart cell', st[0])
    need(set(st[1:]) <= {'CONCAVE', 'DEC', 'CONVEX', 'INC', 'OUTSIDE', 'EXCLUDED'}, 'unresolved chart cells',
         sorted(set(st[1:])))
    uniq = [i for i, x in enumerate(st) if x != 'EXCLUDED']
    info_c, Gk = {}, {}
    for i in uniq:
        r = zs[i]
        clo, chi = Fr(r['window'][0]), Fr(r['window'][1])
        need(Fr(r['c_bounds'][0]) <= clo and chi <= Fr(r['c_bounds'][1]), 'window outside c-bounds', r['d0'])
        need(ball(r['detB'])[0] > 0, 'det B not positive', r['d0'])
        if st[i] == 'OUTSIDE':
            Gk[i] = ball(r['K'][2])
            need(not meets(*Gk[i]), 'OUTSIDE chart cell meets the slab', r['d0'])
            continue
        need(r['u2_valid'], 'direction box not verified', r['d0'])
        if i == 0:
            need(dec_bounds(r['h2_cell_bounds'])[1] < 0, "h'' not negative on the Hopf cell")
            Gk[i] = ball(r['K'][2])
            continue
        info_c[i] = chart_slope(r)
        Gk[i] = info_c[i][2]
        # consistency with the endpoint records of the same Arb computation
        h1b, h2b = dec_bounds(r['h1_cell_bounds']), dec_bounds(r['h2_cell_bounds'])
        need(info_c[i][0] <= h1b[1] and h1b[0] <= info_c[i][1], 'slope record inconsistent', r['d0'])
        need(info_c[i][5] <= h2b[1] and h2b[0] <= info_c[i][6], 'curvature record inconsistent', r['d0'])
    meet = [i for i in uniq if meets(*Gk[i])]
    need(meet and meet[0] == 0 and meet == list(range(len(meet))), 'meeting leaves are not one run from 0', meet)
    run = meet
    lab = [st[i] for i in run]
    word = ''.join({'CONCAVE0': 'H', 'CONCAVE': 'K', 'DEC': 'D', 'CONVEX': 'C', 'INC': 'I'}[x] for x in lab)
    # CONCAVE cells only in the initial concave block after the Hopf cell
    # (h'(0) = 0 and h'' < 0 on [0, .] give h' < 0 there); a DEC cell next to an
    # INC cell is impossible (h' continuous, both slope enclosures cover the
    # common end), so the fold lies in a nonempty CONVEX block (Lemma U)
    need(re.fullmatch(r'HK*D*C+I+', word) is not None, 'run label pattern', word)
    for i in run[1:]:
        slo, shi, G, le, re_, h2lo, h2hi = info_c[i]
        if st[i] == 'DEC':
            need(shi < 0, 'DEC slope', zs[i]['d0'])
        elif st[i] == 'CONCAVE':
            need(h2hi < 0, "CONCAVE h''", zs[i]['d0'])
        elif st[i] == 'INC':
            need(slo > 0, 'INC slope', zs[i]['d0'])
        else:
            need(h2lo > 0, "CONVEX h''", zs[i]['d0'])

    def joined(a, b):
        q = jn.get(a['d1'])
        if q is None or not q['inside'] or Fr(q['d']) != Fr(b['d0']):
            return False
        V = [(Fr(x), Fr(y)) for x, y in q['V']]
        return all(V[k][0] <= ball(e[k])[0] and ball(e[k])[1] <= V[k][1]
                   for e in (a['K_ends'][1], b['K_ends'][0]) for k in range(3))
    for i, j in zip(run, run[1:]):
        need(joined(zs[i], zs[j]), 'chart join fails', zs[i]['d1'])
    lo, hi = ball(zs[0]['K_ends'][0][2])
    need(lo < KH[0] and KH[1] < hi, 'kappa_H not in the delta = 0 enclosure')
    need(info_c[run[-1]][4][0] > K_TOP, 'run does not end above K_TOP')
    need(min(Gk[i][0] for i in run) > K_LO, 'run gain not above K_LO')
    from wfloquet import chart_sigma
    for i in run:
        if st[i] in ('CONVEX', 'INC'):
            r = zs[i]
            q = flq.get(r['d0'])
            need(q is not None and q['sigma'] == chart_sigma(r), 'chart floquet entry', r['d0'])
            need(q['ok'] and dec_bounds([q['tr_lower']] * 2)[0] > 0 and dec_bounds([q['det_upper']] * 2)[1] < 1,
                 'chart floquet bounds', r['d0'])
            if 'pieces' in q:
                # delta-pieces of the chart box (wfloquet.py, FAILED.md W25): they
                # tile [d0, d1], each box is rebuilt here from the chart record,
                # and each carries its own bounds
                P = q['pieces']
                clo, chi = ball(r['K'][0])
                elo, ehi = ball(r['K'][2])
                need(clo > 0 and len(P) >= 2 and Fr(P[0]['d0']) == Fr(r['d0']) and Fr(P[-1]['d1']) == Fr(r['d1'])
                     and all(Fr(u['d1']) == Fr(v['d0']) for u, v in zip(P, P[1:]))
                     and all(Fr(u['d0']) < Fr(u['d1']) for u in P), 'chart floquet pieces do not tile the cell', r['d0'])
                for u in P:
                    a, b = Fr(u['d0']), Fr(u['d1'])
                    need(u['sigma'] == [str(v) for v in (8 - b, 8 + Fr(1, 10**13) - a, 1 + a * clo, 1 + b * chi, elo, ehi)],
                         'chart floquet piece box', r['d0'], u['d0'])
                    need(dec_bounds([u['tr_lower']] * 2)[0] > 0 and dec_bounds([u['det_upper']] * 2)[1] < 1,
                         'chart floquet piece bounds', r['d0'], u['d0'])
    # 4
    need(D_TOP >= Fr(8) + Fr(1, 10**13) - Y_STAR, 'chart does not reach the cell ledger')
    # fold surface kappa_F(E) = min of h along the run (one critical point).
    # Upper bound: h at the centre of any run cell.  Lower bound over a cell:
    # DEC, CONCAVE: right-end gain, INC: left-end gain, CONVEX (inf h'' = m > 0):
    # h(d) >= h(d_c) + h'(d_c)(d - d_c) + m (d - d_c)^2/2 >= h(d_c) - h'(d_c)^2/(2m);
    # Hopf cell: its Krawczyk gain enclosure.
    ups, lows = [], []
    for i in run:
        if i == 0:
            lows.append(Gk[0][0])
            continue
        r = zs[i]
        klo, khi = ball(r['K_centre'][2])
        ups.append(khi)
        slo, shi, G, le, re_, h2lo, h2hi = info_c[i]
        if st[i] in ('DEC', 'CONCAVE'):        # h decreasing on the cell (Lemma U)
            lows.append(max(G[0], re_[0]))
        elif st[i] == 'INC':
            lows.append(max(G[0], le[0]))
        else:
            a1, b1 = ball(r['u1_centre'][2])
            lows.append(max(G[0], klo - max(a1 * a1, b1 * b1) / (2 * h2lo)))
    gmin_lo, gmin_hi = min(lows), min(ups)
    need(gmin_lo > K_LO and gmin_hi < KH[0], 'fold surface bounds')
    conv = [i for i in run if st[i] == 'CONVEX']
    fold_cells = [i for i in conv if info_c[i][0] <= 0 <= info_c[i][1]]
    # envelope theorem: d kappa_F/d E_z = (d h/d E_z)(delta_F(E), E), and delta_F
    # lies in a CONVEX cell whose slope enclosure contains 0 (h' < 0 on DEC cells,
    # > 0 on INC cells, strictly increasing on the convex block)
    need(fold_cells and all('hz_box' in zs[i] for i in fold_cells), 'fold cells without hz_box')
    hz = [str(min(dec_bounds(zs[i]['hz_box'])[0] for i in fold_cells)),
          str(max(dec_bounds(zs[i]['hz_box'])[1] for i in fold_cells))]
    # every pair of consecutive UNIQUE cells is joined (the count needs only the
    # joins along the run, required above; the rest shows that the curve
    # continues as one curve with gain outside the slab)
    joined_all = all(joined(zs[i], zs[i + 1]) for i in range(len(zs) - 1)
                     if st[i] != 'EXCLUDED' and st[i + 1] != 'EXCLUDED')
    need(joined_all, 'join between consecutive unique chart cells fails')
    info = dict(box=box, kappa=[str(K_LO), str(K_TOP)], exterior=len(xs), cells=len(ys),
                cell_labels={k: labels.count(k) for k in sorted(set(labels))},
                chart=len(zs), chart_labels={k: st.count(k) for k in sorted(set(st))}, run_word=word,
                run=[zs[run[0]]['d0'], zs[run[-1]]['d1'], len(run)],
                convex_block=[zs[conv[0]]['d0'], zs[conv[-1]]['d1']],
                fold_scale=[zs[fold_cells[0]]['d0'], zs[fold_cells[-1]]['d1']],
                kappa_F=[str(gmin_lo), str(gmin_hi)], kappa_F_float=[float(gmin_lo), float(gmin_hi)],
                sep_kappa_lower=str(KH[0] - gmin_hi), sep_kappa_upper=str(KH[1] - gmin_lo),
                sep_kappa_float=[float(KH[0] - gmin_hi), float(KH[1] - gmin_lo)],
                dkappaF_dEz=hz, run_end_gain_lower=float(info_c[run[-1]][4][0]),
                unique_cells_all_joined=joined_all, cone_knots={k: len(v) for k, v in knots.items()})
    print(json.dumps(info, indent=1))
    print('W_ASSEMBLY_PASS')
    return info


if __name__ == '__main__':
    out = main()
    import wconfig as C
    json.dump(out, open(os.path.join(C.OUT, 'assembly.json'), 'w'), indent=1)
