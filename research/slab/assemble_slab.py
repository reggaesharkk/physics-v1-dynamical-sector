"""Exact assembly of the slab classification ledgers (rational arithmetic only).

Checks, without recomputing any flow:
  1. exterior ledger: leaves tile [Y_L, Y_B] exactly, all EXCLUDED;
  2. cell ledger: leaves tile [Y_B, 7995/1000] exactly; each leaf is EXCLUDED
     or carries a graph label in {DEC, CONVEX, INC};
  3. the graph-labelled leaves form one contiguous block whose labels read
     DEC* CONVEX* INC* from left to right, with both neighbours EXCLUDED;
  4. joins: for consecutive graph leaves, the endpoint Krawczyk enclosure of
     the left leaf at the common ordinate lies inside the right leaf's box U;
  5. the certified fold point of fold.md lies in the box U of the graph leaf
     whose ordinate interval contains it;
  6. blow-up ledger: s-cells tile [1e-8, 5e-3 + 1e-14] exactly, all EXCLUDED;
  7. Lyapunov: s0 > 1e-8 for every gain piece of S;
  8. cone: zone P- pieces all PASS and match the plan;
  3b/3c (with 3): localisation boxes inside U; tr DP > 0, det DP < 1 on them.
Prints SLAB_ASSEMBLY_PASS or raises.
"""
import json, os, sys
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))


def need(c, *m):
    if not c:
        raise AssertionError(' '.join(str(t) for t in m))


def tiles(leaves, a, b, k0='y0', k1='y1'):
    xs = sorted(leaves, key=lambda r: Fr(r[k0]))
    need(Fr(xs[0][k0]) == a, 'left end', xs[0][k0], a)
    need(Fr(xs[-1][k1]) == b, 'right end', xs[-1][k1], b)
    for u, v in zip(xs, xs[1:]):
        need(Fr(u[k1]) == Fr(v[k0]), 'gap/overlap at', u[k1], v[k0])
    for u in xs:
        need(Fr(u[k0]) < Fr(u[k1]), 'empty cell', u[k0])
    return xs


def inside(K, U):
    return all(Fr(U[i][0]) < Fr(K[i][0]) and Fr(K[i][1]) < Fr(U[i][1]) for i in range(3))


FOLD = dict(y=Fr('7.96543831600854272845017731923724'), z=Fr('1.01489760628111536503803122813057'),
            T=Fr('16.0351264198235705086133587105914'), e=Fr('5.29242459657590115242906477118647'),
            err=Fr(2, 10**28))


def main(d=HERE):
    sys.path.insert(0, d)
    ext = json.load(open(os.path.join(d, 'exterior_slab_ledger.json')))
    cel = json.load(open(os.path.join(d, 'cells_ledger.json')))
    blw = json.load(open(os.path.join(d, 'blowup5_ledger.json')))
    lyp = json.load(open(os.path.join(d, 'lyapunov_slab.json')))
    gain = [Fr(ext['gain'][0]), Fr(ext['gain'][1])]
    need(gain == [Fr(52924245, 10**7), Fr(5292434, 10**6)], 'gain slab')
    need([Fr(v) for v in cel['gain']] == gain, 'cell gain slab')
    # 1
    Y_L, Y_B = Fr(ext['Y_L']), Fr(ext['Y_TOP'])
    need(Y_L == Fr(3034966121, 10**9), 'Y_L')
    xs = tiles(ext['leaves'], Y_L, Y_B)
    need(all(r['status'] == 'EXCLUDED' for r in xs), 'exterior not all excluded')
    # 2
    ys = tiles(cel['leaves'], Y_B, Fr(7995, 1000))
    labels = [r['status'] for r in ys]
    need(set(labels) <= {'EXCLUDED', 'DEC', 'CONVEX', 'INC'}, 'unresolved cells',
         sorted(set(labels) - {'EXCLUDED', 'DEC', 'CONVEX', 'INC'}))
    # 3
    g = [i for i, s in enumerate(labels) if s != 'EXCLUDED']
    need(g, 'no graph cells')
    need(g == list(range(g[0], g[-1] + 1)), 'graph cells not contiguous')
    need(g[0] > 0 and g[-1] < len(ys) - 1, 'graph block touches the end of the cell range')
    order = {'DEC': 0, 'CONVEX': 1, 'INC': 2}
    seq = [order[labels[i]] for i in g]
    need(all(a <= b for a, b in zip(seq, seq[1:])), 'label order is not DEC* CONVEX* INC*')
    # 3b: the stage-1 localisation box (which contains every fixed point of
    # P_e, e in S, over the cell) lies in the Krawczyk box U of the cell, and
    # the Krawczyk image is inside U (unique zero of R in U for each y)
    for i in g:
        r = ys[i]
        sig = [Fr(v) for v in r['stage1']['sigma']]
        U = r['stage2']['U']
        need(sig[0] == Fr(r['y0']) or sig[0] >= Fr(r['y0']), 'sigma y')
        for k, (a, b) in enumerate(((sig[2], sig[3]), (Fr(r['stage1']['tau'][0]), Fr(r['stage1']['tau'][1])),
                                     (sig[4], sig[5]))):
            need(Fr(U[k][0]) <= a and b <= Fr(U[k][1]), 'localisation box not inside U at', r['y0'], k)
        need(gain[0] <= sig[4] and sig[5] <= gain[1], 'sigma gain outside S', r['y0'])
    # 3c: tr DP > 0 and det DP < 1 on the localisation box of every graph cell
    flq = {d['y0']: d for d in json.load(open(os.path.join(d, 'floquet_slab.json')))}
    for i in g:
        r = ys[i]
        q = flq.get(r['y0'])
        need(q is not None and q['y1'] == r['y1'] and q['sigma'] == r['stage1']['sigma'], 'floquet entry', r['y0'])
        need(q['ok'] and Fr(q['tr_lower']) > 0 and Fr(q['det_upper']) < 1, 'floquet bounds', r['y0'])
    # 4
    for i, j in zip(g, g[1:]):
        a, b = ys[i]['stage2'], ys[j]['stage2']
        need(inside(a['K_y1'], b['U']) or inside(b['K_y0'], a['U']), 'join fails at', ys[i]['y1'])
    # 5
    fy = [i for i in g if Fr(ys[i]['y0']) <= FOLD['y'] <= Fr(ys[i]['y1'])]
    need(fy, 'fold ordinate not in a graph cell')
    for i in fy:
        U = ys[i]['stage2']['U']
        for k, key in enumerate(('z', 'T', 'e')):
            need(Fr(U[k][0]) < FOLD[key] - FOLD['err'] and FOLD[key] + FOLD['err'] < Fr(U[k][1]),
                 'fold point outside U', key)
    # 6
    cells = [dict(y0=c['s'][0], y1=c['s'][1], status=c['status']) for c in blw]
    bs = tiles(cells, Fr(1, 10**8), Fr(5, 10**3) + Fr(1, 10**14))
    need(all(c['status'] == 'EXCLUDED' for c in bs), 'blow-up cell not excluded')
    # 7
    need(Fr(lyp['s0']) > Fr(1, 10**8), 'Lyapunov radius')
    need(len(lyp['pieces']) == lyp['n'] and all(p['ok'] for p in lyp['pieces']), 'Lyapunov pieces')
    need(all(Fr(u) < 0 for p in lyp['pieces'] for u in p['gershgorin_upper']), 'Gershgorin bound not negative')
    ps = [(Fr(p['e'][0]), Fr(p['e'][1])) for p in lyp['pieces']]
    need(ps[0][0] == gain[0] and ps[-1][1] == gain[1] and all(a[1] == b[0] for a, b in zip(ps, ps[1:])),
         'Lyapunov gain pieces do not tile S')
    # 8
    import slab_pcells                                  # verifies cone pieces against the plan
    kn = slab_pcells.load_knots(os.path.join(d, 'cone_slab_results.jsonl'))
    need(kn == slab_pcells.KNOTS, 'cone knots')
    c1 = (kn['lower'][1] / slab_pcells.PIECE, kn['upper'][1] / slab_pcells.PIECE)
    need([Fr(v) for v in lyp['c']] == [c1[0], c1[1]], 'Lyapunov ray slopes differ from the first cone piece')
    cnt = {k: labels.count(k) for k in ('EXCLUDED', 'DEC', 'CONVEX', 'INC')}
    print(dict(exterior=len(xs), cells=len(ys), labels=cnt, blowup=len(bs), s0=lyp['s0'],
               graph=[ys[g[0]]['y0'], ys[g[-1]]['y1']]))
    print('SLAB_ASSEMBLY_PASS')
    return dict(cnt=cnt, graph=[ys[g[0]]['y0'], ys[g[-1]]['y1']])


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else HERE)
