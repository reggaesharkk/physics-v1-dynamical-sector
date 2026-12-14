"""Figures for the global-closure stage.

fig_coverage.svg   : exact coverage of the lower section ray, by certificate type,
                     with the certified enclosures of l.(P(c) - c) per cell.
fig_phase.svg      : numerical illustration of the two cycles and the section ray.
Certified data are read from the ledgers; the phase portrait is floating point and
is labelled as such."""
import json, os
from fractions import Fraction as Fr
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.integrate import solve_ivp

HERE = os.path.dirname(os.path.abspath(__file__))
BLUE, ORANGE, AQUA, YELLOW, VIOLET, GRAY = '#257de0', '#f47230', '#00b894', '#f2a600', '#6a4ce2', '#9c9c9c'
INK, INK2 = '#191919', '#666666'
plt.rcParams.update({'font.size': 9, 'axes.edgecolor': INK2, 'axes.labelcolor': INK, 'xtick.color': INK2,
                     'ytick.color': INK2, 'axes.spines.top': False, 'axes.spines.right': False,
                     'svg.fonttype': 'none'})


def load(name):
    p = os.path.join(HERE, name)
    return json.load(open(p)) if os.path.exists(p) else None


def results(name):
    p = os.path.join(HERE, name)
    out = {}
    if os.path.exists(p):
        for line in open(p):
            r = json.loads(line)
            out[(r['zone'], r['y0'], r['y1'])] = r
    return out


def coverage():
    import sys
    sys.path.insert(0, HERE)
    from references import CYCLES
    ya, ys = float(Fr(CYCLES['attracting']['y'])), float(Fr(CYCLES['saddle']['y']))
    L, LO = load('exclusion_ledger.json'), load('exclusion_outer_ledger.json')
    R = results('exclusion_results.jsonl')
    R.update(results('exclusion_outer_results.jsonl'))
    fig, (ax0, ax1) = plt.subplots(2, 1, figsize=(7.2, 5.0), sharex=True, gridspec_kw=dict(height_ratios=[1, 2.2]))
    # top: coverage bands
    leaves = (L['leaves'] if L else []) + (LO['leaves'] if LO else [])
    for l in leaves:
        a, b = float(Fr(l['y0'])), float(Fr(l['y1']))
        ax0.axvspan(a, b, ymin=0.15, ymax=0.85, color=BLUE if l['zone'] != 'A-' else VIOLET, lw=0)
    for yc in (ya, ys):
        ax0.plot([yc], [0.5], marker='o', ms=8, color=AQUA, mec='white', mew=2, transform=ax0.get_xaxis_transform())
    ax0.plot([8.0], [0.5], marker='s', ms=7, color=YELLOW, mec='white', mew=2, transform=ax0.get_xaxis_transform())
    lo_out = float(Fr(LO['y0'])) if LO else ya
    x0 = lo_out - 0.012
    ax0.axvspan(x0, lo_out, ymin=0.15, ymax=0.85, facecolor='none', edgecolor=GRAY, hatch='////', lw=0)
    ax0.set_yticks([])
    ax0.set_xlim(x0, 8.0015)
    ax0.spines['left'].set_visible(False)
    ax0.text(x0 + 0.001, 0.92, 'open (y < y_a - 0.07)', color=INK2, transform=ax0.get_xaxis_transform(), va='bottom', fontsize=8)
    ax0.text(ya, 0.92, 'C_a', color=INK, ha='center', va='bottom', transform=ax0.get_xaxis_transform(), fontsize=8)
    ax0.text(ys, 0.92, 'C_s', color=INK, ha='center', va='bottom', transform=ax0.get_xaxis_transform(), fontsize=8)
    ax0.text(8.0, 0.92, 'p', color=INK, ha='center', va='bottom', transform=ax0.get_xaxis_transform(), fontsize=8)
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
    ax0.legend(handles=[Patch(color=BLUE, label='excluded, inner cells (Theorem A)'),
                        Patch(color=VIOLET, label='excluded, outer cells (Theorem B)'),
                        Line2D([], [], marker='o', ls='', color=AQUA, label='Krawczyk cycle neighbourhood'),
                        Line2D([], [], marker='s', ls='', color=YELLOW, label='Lyapunov ball at p'),
                        Patch(facecolor='none', edgecolor=GRAY, hatch='////', label='not certified')],
               loc='upper center', bbox_to_anchor=(0.5, -0.05), ncol=3, frameon=False, fontsize=7.5)
    ax0.set_title('Coverage of the lower section ray x = 1/2 at e = 5292434/10^6 (exact rational cells)', fontsize=9, color=INK, loc='left')
    # bottom: certified enclosures of l.(P(c)-c)
    ys_, mids, rads = [], [], []
    for l in leaves:
        r = R.get((l['zone'], l['y0'], l['y1']))
        if not r or not r.get('hist'):
            continue
        h = r['hist'][-1]
        if 'Gmid' not in h:
            continue
        ys_.append(float((Fr(l['y0']) + Fr(l['y1'])) / 2))
        mids.append(abs(float(h['Gmid'])))
        rads.append(float(h['Grad']))
    ys_, mids, rads = map(np.array, (ys_, mids, rads))
    o = np.argsort(ys_)
    ax1.semilogy(ys_[o], mids[o], color=BLUE, lw=1.2, label='|midpoint| of certified enclosure of l.(P(c)-c)')
    ax1.semilogy(ys_[o], rads[o], color=ORANGE, lw=1.0, label='enclosure radius (must stay below the midpoint)')
    for yc in (ya, ys, 8.0):
        ax1.axvline(yc, color=GRAY, lw=0.6, ls=':')
    ax1.set_xlabel('y on the lower ray')
    ax1.set_ylabel('per cell')
    ax1.grid(axis='y', color='#e6e6e6', lw=0.5)
    ax1.legend(frameon=False, fontsize=7.5, loc='lower left')
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, 'fig_coverage.svg'))
    fig.savefig(os.path.join(HERE, 'fig_coverage.png'), dpi=200)


def phase():
    E, e = 0.43, 5.292434

    def f(t, X):
        x, y, z = X
        H = (x * (10 - y) - np.tanh(y / E)) / 2
        return [z * (1 - x) - x, H, e * np.tanh(z / E) * H + 1 - z]
    seeds = {'C_s (saddle cycle)': (7.9825335144698174, 1.0075430913449718, 16.023373545604183, ORANGE),
             'C_a (attracting cycle)': (7.9537338741283738, 1.0199168363467481, 16.046853228079555, BLUE)}
    fig, ax = plt.subplots(figsize=(5.2, 4.4))
    for name, (y, z, T, c) in seeds.items():
        s = solve_ivp(f, [0, T], [0.5, y, z], rtol=1e-12, atol=1e-14, max_step=0.01)
        ax.plot(s.y[0], s.y[1], color=c, lw=1.6, label=name)
    ax.plot([0.5], [8.0], marker='o', color=INK, ms=5, ls='', label='equilibrium p (stable focus)')
    ax.plot([0.5, 0.5], [7.88, 8.0], color=VIOLET, lw=1.0, ls='--', label='lower ray x = 1/2, y < p_y')
    ax.set_xlabel('x')
    ax.set_ylabel('y')
    ax.legend(frameon=False, fontsize=7.5, loc='lower left')
    ax.set_title('Numerical illustration (floating point): cycles projected to (x, y)', fontsize=9, color=INK, loc='left')
    fig.tight_layout()
    fig.savefig(os.path.join(HERE, 'fig_phase.svg'))
    fig.savefig(os.path.join(HERE, 'fig_phase.png'), dpi=200)


if __name__ == '__main__':
    coverage()
    phase()
    print('FIGURES_DONE')
