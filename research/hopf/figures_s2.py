"""Certified bifurcation diagram from the fold through the Hopf point (fig_fold_hopf.png).

Everything drawn as a segment is read from the ledgers: for every graph cell
(Theorem S and Theorem S2 physical cells) and every unique chart cell, the
certified gain enclosure of the cycle at the two cell ends, plotted against the
distance s = p_y - y of the crossing from the equilibrium (p_y = 8 to within
10^-13, below the plotting resolution).  The dashed curve is the quadratic jet
of Proposition H, e = e_H + h''(0) s^2/2, drawn as an illustration only.
"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'slab'))
import fpenv
fpenv.ensure()
from fractions import Fraction as Fr
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

EH = 5.29244219387243970683
F = 5.29242459657590115
B, EM, ET = 5.292434, 5.2924245, 5.292445
H2 = -0.0655465040706228113
COL = {'att': '#257de0', 'fold': '#f47230', 'sad': '#00b894', 'out': '#b4b4b4'}
NAME = {'att': 'attracting branch (certified gain enclosures)', 'fold': 'fold cells (strictly convex gain)',
        'sad': 'saddle branch (certified gain enclosures)', 'out': 'cycle curve with gain outside the slab'}


def ballf(t):
    t = t.strip()
    if '+/-' in t:
        a, r = t.strip('[]').split('+/-')
        m = float(a) if a.strip() else 0.0
        return m - float(r), m + float(r)
    v = float(t.strip('[]'))
    return v, v


def segs():
    out = []
    S = json.load(open(os.path.join(HERE, '..', 'slab', 'cells_ledger.json')))['leaves']
    for r in S:
        if r['status'] == 'EXCLUDED':
            continue
        lo_, hi_ = ballf(r['stage2']['K'][2])
        if hi_ < EM or lo_ > B:
            role = 'out'
        else:
            role = {'DEC': 'att', 'CONVEX': 'fold', 'INC': 'sad'}[r['status']]
        for key, yk in (('K_y0', r['y0']), ('K_y1', r['y1'])):
            lo, hi = (float(Fr(v)) for v in r['stage2'][key][2])
            out.append((8 - float(Fr(yk)), lo, hi, role))
    S2 = json.load(open(os.path.join(HERE, 'cells_s2_ledger.json')))['leaves']
    for r in S2:
        if r['status'] == 'EXCLUDED':
            continue
        lo_, hi_ = ballf(r['stage2']['K'][2])
        role = 'out' if (hi_ < B or lo_ > ET) else 'att'
        for key, yk in (('K_y0', r['y0']), ('K_y1', r['y1'])):
            lo, hi = (float(Fr(v)) for v in r['stage2'][key][2])
            out.append((8 - float(Fr(yk)), lo, hi, role))
    import assemble_s2 as A
    C = json.load(open(os.path.join(HERE, 'chain_ledger.json')))['leaves']
    C += json.load(open(os.path.join(HERE, 'chain_ext_ledger.json')))['leaves']
    for r in C:
        if r['status'] == 'EXCLUDED':
            continue
        if Fr(r['d0']) == 0:
            for j, dk in enumerate((r['d0'], r['d1'])):
                lo, hi = ballf(r['K_ends'][j][2])
                out.append((float(Fr(dk)), lo, hi, 'sad'))
            continue
        slo, shi, G, e0, e1 = A.chart_slope(r)
        role = 'out' if not A.meets(*G) else ('sad' if shi < 0 else 'att')
        for dk, (lo, hi) in ((r['d0'], e0), (r['d1'], e1)):
            out.append((float(Fr(dk)), float(lo), float(hi), role))
    return out


def main():
    fig, ax = plt.subplots(figsize=(9, 5.4))
    sc = 1e6
    ax.axvspan((EM - EH) * sc, (B - EH) * sc, color='#f4f4f4', lw=0, zorder=0)
    ax.axvspan((B - EH) * sc, (ET - EH) * sc, color='#e9eef7', lw=0, zorder=0)
    for x, t in (((EM - EH) * sc, 'e₋'), ((F - EH) * sc, 'f'), ((B - EH) * sc, 'b'), (0, 'e_H'), ((ET - EH) * sc, 'e_top')):
        ax.axvline(x, color='#666666', lw=0.7, ls=(0, (3, 3)))
        ha = 'right' if t == 'e₋' else ('left' if t == 'f' else 'center')
        ax.text(x + (-0.15 if t == 'e₋' else 0.15 if t == 'f' else 0), 0.0815, t, ha=ha, va='bottom', fontsize=8,
                color='#333333')
    ax.text((EM + B - 2 * EH) / 2 * sc, 0.0005, 'Theorem S', ha='center', fontsize=8, color='#444444')
    ax.text((B + ET - 2 * EH) / 2 * sc, 0.0005, 'Theorem S2', ha='center', fontsize=8, color='#444444')
    seen = set()
    for s, lo, hi, role in segs():
        ax.plot([(lo - EH) * sc, (hi - EH) * sc], [s, s], color=COL[role], lw=1.6, solid_capstyle='round',
                label=NAME[role] if role not in seen else None, zorder=3)
        seen.add(role)
    import numpy as np
    ss = np.linspace(0, 0.03, 200)
    ax.plot(H2 * ss ** 2 / 2 * sc, ss, color='#191919', lw=0.9, ls=(0, (4, 3)),
            label='quadratic jet of Proposition H (illustration)', zorder=2)
    ax.set_xlim((EM - EH) * sc - 1.5, (ET - EH) * sc + 1.5)
    ax.set_ylim(0, 0.08)
    ax.set_xlabel('gain, (e − e_H)·10⁶')
    ax.set_ylabel('distance of the cycle crossing from the equilibrium, s = p_y − y')
    ax.legend(loc='upper right', fontsize=8, frameon=False)
    ax.spines[['top', 'right']].set_visible(False)
    fig.suptitle('Cycles at E = 43/100 from the fold through the Hopf point: certified enclosures', fontsize=10)
    fig.savefig(os.path.join(HERE, 'fig_fold_hopf.png'), dpi=200, bbox_inches='tight')


if __name__ == '__main__':
    main()
