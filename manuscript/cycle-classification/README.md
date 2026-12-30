# Manuscript: exact cycle counts from the fold to the Bautin point

`paper.pdf` is a 14-page plain-English account of the computer-assisted
classification of periodic orbits in the soft-wall feedback system of this
repository: two cycles at one gain, the fold and Hopf thresholds at gate
widths 0.43, the classification over two gate widths, and the Bautin point.

| File | Content |
|---|---|
| `paper.typ` | source (Typst) |
| `refs.yml` | bibliography (Hayagriva) |
| `figs/` | figures: `phase.png` copied unchanged; the other six redrawn by `figsrc/redraw_figures.py` |
| `figsrc/redraw_figures.py` | redraws six figures from the research figure scripts and records, with the manuscript's result numbers in the labels and the certified Bautin width |
| `paper.pdf` | compiled manuscript |

Build (Typst 0.13 or later, or the `typst` Python package):

```bash
typst compile paper.typ
```

The statements and numbers are taken from the certified records of the
research branches named in Section 12 of the paper; the final stage is
`research/bautin-unfolding-closure` at commit `efce7fb`. Figure sources (the
research figure and the script that `figsrc/redraw_figures.py` reuses; only
text labels, the Bautin-width marker of `widths.png` and the output paths differ):

| Figure | Source |
|---|---|
| `figs/phase.png` | `research/global-closure/fig_phase.png` |
| `figs/coverage.png` | `research/global-closure/fig_exterior.png` |
| `figs/fold_hopf.png` | `research/hopf/fig_fold_hopf.png` |
| `figs/widths.png` | `research/widths/fig_widths.png` |
| `figs/bautin_mechanism.png` | `research/bautin/fig_bautin_mechanism.png` |
| `figs/bautin_diagram.png` | `research/bautin/fig_bautin_diagram.png` |
| `figs/bautin_separation.png` | `research/bautin/fig_bautin.png` |

© 2026 Prince Upadhyay. All Rights Reserved. Research preprint.
