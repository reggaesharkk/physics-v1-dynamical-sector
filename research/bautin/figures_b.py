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
Bautin width): markers are the certified point enclosures of K at the cell
centres (s_c, E_c), uniform over the E_y range (radius about 1e-12); bands are
the certified two-sided model of Theorem BA (4) over the whole column,
K_s(0; E)s + [m_c, M_c]s^2/2 on [0, s_C].  The cell enclosures of K over
whole cells (about 6e-6 wide) are not drawn.
Second figure (fig_bautin_diagram.png): the bifurcation diagram near the
Bautin point in the plane (E_z − E_B, κ − κ_H).  Filled rectangles are the
certified fold enclosures (width box B25 of Corollary W-U21 and the
s-chart columns of the Bautin box below the bracket), the band is the
certified uniform bound of Theorem BA (5), and the labels give the certified
number of nonconstant periodic orbits in each region (Theorem BA (2), (3)).
Third figure (fig_bautin_mechanism.png; Proposition G): the first Lyapunov
coefficient on the Hopf surface against E_z, split into its three
contributions l1 = c0 + (c1 a + c2 a^2) + c3 b, where a and b are the first
and second gate terms of the z-gate (BAUTIN.md 3a).  The curves are the
closed form at the idealized y-gate data; the system's coefficient differs
from it by less than the bound printed in the caption, uniformly over
E_y in (0, 23/50] (computed here from l1_structure.json).  Right panel: l1
near the Bautin width, with the certified Bautin point E_B* and the E_z range
N of the Bautin box.  This figure needs no chart data.
Usage: python figures_b.py  (python figures_b.py mechanism: third figure only)"""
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


def dec(q, n, side):
    """q rounded outward to n decimals (down for a lower end, up for an upper end)"""
    k = Fr(10) ** n
    v = (q * k).numerator // (q * k).denominator
    if side == 'hi' and Fr(v) != q * k:
        v += 1
    return '%.*f' % (n, v / 10 ** n) if n else str(v)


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
    sc_lo, sc_hi = iv(A['s_chart']['sep_constant'])
    cs_lo, cs_hi = iv(A['bautin']['C_sep'])
    ax.text(1.0e-5, 7e-11, 'Bautin box, uniform bound\n[%s, %s]·(E_B − E_z)²' % (dec(sc_lo, 2, 'lo'), dec(sc_hi, 2, 'hi')),
            color=TEXT, fontsize=8, ha='left')
    ax.text(1.2e-6, 1.4e-12, 'limit C_sep·(E_B − E_z)², C_sep ∈ [%s, %s]' % (dec(cs_lo, 3, 'lo'), dec(cs_hi, 3, 'hi')),
            color=TEXT2, fontsize=8, ha='left')
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
    ax.legend(handles=[Patch(facecolor=BLUE, label='certified enclosure, width box'),
                       Patch(facecolor=ORANGE, label='certified enclosure, s-chart column'),
                       Patch(facecolor=ORANGE, alpha=0.18, label='certified uniform bound (Theorem BA)'),
                       Line2D([], [], color=TEXT2, linestyle=(0, (4, 3)), label='certified limit (Theorem L)')],
              loc='upper left', fontsize=7.5, frameon=False)
    ax.set_title('Fold–Hopf separation: certified quadratic law at the Bautin point', fontsize=9.5, color=TEXT,
                 loc='left')
    # right: K(s) - kappa_H on three columns: the certified point enclosures at the
    # cell centres (s_c, E_c), uniform over E_y (radius about 1e-12, drawn as
    # markers), and the certified two-sided model of Theorem BA (4) over the
    # column, K - kappa_H in K_s(0; E) s + [m_c, M_c] s^2/2 on [0, s_C], with
    # K_s(0; E) = q (E_z - E_B), q in [q1, q2] (band)
    import numpy as np
    cols = sorted({r['E0'] for r in L['leaves']}, key=Fr)
    a = Fr(A['bautin']['E_B_direct'][0])
    El, Eh = (Fr(x) for x in A['bautin']['E_B_closed_form'])
    q1, q2 = iv(A['s_chart']['KsE_at_0'])
    pc = {Fr(c['E_z'][0]): c for c in A['s_chart']['per_column']}
    below = [c for c in cols if Fr(c) < a]
    pick = [(below[0], BLUE), ([c for c in cols if Fr(c) <= a][-1], ORANGE), (cols[-6], AQUA)]
    S_MAX = Fr(16, 10**5)
    for E0, colr in pick:
        rs = sorted([r for r in L['leaves'] if r['E0'] == E0], key=lambda r: Fr(r['s0']))
        E1 = Fr(rs[0]['E1'])
        c = pc[Fr(E0)]
        m_c, M_c = c['Kpp']
        sC = min(Fr(c['convex_block_end']), S_MAX)
        pr = [qq * dd for qq in (q1, q2) for dd in (Fr(E0) - Eh, E1 - El)]
        a_lo, a_hi = float(min(pr)), float(max(pr))
        ss = np.linspace(0, float(sC), 200)
        bx.fill_between(ss, a_lo * ss + m_c * ss ** 2 / 2, a_hi * ss + M_c * ss ** 2 / 2, color=colr,
                        alpha=0.18, linewidth=0, zorder=2)
        xs_, ys_ = [], []
        for r in rs:
            s0, s1 = Fr(r['s0']), Fr(r['s1'])
            if s0 >= S_MAX:
                break
            k = iv(r['K_centre'][5])
            xs_.append(float((s0 + s1) / 2))
            ys_.append(float((k[0] + k[1]) / 2 - KH[0]))
        bx.plot(xs_, ys_, linestyle='none', marker='o', markersize=3.6, color=colr, markeredgecolor='white',
                markeredgewidth=0.7, zorder=4, label='E_z ∈ [%.6f, %.6f]' % (float(Fr(E0)), float(E1)))
    bx.axhline(0, color=TEXT2, linewidth=0.8, zorder=2)
    bx.set_xlim(0, float(S_MAX))
    bx.set_ylim(-1.2e-7, 3.0e-7)
    style(bx)
    bx.set_xlabel('squared amplitude  s = ρ²', color=TEXT, fontsize=9)
    bx.set_ylabel('gain on the branch  K(s; E_z) − κ_H', color=TEXT, fontsize=9)
    bx.text(float(S_MAX) * 0.98, 0.1e-8, 'Hopf gain κ_H', color=TEXT2, fontsize=8, ha='right', va='bottom')
    bx.legend(loc='upper left', fontsize=7.5, frameon=False,
              title='markers: certified K at the cell centres\nbands: certified model K_s(0)s + [m, M]s²/2 on [0, s_C]',
              title_fontsize=7.5)
    bx.set_title('The fold moves into the Hopf point as E_z ↑ E_B (E_B ≈ %.7f)' % float(EB), fontsize=9.5,
                 color=TEXT, loc='left')
    fig.tight_layout()
    fig.savefig(out, facecolor='white')
    print('wrote', out)


def diagram(out=os.path.join(HERE, 'fig_bautin_diagram.png')):
    import numpy as np
    A = json.load(open(os.path.join(HERE, 'box_BA', 'assembly.json')))
    U = json.load(open(WU))
    El, Eh = (Fr(x) for x in A['bautin']['E_B_closed_form'])
    EB = (El + Eh) / 2
    k0 = KH[0]
    fig, ax = plt.subplots(figsize=(7.6, 4.6), dpi=200)
    X0, X1 = -8.2e-5, 8.2e-5
    Y0, Y1 = -1.0e-7, 3.0e-8
    rects = [(b['E_z'], b['kappa_F'], BLUE) for b in U['per_box'] if b['tag'] == 'B25']
    rects += [(c['E_z'], c['kappa_F'], ORANGE) for c in A['s_chart']['per_column'] if 'kappa_F' in c]
    for ez, kf, colr in rects:
        e0, e1 = iv(ez)
        f0, f1 = iv(kf)
        ax.add_patch(Rectangle((float(e0 - EB), float(f0 - k0)), float(e1 - e0), float(f1 - f0),
                               facecolor=colr, edgecolor='white', linewidth=0.8, zorder=3))
    cl, ch = (float(v) for v in iv(A['s_chart']['sep_constant']))
    xb = np.linspace(float(Fr(431041, 10**6) - EB), 0, 300)
    ax.fill_between(xb, -ch * xb ** 2, -cl * xb ** 2, color=ORANGE, alpha=0.18, linewidth=0, zorder=2)
    ax.axhline(0, color=TEXT2, linewidth=1.0, zorder=2)
    ax.axvline(float(Fr(431041, 10**6) - EB), color=GRID, linewidth=1.0, linestyle=(0, (2, 2)), zorder=1)
    ax.plot([0], [0], marker='o', markersize=8, color=TEXT, markeredgecolor='white', markeredgewidth=2, zorder=5)
    ax.set_xlim(X0, X1)
    ax.set_ylim(Y0, Y1)
    style(ax)
    ax.set_xlabel('gate width  E_z − E_B', color=TEXT, fontsize=9)
    ax.set_ylabel('gain  κ − κ_H', color=TEXT, fontsize=9)
    kw = dict(color=TEXT, fontsize=8)
    ax.text(-7.8e-5, 1.5e-8, '1 cycle (attracting)', ha='left', **kw)
    ax.text(4.0e-5, 1.5e-8, '1 cycle (attracting)', ha='left', **kw)
    ax.text(-7.8e-5, -2.6e-8, '2 cycles\n(saddle and attracting)', ha='left', va='center', **kw)
    ax.text(-3.0e-5, -8.2e-8, 'no cycle', ha='left', **kw)
    ax.text(4.0e-5, -4.0e-8, 'no cycle', ha='left', **kw)
    ax.text(1.5e-6, 2.0e-9, 'Bautin point', ha='left', va='bottom', **kw)
    ax.text(8.0e-5, -3.5e-9, 'Hopf surface κ = κ_H', color=TEXT2, fontsize=8, ha='right', va='top')
    ax.text(float(Fr(431041, 10**6) - EB) + 1e-6, Y0 + 4e-9, 'U₂₁ | Bautin box', color=TEXT2, fontsize=7.5,
            ha='center', va='bottom')
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(facecolor=BLUE, label='certified fold enclosure, width box B25'),
                       Patch(facecolor=ORANGE, label='certified fold enclosure, s-chart column'),
                       Patch(facecolor=ORANGE, alpha=0.18, label='certified uniform bound (Theorem BA)')],
              loc='lower right', fontsize=7.5, frameon=False)
    ax.set_title('Bifurcation diagram at the Bautin point: certified fold surface and cycle counts', fontsize=9.5,
                 color=TEXT, loc='left')
    fig.tight_layout()
    fig.savefig(out, facecolor='white')
    print('wrote', out)


def mechanism(out=os.path.join(HERE, 'fig_bautin_mechanism.png')):
    import math
    from flint import arb
    G = json.load(open(os.path.join(HERE, 'l1_structure.json')))
    ints = G['exact_coefficients']['integers']
    fac = 78 * math.sqrt(26) / 1498181485
    c = [fac * k for k in ints]
    ks = 135 / 26
    # rigorous bound on |l1 - closed form|: sum of the perturbation radii times sup|term|,
    # |a| <= kappa_H (2u/sinh 2u <= 1), |b| <= 2 kappa_H (u/cosh u)^2 <= 8 kappa_H/e^2 (cosh u >= e^u/2, u e^-u <= 1/e)
    rad = [arb(t.split('+/-')[1].strip(' ]')) for t in G['perturbation']]
    kh = arb(135) / 26 + arb('1e-13')
    sup_a, sup_b = kh, 8 * kh / arb(1).exp() ** 2
    bound = (rad[0] + rad[1] * sup_a + rad[2] * sup_a ** 2 + rad[3] * sup_b).upper()
    # outward: round the bound up to two significant digits
    bf = float(bound.mid()) + float(bound.rad())
    ex = math.floor(math.log10(bf))
    bnd_txt = '%.1f·10%s' % (math.ceil(bf / 10 ** ex * 10) / 10, ''.join('⁻⁰¹²³⁴⁵⁶⁷⁸⁹'[0 if ch == '-' else int(ch) + 1]
                                                                    for ch in str(ex)))

    def parts(ez):
        u = 1 / ez
        a = ks * 2 * u / math.sinh(2 * u)
        b = -2 * ks * u * u / math.cosh(u) ** 2
        return c[0], c[1] * a + c[2] * a * a, c[3] * b
    EBs = float(G['G5']['E_B_star'].strip('[').split()[0])
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11.5, 4.6), dpi=200, gridspec_kw=dict(width_ratios=[1.35, 1]))
    xs = [0.08 * (12.5 / 0.08) ** (i / 1200) for i in range(1201)]
    P = [parts(x) for x in xs]
    series = [(BLUE, 'c₀ (bilinear coupling)', [p[0] for p in P], 1.6),
              (ORANGE, 'c₁a + c₂a² (gate slope)', [p[1] for p in P], 1.6),
              (AQUA, 'c₃b (gate curvature)', [p[2] for p in P], 1.6),
              (TEXT, 'l₁ (sum)', [sum(p) for p in P], 2.4)]
    style(ax)
    ax.set_xscale('log')
    ax.axhline(0, color=TEXT2, linewidth=0.8, zorder=1)
    ax.axvline(EBs, color=TEXT2, linewidth=0.9, linestyle=(0, (4, 3)), zorder=1)
    for col, lab, ys, lw in series:
        ax.plot(xs, ys, color=col, linewidth=lw, zorder=3, solid_capstyle='round')
        ax.annotate(lab, (xs[-1], ys[-1]), xytext=(6, 0), textcoords='offset points', va='center',
                    fontsize=8, color=TEXT)
    ax.annotate('E_B* ≈ %.7f' % EBs, (EBs, 0.62), xytext=(5, 0), textcoords='offset points', fontsize=8,
                color=TEXT)
    ax.set_xlim(0.08, 12.5)
    ax.set_ylim(-0.95, 0.72)
    ax.set_xlabel('z-gate width E_z (logarithmic)', fontsize=8.5, color=TEXT)
    ax.set_ylabel('contribution to l₁ on the Hopf surface', fontsize=8.5, color=TEXT)
    ax.set_title('Why l₁ changes sign once: the gate curvature cancels the bilinear coupling', fontsize=9.5,
                 color=TEXT, loc='left')
    ax.spines['right'].set_visible(False)
    fig.subplots_adjust(right=0.98)
    # right: l1 near E_B
    style(bx)
    zs = [0.40 + 0.06 * i / 600 for i in range(601)]
    ls = [sum(parts(z)) for z in zs]
    N = (431041e-6, 4312e-4)
    bx.axvspan(*N, color=ORANGE, alpha=0.25, linewidth=0, zorder=1)
    bx.axhline(0, color=TEXT2, linewidth=0.8, zorder=1)
    bx.plot(zs, ls, color=TEXT, linewidth=2.4, zorder=3, solid_capstyle='round')
    l43 = sum(parts(0.43))
    bx.plot([0.43], [l43], marker='o', markersize=6, color=BLUE, markeredgecolor='white', markeredgewidth=1.5,
            zorder=4)
    bx.annotate('E_z = 43/100: l₁ ≈ %.5f' % l43, (0.43, l43), xytext=(-10, -24), textcoords='offset points',
                fontsize=8, color=TEXT, ha='right')
    bx.plot([EBs], [0], marker='o', markersize=6, color=TEXT, markeredgecolor='white', markeredgewidth=1.5,
            zorder=4)
    bx.annotate('Bautin point E_B*', (EBs, 0), xytext=(8, 8), textcoords='offset points', fontsize=8, color=TEXT)
    bx.annotate('E_z range N of the\nBautin box (shaded)', ((N[0] + N[1]) / 2, 0.03), xytext=(0.4365, 0.045),
                fontsize=8, color=TEXT, va='center',
                arrowprops=dict(arrowstyle='-', color=TEXT2, linewidth=0.8, shrinkA=2, shrinkB=0))
    bx.annotate('subcritical side (l₁ > 0)', (0.4015, -0.092), fontsize=8, color=TEXT2)
    bx.annotate('supercritical side (l₁ < 0)', (0.4405, 0.088), fontsize=8, color=TEXT2)
    bx.set_xlim(0.40, 0.46)
    bx.set_xlabel('z-gate width E_z', fontsize=8.5, color=TEXT)
    bx.set_ylabel('l₁', fontsize=8.5, color=TEXT)
    bx.set_title(('Near the Bautin width: slope dl₁/dE_z ≈ %.4f' % float(G['at_E_B']['dl1_dEz'].strip('[').split()[0])
                  ).replace('-', '−'), fontsize=9.5, color=TEXT, loc='left')
    fig.text(0.01, 0.005, 'Closed form of Proposition G at the idealized y-gate data; for every E_y in (0, 23/50] the '
             "system's l₁ differs from it by less than %s. Illustration of a certified formula; the "
             'certified zero is E_B* ± 10⁻³⁸ (shift with E_y below 5.3·10⁻¹⁵).' % bnd_txt, fontsize=7, color=TEXT2)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(out, facecolor='white')
    print('wrote', out, 'perturbation bound', bound.str(3), 'quoted', bnd_txt)


if __name__ == '__main__':
    if sys.argv[1:] == ['mechanism']:
        mechanism()
    else:
        main()
        diagram()
        mechanism()
