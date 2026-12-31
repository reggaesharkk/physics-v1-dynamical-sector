"""Stage II figure (fig_exterior.png), drawn from certified ledgers only.

Top: exact coverage of the lower section ray y in [0, 8] by evidence type
(combined_coverage_ledger.json).  Bottom: the exterior strips of Theorem D on the
section x = 1/2 in the (y, z) plane: fence quadrants (Lemma F) and the excluded
ribbons between the fences (first-return tests C0 and L)."""
import json, os
from fractions import Fraction as Fr
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Patch

HERE = os.path.dirname(os.path.abspath(__file__))
BLUE, ORANGE, AQUA, YELLOW, VIOLET, GRAY = '#257de0', '#f47230', '#00b894', '#f2a600', '#6a4ce2', '#9c9c9c'
INK, INK2 = '#191919', '#666666'
plt.rcParams.update({'font.size': 9, 'axes.edgecolor': INK2, 'axes.labelcolor': INK, 'xtick.color': INK2,
                     'ytick.color': INK2, 'axes.spines.top': False, 'axes.spines.right': False})

C = json.load(open(os.path.join(HERE, 'combined_coverage_ledger.json')))
X = json.load(open(os.path.join(HERE, 'exterior_ledger.json')))

fig, (a0, a1) = plt.subplots(2, 1, figsize=(8, 5.6), gridspec_kw=dict(height_ratios=[1, 4]))
col = {"Lemma K'": GRAY, 'Theorem D': BLUE, 'Theorem B': VIOLET, 'Theorem A': AQUA}
for r in C['rows']:
    y0, y1 = float(Fr(r['y0'])), float(Fr(r['y1']))
    c = next((v for k, v in col.items() if r['evidence'].startswith(k)), None)
    if c:
        a0.axvspan(y0, y1, ymin=0.2, ymax=0.8, color=c, lw=0)
for name, y in (('C_a', 7.9537339), ('C_s', 7.9825335)):
    a0.plot([y], [0.5], 'o', ms=6, color=ORANGE, mec='white', mew=1.5, transform=a0.get_xaxis_transform())
a0.plot([8.0], [0.5], 's', ms=6, color=YELLOW, mec='white', mew=1.5, transform=a0.get_xaxis_transform())
a0.set_xlim(0, 8.15)
a0.set_yticks([])
a0.spines['left'].set_visible(False)
a0.set_xlabel('y on the lower ray R (x = 1/2, z > 1)')
a0.legend(handles=[Patch(color=GRAY, label="no attractor point (Lemma K')"), Patch(color=BLUE, label='Theorem D (this stage)'),
                   Patch(color=VIOLET, label='Theorem B'), Patch(color=AQUA, label='Theorem A'),
                   plt.Line2D([], [], marker='o', ls='', color=ORANGE, label='C_a, C_s'),
                   plt.Line2D([], [], marker='s', ls='', color=YELLOW, label='sink p')],
          ncol=3, fontsize=7.5, frameon=False, loc='upper center', bbox_to_anchor=(0.5, 1.75))

for r in X['leaves']:
    y0, y1, zl, zh = (float(Fr(r[k])) for k in ('y0', 'y1', 'zl', 'zh'))
    a1.add_patch(Rectangle((y0, zh), y1 - y0, 16 - zh, color=BLUE, alpha=0.18, lw=0))
    a1.add_patch(Rectangle((y0, 0), y1 - y0, zl, color=VIOLET, alpha=0.18, lw=0))
    for q in r['ribbon']['parts']:
        z0, z1 = float(Fr(q['z'][0])), float(Fr(q['z'][1]))
        a1.add_patch(Rectangle((y0, z0), y1 - y0, z1 - z0, color=AQUA if q['test'] == 'C0' else ORANGE, lw=0))
a1.set_xlim(3.0, 7.9)
a1.set_ylim(0.9, 16)
a1.set_yscale('log')
a1.set_yticks([1, 2, 4, 8, 16])
a1.set_yticklabels(['1', '2', '4', '8', '16'])
a1.set_xlabel('y')
a1.set_ylabel('z on x = 1/2')
a1.legend(handles=[Patch(color=BLUE, alpha=0.3, label='upper fence quadrant'), Patch(color=VIOLET, alpha=0.3, label='lower fence quadrant'),
                   Patch(color=AQUA, label='ribbon box, test C0'), Patch(color=ORANGE, label='ribbon box, test L')],
          fontsize=7.5, frameon=False, loc='upper right')
fig.tight_layout()
fig.savefig(os.path.join(HERE, 'fig_exterior.png'), dpi=200)
print('fig_exterior.png')
