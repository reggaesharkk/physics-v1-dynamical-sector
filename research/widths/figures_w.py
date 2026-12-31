"""Figures for the width-box work (fig_widths.png).

Left panel: the (E_z, kappa) plane over the Proposition W box and the boxes above it.  The Hopf
surface is kappa_H(E_y) = 135/26 + O(4e-14), independent of E_z (Lemma H-kappa).
Shaded rectangles are certified: for each assembled width box, the E_z range
times the certified enclosure of the fold value kappa_F (box_<tag>/assembly.json).
The dashed curve is the floating-point fold survey (survey/fold_survey.json),
drawn as an illustration only.
Right panel: the certified chart branch over the widest box given: for every unique chart
cell, the certified gain enclosure of the cycle at the two cell ends (uniform
over the width box), against the crossing distance delta = p_y - y.
Usage: python figures_w.py B1 [B2 ...]"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wpath  # noqa: F401  (pinned floating-point environment)
from fractions import Fraction as Fr
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

KH = 135 / 26
COL = {'sad': '#00b894', 'fold': '#f47230', 'att': '#257de0', 'out': '#b4b4b4'}
NAME = {'sad': 'saddle half (h\u2032 < 0)', 'fold': 'fold block (h\u2033 > 0)',
        'att': 'attracting half (h\u2032 > 0)', 'out': 'gain outside the slab'}
BOXCOL = {'B1': '#c0392b', 'B2': '#8e44ad', 'B3': '#2a7fb8', 'B4': '#16a085', 'B8': '#d68910',
          'B9': '#7f8c8d', 'B10': '#2e86c1', 'B11': '#a04000', 'B12': '#117a65', 'B13': '#2e86c1', 'B14': '#c0392b', 'B15': '#8e44ad', 'B16': '#b7950b', 'B17': '#6c3483', 'B18': '#a04000', 'B19': '#117a65', 'B20': '#1f618d', 'B21': '#b7950b', 'B22': '#6c3483', 'B23': '#117a65', 'B24': '#1f618d', 'B25': '#a04000'}


def chart_segments(tag):
    import wassemble as A
    from wslab import SLABS
    klo, ktop = SLABS[tag][0], SLABS[tag][1]
    Z = sorted(json.load(open(os.path.join(HERE, 'box_' + tag, 'chart_ledger.json')))['leaves'],
               key=lambda r: Fr(r['d0']))
    out = []
    for i, r in enumerate(Z):
        if r['status'] == 'EXCLUDED':
            continue
        if i == 0:
            for j, dk in enumerate((r['d0'], r['d1'])):
                lo, hi = A.ball(r['K_ends'][j][2])
                out.append((float(Fr(dk)), float(lo), float(hi), 'sad'))
            continue
        if r['status'] == 'OUTSIDE':
            lo, hi = A.ball(r['K'][2])
            out.append((float(Fr(r['d0'])), float(lo), float(hi), 'out'))
            out.append((float(Fr(r['d1'])), float(lo), float(hi), 'out'))
            continue
        slo, shi, G, e0, e1, _, _ = A.chart_slope(r)
        meets = not (G[1] < klo or G[0] > ktop)
        role = 'out' if not meets else {'CONCAVE': 'sad', 'DEC': 'sad', 'CONVEX': 'fold', 'INC': 'att'}[r['status']]
        for dk, (lo, hi) in ((r['d0'], e0), (r['d1'], e1)):
            out.append((float(Fr(dk)), float(lo), float(hi), role))
    return out


def box_width(tag):
    a = json.load(open(os.path.join(HERE, 'box_' + tag, 'assembly.json')))
    return float(Fr(a['box']['E_z'][1]) - Fr(a['box']['E_z'][0]))


def main(tags):
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(12, 5.0), gridspec_kw=dict(width_ratios=[1.0, 1.15]))
    sc = 1e6
    # left: (E_z, kappa)
    S = json.load(open(os.path.join(HERE, 'survey', 'fold_survey.json')))['rows']
    S = sorted((r['E_z'], r['kappa_F']) for r in S if r['E_y'] == 0.43)
    ax.axhline(0, color='#191919', lw=1.2, label='Hopf surface \u03ba_H(E_y), certified')
    ax.plot([e for e, _ in S], [(k - KH) * sc for _, k in S], color='#666666', lw=1.0, ls=(0, (4, 3)),
            marker='o', ms=3, label='fold, floating-point survey (illustration)')
    offs = {'B1': (-40, 22), 'B2': (10, -14), 'B3': (10, -12), 'B4': (10, -12), 'B8': (10, -14), 'B9': (10, -14), 'B10': (10, -14), 'B11': (-20, 12), 'B12': (-20, 12), 'B13': (10, -12), 'B14': (10, -12), 'B15': (22, -3), 'B16': (-50, 8), 'B17': (-26, 8), 'B18': (-2, 8), 'B19': (26, 8), 'B20': (34, -20), 'B21': (40, -34), 'B22': (30, -52), 'B23': (22, -66), 'B24': (14, -80), 'B25': (6, -94)}
    # boxes of the cover alternate between two tones in E_z order and are
    # labelled directly; B1 (inside B2) keeps its own colour
    cover = sorted((t for t in tags if t != 'B1'),
                   key=lambda u: Fr(json.load(open(os.path.join(HERE, 'box_' + u, 'assembly.json')))['box']['E_z'][0]))
    tone = {t: ('#2a7fb8', '#16a085')[i % 2] for i, t in enumerate(cover)}
    tone['B1'] = BOXCOL['B1']
    labelled = set()
    for t in sorted(tags, key=lambda u: -box_width(u)):          # widest box first, smaller ones on top
        a = json.load(open(os.path.join(HERE, 'box_' + t, 'assembly.json')))
        ez = [float(Fr(v)) for v in a['box']['E_z']]
        kf = [float(Fr(v)) for v in a['kappa_F']]
        ax.add_patch(plt.Rectangle((ez[0], (kf[0] - KH) * sc), ez[1] - ez[0], (kf[1] - kf[0]) * sc,
                                   facecolor=tone[t], edgecolor='white', lw=0.8, alpha=0.9,
                                   zorder=4 if t != 'B1' else 5,
                                   label=('certified fold enclosure over box B1 (inside B2)' if t == 'B1' else
                                          None if 'cover' in labelled else
                                          'certified fold enclosures, one per box (labelled)')))
        if t != 'B1':
            labelled.add('cover')
        corner = {'B1': (ez[0], (kf[1] - KH) * sc),
                  'B2': (ez[1], (kf[0] - KH) * sc),
                  'B8': (ez[1], (kf[0] - KH) * sc),
                  'B9': (ez[1], (kf[0] - KH) * sc),
                  'B10': (ez[1], (kf[0] - KH) * sc),
                  'B11': (ez[0], (kf[1] - KH) * sc),
                  'B12': (ez[0], (kf[1] - KH) * sc),
                  'B13': (ez[1], (kf[0] - KH) * sc),
                  'B14': (ez[1], (kf[0] - KH) * sc),
                  'B15': (ez[1], (kf[0] - KH) * sc),
                  'B16': (ez[1], (kf[0] - KH) * sc),
                  'B17': (ez[1], (kf[0] - KH) * sc),
                  'B18': (ez[1], (kf[0] - KH) * sc),
                  'B19': (ez[1], (kf[0] - KH) * sc),
                  'B20': (ez[1], (kf[0] - KH) * sc),
                  'B21': (ez[1], (kf[0] - KH) * sc),
                  'B22': (ez[1], (kf[0] - KH) * sc),
                  'B23': (ez[1], (kf[0] - KH) * sc),
                  'B24': (ez[1], (kf[0] - KH) * sc),
                  'B25': (ez[1], (kf[0] - KH) * sc),
                  'B3': (ez[1], (kf[0] - KH) * sc),
                  'B4': (ez[1], (kf[0] - KH) * sc)}.get(t, (ez[0], (kf[0] - KH) * sc))
        ax.annotate(t, corner,
                    xytext=offs.get(t, (8, -14)), textcoords='offset points',
                    fontsize=8, color='#333333', arrowprops=dict(arrowstyle='-', lw=0.6, color='#666666'))
    ax.axvline(0.4311067, color='#999999', lw=0.7, ls=(0, (1, 2)))
    ax.text(0.43113, -27, 'Bautin width E_B', rotation=90, ha='left', va='top', fontsize=8, color='#555555')
    ax.set_xlim(0.4286, 0.4314)
    ax.set_xlabel('z-gate width E_z  (E_y \u2208 [2/5, 23/50])')
    ax.set_ylabel('gain, (\u03ba \u2212 135/26)\u00b710\u2076,  \u03ba = e\u00b7tanh(1/E_z)')
    ax.legend(loc='lower right', fontsize=7.5, frameon=False)
    ax.spines[['top', 'right']].set_visible(False)
    ax.set_title('Fold and Hopf surfaces over the Proposition W box and above it', fontsize=9.5)
    # right: chart branch over the widest box
    big = max(tags, key=box_width)
    seen = set()
    for d, lo, hi, role in chart_segments(big):
        bx.plot([(lo - KH) * sc, (hi - KH) * sc], [d, d], color=COL[role], lw=1.5, solid_capstyle='round',
                label=NAME[role] if role not in seen else None, zorder=3)
        seen.add(role)
    from wslab import SLABS
    klo, ktop = SLABS[big][0], SLABS[big][1]
    bx.axvspan((float(klo) - KH) * sc, (float(ktop) - KH) * sc, color='#f4f4f4', lw=0, zorder=0)
    bx.axvline(0, color='#191919', lw=0.8, ls=(0, (3, 3)))
    bx.set_xlim((float(klo) - KH) * sc - 3, (float(ktop) - KH) * sc + 3)
    bx.set_ylim(0, None)
    bx.set_xlabel('gain, (\u03ba \u2212 135/26)\u00b710\u2076 (shaded: certified slab)')
    bx.set_ylabel('crossing distance \u03b4 = p_y \u2212 y')
    bx.legend(loc='upper left', fontsize=7.5, frameon=False)
    bx.spines[['top', 'right']].set_visible(False)
    bx.set_title('Certified chart branch, uniform over box %s' % big, fontsize=9.5)
    fig.savefig(os.path.join(HERE, 'fig_widths.png'), dpi=200, bbox_inches='tight')
    print('fig_widths.png written')


if __name__ == '__main__':
    main(sys.argv[1:] or ['B1'])
