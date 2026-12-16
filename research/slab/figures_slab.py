"""Figure of the certified slab classification (fig_slab.png).

Top: for every graph cell, the certified gain enclosure of the zero curve at
the two cell ends (Krawczyk boxes K_y0, K_y1), coloured by label, with the
slab S and the fold gain f.  Bottom: the label of every cell of the cell
ledger along the ray (EXCLUDED cells in grey).  Everything drawn is read from
the ledgers; nothing is sampled.
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import fpenv
fpenv.ensure()
import json, os
from fractions import Fraction as Fr
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__))
COL = {'DEC': '#257de0', 'CONVEX': '#f47230', 'INC': '#00b894', 'EXCLUDED': '#c8c8c8', 'OUT': '#8c8c8c',
       'BLOW': '#e3e3e3'}
NAME = {'DEC': 'decreasing gain (attracting branch)', 'CONVEX': 'strictly convex gain (fold)',
        'INC': 'increasing gain (saddle branch)', 'EXCLUDED': 'excluded for all gains in S',
        'OUT': 'unique cycle curve with gain outside S'}
B, EM, F = 5.292434, 5.2924245, 5.29242459657590115


def main():
    import assemble_slab as A
    L = json.load(open(os.path.join(HERE, 'cells_ledger.json')))['leaves']
    L.sort(key=lambda r: Fr(r['y0']))
    fi = [i for i, r in enumerate(L) if r['status'] != 'EXCLUDED' and Fr(r['y0']) <= A.FOLD['y'] <= Fr(r['y1'])][0]
    a = b = fi
    while L[a - 1]['status'] != 'EXCLUDED':
        a -= 1
    while b + 1 < len(L) and L[b + 1]['status'] != 'EXCLUDED':
        b += 1
    for i, r in enumerate(L):
        r['show'] = 'OUT' if (r['status'] != 'EXCLUDED' and not a <= i <= b) else r['status']
    fig, (ax, bx) = plt.subplots(2, 1, figsize=(9, 5.6), sharex=True,
                                 gridspec_kw=dict(height_ratios=[4, 1], hspace=0.08))
    ax.axhspan((EM - F) * 1e6, (B - F) * 1e6, color='#f2f2f2', lw=0, zorder=0)
    ax.axhline(0, color='#666666', lw=0.8, ls=(0, (3, 3)))
    ax.axhline((B - F) * 1e6, color='#666666', lw=0.8)
    ax.text(7.9455, (B - F) * 1e6 + 0.4, 'b = 5.292434', fontsize=8, color='#444444')
    ax.text(7.9455, 0.4, 'fold gain f', fontsize=8, color='#444444')
    ax.text(7.9915, (B - F) * 1e6 / 2, 'slab S', fontsize=8, color='#444444', ha='center')
    seen = set()
    for r in L:
        if r['status'] == 'EXCLUDED':
            continue
        s2 = r['stage2']
        st = r['show']
        for key, yk in (('K_y0', r['y0']), ('K_y1', r['y1'])):
            lo, hi = (float(Fr(v)) for v in s2[key][2])
            y = float(Fr(yk))
            lab = st not in seen
            seen.add(st)
            ax.plot([y, y], [(lo - F) * 1e6, (hi - F) * 1e6], color=COL[st], lw=2,
                    solid_capstyle='round', label=NAME[st] if lab else None)
    ax.annotate('fold: 4 strictly convex cells\nat y = 7.96544, gain f', xy=(float(A.FOLD['y']), 0),
                xytext=(7.9655, 6), fontsize=8, color='#191919', ha='center',
                arrowprops=dict(arrowstyle='-', color='#666666', lw=0.8))
    ax.set_ylabel('gain on the certified cycle curve, (e − f)·10⁶')
    ax.set_ylim(-3, 45)
    ax.legend(loc='upper center', fontsize=8, frameon=False, ncol=1)
    ax.spines[['top', 'right']].set_visible(False)
    for r in L:
        y0, y1 = float(Fr(r['y0'])), float(Fr(r['y1']))
        bx.axvspan(y0, y1, color=COL[r['show']], lw=0)
    bx.axvspan(7.9845, 7.995, color=COL['BLOW'], lw=0, hatch='////', ec='#b0b0b0')
    bx.text(7.9898, 0.5, 'excluded in the blow-up chart', va='center', ha='center', fontsize=7, color='#191919')
    bx.set_yticks([])
    bx.set_xlabel('ordinate y on the section ray x = 1/2')
    bx.set_xlim(7.945, 7.995)
    bx.text(7.9452, 0.5, 'cell labels', va='center', fontsize=8, color='#191919')
    for s in ('top', 'right', 'left'):
        bx.spines[s].set_visible(False)
    fig.suptitle('Computer-assisted classification on the gain slab S (E = 43/100): '
                 'certified enclosures only', fontsize=10)
    fig.savefig(os.path.join(HERE, 'fig_slab.png'), dpi=200, bbox_inches='tight')


if __name__ == '__main__':
    main()
