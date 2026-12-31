"""Redraw the manuscript figures from the research figure scripts, with the
manuscript's own result numbers and the certified Bautin width.

Each research script is read unchanged, a fixed list of label replacements is
applied (every replacement must match), the output path is redirected to
../figs, and the result runs with the research directory as its home, so the
plotted data are read from the same certified records as before.  Only text
labels, the Bautin-width marker of the widths figure and the output paths
differ from the research figures.

Usage (from the repository root or anywhere):
    python manuscript/cycle-classification/figsrc/redraw_figures.py
Requires matplotlib, numpy and python-flint 0.9.0; the Inter font is used
when installed.
"""
import os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
RES = os.path.join(ROOT, 'research')
FIGS = os.path.abspath(os.path.join(HERE, '..', 'figs'))

PINNED = {
    'OPENBLAS_CORETYPE': 'Haswell', 'OPENBLAS_NUM_THREADS': '1', 'OMP_NUM_THREADS': '1',
    'NPY_DISABLE_CPU_FEATURES': 'X86_V4 AVX512F AVX512CD AVX512_SKX AVX512_CLX AVX512_CNL AVX512_ICL AVX512_SPR',
}

JOBS = [
    # (research script, argv, [(old, new), ...])
    ('global-closure/figures_exterior.py', [], [
        ("label=\"no attractor point (Lemma K')\"", "label='no attractor point (a-priori bound)'"),
        ("label='Theorem D (this stage)'", "label='exterior strips'"),
        ("label='Theorem B'", "label='outer band'"),
        ("label='Theorem A'", "label='inner bands'"),
        ("os.path.join(HERE, 'fig_exterior.png')", "os.path.join(FIGS, 'coverage.png')"),
    ]),
    ('hopf/figures_s2.py', [], [
        ("'Theorem S',", "'first slab (fold)',"),
        ("'Theorem S2',", "'second slab (Hopf point)',"),
        ("label='quadratic jet of Proposition H (illustration)'", "label='quadratic jet at the Hopf point (illustration)'"),
        ("from the equilibrium, s = p_y − y'", "from the equilibrium, δ = p_y − y'"),
        ("os.path.join(HERE, 'fig_fold_hopf.png')", "os.path.join(FIGS, 'fold_hopf.png')"),
    ]),
    ('widths/figures_w.py', ['B1', 'B2', 'B3', 'B4', 'B8', 'B9', 'B10', 'B11', 'B12', 'B13', 'B14', 'B15', 'B16',
                             'B17', 'B18', 'B19', 'B20', 'B21', 'B22', 'B23', 'B24', 'B25'], [
        ("'certified fold enclosure over box B1 (inside B2)'", "'certified fold enclosure over a smaller test box'"),
        ("'certified fold enclosures, one per box (labelled)'", "'certified fold enclosures, one per width box'"),
        ("        ax.annotate(t, corner,", "        if t == 'B1': ax.annotate('test box', corner,"),
        ("ax.axvline(0.4311067,", "ax.axvline(0.43110601,"),
        ("'Fold and Hopf surfaces over the Proposition W box and above it'",
         "'Fold and Hopf surfaces over the 21 width boxes of U\u2082\u2081'"),
        ("'Certified chart branch, uniform over box %s' % big", "'Certified chart branch, uniform over one width box'"),
        ("os.path.join(HERE, 'fig_widths.png')", "os.path.join(FIGS, 'widths.png')"),
    ]),
    ('bautin/figures_b.py', [], [
        ("'width boxes B12–B25\\n(Corollary W-U21)'", "'width boxes\\n(Theorem 4)'"),
        ("label='certified uniform bound (Theorem BA)'", "label='certified uniform bound (Theorem 10)'"),
        ("label='certified limit (Theorem L)'", "label='certified limit (Theorem 10)'"),
        ("label='certified fold enclosure, width box B25'", "label='certified fold enclosure, last width box'"),
        ("'Closed form of Proposition G at", "'Closed form of Proposition 8 at"),
        ("os.path.join(HERE, 'fig_bautin.png')", "os.path.join(FIGS, 'bautin_separation.png')"),
        ("os.path.join(HERE, 'fig_bautin_diagram.png')", "os.path.join(FIGS, 'bautin_diagram.png')"),
        ("os.path.join(HERE, 'fig_bautin_mechanism.png')", "os.path.join(FIGS, 'bautin_mechanism.png')"),
    ]),
]

RUNNER = r'''
import sys, os
script, figs = sys.argv[1], sys.argv[2]
code = sys.stdin.read()
sys.argv = [script] + sys.argv[3:]
sys.path.insert(0, os.path.dirname(script))
import matplotlib
matplotlib.use('Agg')
from matplotlib import font_manager
if any(f.name == 'Inter' for f in font_manager.fontManager.ttflist):
    matplotlib.rcParams['font.family'] = ['Inter', 'DejaVu Sans']
g = {'__name__': '__main__', '__file__': script, 'FIGS': figs}
exec(compile(code, script, 'exec'), g)
'''


def main():
    for rel, argv, reps in JOBS:
        path = os.path.join(RES, rel)
        src = open(path, encoding='utf-8').read()
        for old, new in reps:
            n = src.count(old)
            if n == 0:
                raise SystemExit('%s: replacement not found: %r' % (rel, old))
            src = src.replace(old, new)
        if 'os.path.join(HERE, \'fig_' in src:
            raise SystemExit('%s: an output path still points into research/' % rel)
        env = dict(os.environ, **PINNED)
        r = subprocess.run([sys.executable, '-c', RUNNER, path, FIGS] + argv, input=src, text=True, env=env,
                           cwd=os.path.dirname(path))
        if r.returncode:
            raise SystemExit('%s failed' % rel)
        print('redrawn from', rel)


if __name__ == '__main__':
    main()
