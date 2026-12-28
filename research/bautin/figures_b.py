"""Figure for the Bautin box (fig_bautin.png).

Left panel: the fold-Hopf separation kappa_H - kappa_F against the distance
E_B - E_z to the Bautin width, logarithmic axes.  Filled rectangles are
certified enclosures: for each width box of Corollary W-U21 (research/widths)
and for each s-chart column of the Bautin box lying below the Bautin
bracket, its E_z range times its certified separation enclosure.  The band
is the certified uniform bound of Theorem BA on the Bautin box below E_B,
[C_lo, C_hi](E_B - E_z)^2.  The dashed line is the certified limit
C_sep (E_B - E_z)^2 (Theorem L), a limit and not a bound.
Right panel: the gain on the branch, K(s; E_z) - kappa_H, against the squared
amplitude s for three s-chart columns (below, containing and above the
Bautin width): for every certified cell, the cell's s range times its
certified gain enclosure (uniform over the column and the E_y range).
Usage: python figures_b.py"""
import json, os, sys
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

KH = (Fr(135, 26), Fr(135, 26) + Fr(1, 10**13))
BLUE, ORANGE, AQUA = '#257de0', '#f47230', '#00b894'
TEXT, TEXT2, GRID = '#191919', '#666666', '#e6e6e6'
WU = os.path.join(HERE, '..', 'widths', 'union',
                  'union_B12_B11_B10_B9_B8_B2_B3_B4_B13_B14_B15_B16_B17_B18_B19_B20_B21_B22_B23_B24_B25.json')


def iv(t):
    return Fr(t[0]), Fr(t[1])


def style(ax):
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    for s in ('left', 'bottom'):
        ax.spines[s].set_color(TEXT2)
    ax.tick_params(colors=TEXT2, labelsize=8)
    ax.grid(True, color=GRID, linewidth=0.6, zorder=0)


def main(out=os.path.join(HERE, 'fig_bautin.png')):
    A = json.load(open(os.path.join(HERE, 'box_BA', 'assembly.json')))
    L = json.load(open(os.path.join(HERE, 'box_BA', 'schart_ledger.json')))
    U = json.load(open(WU))
    EB = Fr(A['bautin']['E_B_closed_form'][0])
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11.5, 4.6), dpi=200)
    # left: separation against E_B - E_z
    for b in U['per_box']:
        e0, e1 = iv(b['E_z'])
        kf = iv(b['kappa_F'])
        lo, hi = KH[0] - kf[1], KH[1] - kf[0]
        x0, x1 = float(EB - e1), float(EB - e0)
        ax.add_patch(Rectangle((x0, float(lo)), x1 - x0, float(hi - lo), facecolor=BLUE, edgecolor='white',
                               linewidth=0.8, zorder=3))
    for c in A['s_chart']['per_column']:
        if 'sep' not in c:
            continue
        e0, e1 = iv(c['E_z'])
        lo, hi = iv(c['sep'])
        x0, x1 = float(EB - e1), float(EB - e0)
        ax.add_patch(Rectangle((x0, float(lo)), x1 - x0, float(hi - lo), facecolor=ORANGE, edgecolor='white',
                               linewidth=0.8, zorder=3))
    cl, ch = (float(v) for v in iv(A['s_chart']['sep_constant']))
    xmax = float(EB - Fr(431041, 10**6))
    import numpy as np
    xs = np.geomspace(2e-7, xmax, 200)
    ax.fill_between(xs, cl * xs ** 2, ch * xs ** 2, color=ORANGE, alpha=0.18, linewidth=0, zorder=2)
    cs = (float(Fr(A['bautin']['C_sep'][0])) + float(Fr(A['bautin']['C_sep'][1]))) / 2
    xl = np.geomspace(2e-7, 3e-3, 200)
    ax.plot(xl, cs * xl ** 2, color=TEXT2, linestyle=(0, (4, 3)), linewidth=1.2, zorder=4)
    ax.set_xscale('log')
    ax.set_yscale('log')
    ax.set_xlim(2e-7, 3e-3)
    ax.set_ylim(5e-13, 2e-4)
    style(ax)
    ax.set_xlabel('distance to the Bautin width  E_B − E_z', color=TEXT, fontsize=9)
    ax.set_ylabel('fold–Hopf separation  κ_H − κ_F', color=TEXT, fontsize=9)
    ax.text(3.2e-4, 4.5e-5, 'width boxes B12–B25\n(Corollary W-U21)', color=TEXT, fontsize=8, ha='right')
    ax.text(1.0e-5, 7e-11, 'Bautin box, uniform bound\n[%.2f, %.2f]·(E_B − E_z)²' % (cl, ch), color=TEXT,
            fontsize=8, ha='left')
    ax.text(4e-7, 3e-12, 'limit %.3f·(E_B − E_z)²' % cs, color=TEXT2, fontsize=8, ha='left')
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
    ax.legend(handles=[Patch(facecolor=BLUE, label='certified enclosure, width box'),
                       Patch(facecolor=ORANGE, label='certified enclosure, s-chart column'),
                       Patch(facecolor=ORANGE, alpha=0.18, label='certified uniform bound (Theorem BA)'),
                       Line2D([], [], color=TEXT2, linestyle=(0, (4, 3)), label='certified limit (Theorem L)')],
              loc='upper left', fontsize=7.5, frameon=False)
    ax.set_title('Fold–Hopf separation: certified quadratic law at the Bautin point', fontsize=9.5, color=TEXT,
                 loc='left')
    # right: K(s) - kappa_H on three columns
    cols = sorted({r['E0'] for r in L['leaves']}, key=Fr)
    a = Fr(A['bautin']['E_B_direct'][0])
    below = [c for c in cols if Fr(c) < a]
    pick = [(below[0], BLUE), ([c for c in cols if Fr(c) <= a][-1], ORANGE), (cols[-6], AQUA)]
    S_MAX = Fr(16, 10**5)
    for E0, colr in pick:
        rs = sorted([r for r in L['leaves'] if r['E0'] == E0], key=lambda r: Fr(r['s0']))
        E1 = rs[0]['E1']
        for r in rs:
            s0, s1 = Fr(r['s0']), Fr(r['s1'])
            if s0 >= S_MAX:
                break
            k = iv(r['K'][5])
            lo, hi = float(k[0] - KH[0]), float(k[1] - KH[0])
            bx.add_patch(Rectangle((float(s0), lo), float(s1 - s0), hi - lo, facecolor=colr, edgecolor='white',
                                   linewidth=0.5, zorder=3))
        bx.plot([], [], color=colr, linewidth=6,
                label='E_z ∈ [%.6f, %.6f]' % (float(Fr(E0)), float(Fr(E1))))
    bx.axhline(0, color=TEXT2, linewidth=0.8, zorder=2)
    bx.set_xlim(0, float(S_MAX))
    bx.set_ylim(-1.2e-7, 3.0e-7)
    style(bx)
    bx.set_xlabel('squared amplitude  s = ρ²', color=TEXT, fontsize=9)
    bx.set_ylabel('gain on the branch  K(s; E_z) − κ_H', color=TEXT, fontsize=9)
    bx.text(float(S_MAX) * 0.98, 0.1e-8, 'Hopf gain κ_H', color=TEXT2, fontsize=8, ha='right', va='bottom')
    bx.legend(loc='upper left', fontsize=7.5, frameon=False, title='certified cell enclosures',
              title_fontsize=7.5)
    bx.set_title('The fold moves into the Hopf point as E_z ↑ E_B (E_B ≈ %.7f)' % float(EB), fontsize=9.5,
                 color=TEXT, loc='left')
    fig.tight_layout()
    fig.savefig(out, facecolor='white')
    print('wrote', out)


if __name__ == '__main__':
    main()
