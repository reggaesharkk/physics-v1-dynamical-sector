# Cycle count, fold surface and Hopf surface over boxes of gate widths

Branch `research/three-parameter-bifurcation-classification`, based on
`8396f69` (Theorem S2, Corollary FH, Proposition W; draft PR #10). Nothing
in `research/slab`, `research/global-closure` or `research/hopf` is modified;
every new file is in this directory or in `.github/workflows/width-box.yml`.

* Mathematics: [WIDTHS.md](WIDTHS.md) (κ-reduction, Lemma H-κ, Lemma
  K-mono-W, chart cells over a width box, Lemma U, Theorems W1–W4 and W8–W25,
  Corollaries W-U and W-U3 to W-U21, Proposition W-ext, E_y sensitivity, the
  Proposition W box and the widths above it).
* Report with exact numbers: [REPORT.md](REPORT.md).
* Machine-readable decisions: [ACCEPTANCE.json](ACCEPTANCE.json); evidence
  manifest: [SHA256SUMS](SHA256SUMS); history: [CHRONOLOGY.md](CHRONOLOGY.md);
  failed approaches: [FAILED.md](FAILED.md); audit: [AUDIT.md](AUDIT.md).
* Figure: [fig_widths.png](fig_widths.png) (`figures_w.py`).

## Result

Put t = tanh(1/E_z) and κ = e·t. The certified region is
U₂₁ = [2/5, 23/50] × [429/1000, 431041/1000000] = W ∪ B23 ∪ B24 ∪ B25
(**Corollary W-U21**, COMPUTER-ASSISTED CERTIFIED): the Proposition W box W
and three boxes above it, up to E_z = 431041/1000000, about 6.6·10⁻⁵ below
the Bautin width E_B ≈ 0.4311067. Above W: B23 = [2/5, 23/50] ×
[431/1000, 86203/200000], **Theorem W23**, κ-slab [5.1923058, 5.1923104];
B24 = [2/5, 23/50] × [86203/200000, 107757/250000], **Theorem W24**,
[5.1923058, 5.1923104]; B25 = [2/5, 23/50] × [107757/250000,
431041/1000000], **Theorem W25**, [5.1923059, 5.1923104]; their Hopf points
are nondegenerate by **Proposition W-ext** (`nf_box_ext.py`). On U₂₁ the
fold surface is one C¹ function with κ_F ∈ [5.192245168379,
5.192307632572], face enclosures κ_F(E_y, 431/1000) ∈ [5.192307532971,
5.192307533511], κ_F(E_y, 86203/200000) ∈ [5.192307574959,
5.192307575244] and κ_F(E_y, 107757/250000) ∈ [5.192307606099,
5.192307606296], and κ_H − κ_F ∈ [5.973·10⁻⁸, 6.2524·10⁻⁵],
e_H − e_F ∈ [6.090·10⁻⁸, 6.3718·10⁻⁵], strictly positive: bistability holds
at every width of U₂₁.

Within U₂₁, the whole
Proposition W box W = [2/5, 23/50] × [429/1000, 431/1000] =
U₁₈ = B12 ∪ B11 ∪ B10 ∪ B9 ∪ B8 ∪ B2 ∪ B3 ∪ B4 ∪ B13 ∪ B14 ∪ B15 ∪ B16 ∪ B17 ∪
B18 ∪ B19 ∪ B20 ∪ B21 ∪ B22 (**Corollary W-U18**, COMPUTER-ASSISTED
CERTIFIED): for every width in W the classification below holds over the
κ-slab of its box, and the fold lies strictly below the Hopf surface at
every width of W (B22 = [2/5, 23/50] × [43099/100000, 431/1000],
**Theorem W22**: [5.1923057, 5.1923104]; B21 = [2/5, 23/50] ×
[43097/100000, 43099/100000], **Theorem W21**: [5.1923056, 5.1923104];
B20 = [2/5, 23/50] ×
[21547/50000, 43097/100000], **Theorem W20**: [5.1923055, 5.1923104];
B19 = [2/5, 23/50] × [43091/100000,
21547/50000], **Theorem W19**: [5.1923053, 5.1923104]; B18 = [2/5, 23/50] × [43087/100000,
43091/100000], **Theorem W18**: [5.1923051, 5.1923104]; B17 = [2/5, 23/50] × [21541/50000,
43087/100000], **Theorem W17**: [5.1923047, 5.1923104]; B16 = [2/5, 23/50] × [10769/25000,
21541/50000], **Theorem W16**: [5.1923042, 5.1923104]; B15 = [2/5, 23/50] × [10767/25000,
10769/25000], **Theorem W15**: [5.1923034, 5.1923104]; B14 = [2/5, 23/50] ×
[21529/50000, 10767/25000], **Theorem W14**:
[5.192302, 5.1923104]; B13 = [2/5, 23/50] × [21523/50000, 21529/50000], **Theorem W13**:
[5.1923, 5.1923104]; B12 = [2/5, 23/50] ×
[429/1000, 4291/10⁴], **Theorem W12**: [5.192241, 5.1923104]; B11 = [2/5, 23/50] ×
[4291/10⁴, 4293/10⁴], **Theorem W11**: [5.192247, 5.1923104]; B10 =
[2/5, 23/50] × [4293/10⁴, 859/2000], **Theorem W10**: [5.192258, 5.1923104];
B9 = [2/5, 23/50] × [859/2000, 4297/10⁴], **Theorem W9**: [5.192268,
5.1923104]; B8 = [2/5, 23/50] × [4297/10⁴, 4299/10⁴], **Theorem W8**:
[5.192277, 5.1923104]; B2: [5.192286, 5.1923104]; B3 = [2/5, 23/50] ×
[4301/10⁴, 4303/10⁴], **Theorem W3**: [5.192292, 5.1923104]; B4 =
[2/5, 23/50] × [4303/10⁴, 21523/50000], **Theorem W4**: [5.192296,
5.1923104]); the fold surface is one C¹ function on W with κ_F ∈
[5.192245168379, 5.192307533511] and face enclosures κ_F(E_y, 4291/10⁴) ∈
[5.192250927612, 5.192250989129], κ_F(E_y, 4293/10⁴) ∈
[5.192261657092, 5.192261721322], κ_F(E_y, 859/2000) ∈ [5.192271265807,
5.192271325813], κ_F(E_y, 4297/10⁴) ∈ [5.192279753705, 5.192279812855],
κ_F(E_y, 4299/10⁴) ∈ [5.192287120352, 5.192287174908],
κ_F(E_y, 4301/10⁴) ∈ [5.192293360214, 5.192293409695] and
κ_F(E_y, 4303/10⁴) ∈ [5.192298483803, 5.192298524904],
κ_F(E_y, 21523/50000) ∈ [5.192301774124, 5.192301801454] and
κ_F(E_y, 21529/50000) ∈ [5.192303770595, 5.192303784328] and
κ_F(E_y, 10767/25000) ∈ [5.192305118828, 5.192305128408] and
κ_F(E_y, 10769/25000) ∈ [5.192305993806, 5.192306000835] and
κ_F(E_y, 21541/50000) ∈ [5.192306531531, 5.192306536519] and
κ_F(E_y, 43087/100000) ∈ [5.192306902055, 5.192306905355] and
κ_F(E_y, 43091/100000) ∈ [5.192307148127, 5.192307149494] and
κ_F(E_y, 21547/50000) ∈ [5.192307301624, 5.192307302827] and
κ_F(E_y, 43097/100000) ∈ [5.192307430097, 5.192307430826] and
κ_F(E_y, 43099/100000) ∈ [5.192307501714, 5.192307502086]; and κ_H − κ_F ∈
[1.5879·10⁻⁷, 6.2524·10⁻⁵], e_H − e_F ∈ [1.6189·10⁻⁷, 6.3718·10⁻⁵] on W,
strictly positive and decreasing toward the Bautin width. In detail, over the width box
B2 = [2/5, 23/50] × [4299/10⁴, 4301/10⁴] and the κ-slab
[5.192286, 5.1923104] (**Theorem W2**, COMPUTER-ASSISTED CERTIFIED; B2
contains the smaller box B1 = [2/5, 23/50] × [42999/10⁵, 43001/10⁵] of
**Theorem W1**, which has sharper bounds):

* the Hopf surface is κ_H(E_y) ∈ [135/26, 135/26 + 10⁻¹³], independent of
  E_z (Lemma H-κ, PROVED);
* there is a fold surface κ_F(E_y, E_z) ∈ [5.192287120352, 5.192293409695]
  (over B1: [5.192290103558, 5.192290739010]), C¹ in E_z with
  dκ_F/dE_z ∈ [0.024567, 0.038038] (B1: [0.029760, 0.032572]);
* the separation is strictly positive: κ_H − κ_F ∈ [1.4282·10⁻⁵, 2.0572·10⁻⁵]
  and e_H − e_F ∈ [1.4557·10⁻⁵, 2.0970·10⁻⁵] over B2
  (B1: [1.6953·10⁻⁵, 1.7589·10⁻⁵] and [1.7280·10⁻⁵, 1.7928·10⁻⁵]);
* in the closed nonnegative octant there are exactly 0 / 1 / 2 / 1
  nonconstant periodic orbits for κ below / at / between / at-or-above the
  fold and Hopf surfaces, all on one certified branch from the Hopf point:
  a saddle family (subcritical Hopf branch) and an attracting family joined
  at a quadratic fold, with the stability types of Corollary FH and no other
  component.

In the chart the y-gate is saturated, so κ_F depends on E_y only through
CP = sech²(p_y/E_y) ≤ 3.2·10⁻¹⁵; its E_y-sensitivity at E_z = 43/100 is
certified separately (`ey_fold.py`). Toward the Bautin width
E_B ≈ 0.4311067, just above W, the separation follows
κ_H − κ_F ≈ 14.09 (E_B − E_z)² in floating-point continuation (NUMERICALLY
SUPPORTED); the certified bounds above are consistent with it. Not
covered: widths outside U₂₁ (in particular E_z ∈ (431041/1000000, E_B],
which no finite number of boxes of this kind reaches), gains outside the
κ-slab of each box, and a remainder bound for the truncated normal form
(REPORT.md §10).

## Files

| file | role |
|---|---|
| `widths.py`, `wcore.py`, `wpath.py` | width box from `WIDTH_BOX`, module order, pinned floating point |
| `rigorous_return.py`, `rr4.py`, `c2flow.py`, `c2blow.py`, `c2eps.py`, `kbox.py`, `predictor.py`, `graphnum.py` | width-parameterised copies of the validated integrators (E_z, and E_y in the physical charts, as constant states) |
| `wconfig.py`, `wslab.py` | box tags, κ-slabs, absorbing box, installation on the reused drivers |
| `hopf_surface.py` | Hopf surface bounds (Arb) |
| `nf_box_ext.py`, `nf_ext.json` | Proposition W-ext: Hopf nondegeneracy on [2/5, 23/50] × [431/1000, 43106/100000] (Arb, function `piece` of `../hopf/nf_box.py`) |
| `wcone.py`, `wexterior.py`, `wext.py`, `wcells.py` | zone P− cone, exterior strips, physical cells over the box |
| `wchart.py`, `wjoins.py`, `wfloquet.py` | chart cells, joins, trace/determinant bounds |
| `wassemble.py`, `derived_w.py`, `margins_w.py` | exact assembly; derived bounds in e; robustness margins (report only) |
| `wunion.py`, `negative_tests_union.py`, `union/` | exact composition of adjacent boxes (B2 ∪ B3, B2 ∪ B3 ∪ B4, and these with B8, B9, B10, B11, B12, B13, B14, B15, B16, B17, B18, B19, B20, B21, B22, B23, B24, B25 added in turn) and its negative controls |
| `run_box.sh` | the certificate stages of one box in order, resumable |
| `post_box.sh` | the steps after the certificates of one box: exact assembly, derived bounds, margins, negative controls, Lean, sampled replay |
| `audit_decimals.py` | checks that every decimal bound quoted in WIDTHS.md, REPORT.md and README.md is rounded outward from the exact certificate values (`FAILED.md` W18) |
| `ey_fold.py` | E_y-sensitivity of the fold at E_z = 43/100 |
| `verify_w.py`, `negative_tests_w.py` | complete or sampled replays; negative controls |
| `selftest/p0_chart.py` | comparison with the S2 chain ledgers at E = 43/100 |
| `survey/fold_survey.py` | floating-point fold survey over the W box (no proof weight) |
| `formal/` | Lean bookkeeping of the B1–B4 and B8–B25 ledgers (`WLedger.lean`, `WLedgerB2.lean`, …, `WLedgerB25.lean`) |
| `make_acceptance_w.py` | ACCEPTANCE.json |
| `box_<tag>/` | ledgers, results and logs per box |

## Reproduction

Pinned libraries: `python-flint==0.9.0 numpy==2.5.3 scipy==1.18.1
mpmath==1.4.1`, Python 3.13; floating point pinned by `../slab/fpenv.py`
(loaded by `wpath.py`). Box tag from `BOX_TAG` (default B1). Every long run
resumes from its `*_results.jsonl`.

```bash
python hopf_surface.py
```
```bash
for k in 0 1 2 3; do PROCS=4 PART=$k python wcone.py; done
```
```bash
PROCS=4 python wexterior.py
```
```bash
PROCS=4 python wcells.py
```
```bash
PROCS=4 python wchart.py run
```
```bash
PROCS=4 python wjoins.py && PROCS=4 python wfloquet.py
```
```bash
python wassemble.py && python derived_w.py && python margins_w.py && python negative_tests_w.py
```
```bash
python wunion.py B2 B3 && python negative_tests_union.py B2 B3
```
```bash
python wunion.py B2 B3 B4 && python negative_tests_union.py B2 B3 B4
```
```bash
python wunion.py B8 B2 B3 B4 && python negative_tests_union.py B8 B2 B3 B4
```
```bash
python wunion.py B9 B8 B2 B3 B4 && python negative_tests_union.py B9 B8 B2 B3 B4
```
```bash
python wunion.py B10 B9 B8 B2 B3 B4 && python negative_tests_union.py B10 B9 B8 B2 B3 B4
```
```bash
python wunion.py B11 B10 B9 B8 B2 B3 B4 && python negative_tests_union.py B11 B10 B9 B8 B2 B3 B4
```
```bash
python wunion.py B12 B11 B10 B9 B8 B2 B3 B4 && python negative_tests_union.py B12 B11 B10 B9 B8 B2 B3 B4
```
```bash
python wunion.py B12 B11 B10 B9 B8 B2 B3 B4 B13 && python negative_tests_union.py B12 B11 B10 B9 B8 B2 B3 B4 B13
```
```bash
python wunion.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 && python negative_tests_union.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14
```
```bash
python wunion.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15 && python negative_tests_union.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15
```
```bash
python wunion.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15 B16 && python negative_tests_union.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15 B16
```
```bash
python wunion.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15 B16 B17 && python negative_tests_union.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15 B16 B17
```
```bash
python wunion.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15 B16 B17 B18 && python negative_tests_union.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15 B16 B17 B18
```
```bash
python wunion.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15 B16 B17 B18 B19 && python negative_tests_union.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15 B16 B17 B18 B19
```
```bash
python wunion.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15 B16 B17 B18 B19 B20 && python negative_tests_union.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15 B16 B17 B18 B19 B20
```
```bash
python wunion.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15 B16 B17 B18 B19 B20 B21 && python negative_tests_union.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15 B16 B17 B18 B19 B20 B21
```
```bash
python wunion.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15 B16 B17 B18 B19 B20 B21 B22 && python negative_tests_union.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15 B16 B17 B18 B19 B20 B21 B22
```
```bash
python wunion.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15 B16 B17 B18 B19 B20 B21 B22 B23 && python negative_tests_union.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15 B16 B17 B18 B19 B20 B21 B22 B23
```
```bash
python wunion.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15 B16 B17 B18 B19 B20 B21 B22 B23 B24 && python negative_tests_union.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15 B16 B17 B18 B19 B20 B21 B22 B23 B24
```
```bash
python wunion.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15 B16 B17 B18 B19 B20 B21 B22 B23 B24 B25 && python negative_tests_union.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15 B16 B17 B18 B19 B20 B21 B22 B23 B24 B25
```
```bash
python nf_box_ext.py
```
```bash
python audit_decimals.py
```
```bash
PROCS=3 python ey_fold.py run && python ey_fold.py assemble
```
```bash
python verify_w.py chart --all --procs 4
```
```bash
cd formal && for b in B1 B2 B3 B4 B8 B9 B10 B11 B12 B13 B14 B15 B16 B17 B18 B19 B20 B21 B22 B23 B24 B25; do BOX_TAG=$b python gen_ledger_w.py; done && lake build && for a in AxiomsW AxiomsWB2 AxiomsWB3 AxiomsWB4 AxiomsWB8 AxiomsWB9 AxiomsWB10 AxiomsWB11 AxiomsWB12 AxiomsWB13 AxiomsWB14 AxiomsWB15 AxiomsWB16 AxiomsWB17 AxiomsWB18 AxiomsWB19 AxiomsWB20 AxiomsWB21 AxiomsWB22 AxiomsWB23 AxiomsWB24 AxiomsWB25; do lake env lean $a.lean; done
```
```bash
python make_acceptance_w.py B1 B2 B3 B4 B8 B9 B10 B11 B12 B13 B14 B15 B16 B17 B18 B19 B20 B21 B22 B23 B24 B25
```
```bash
python figures_w.py B1 B2 B3 B4 B8 B9 B10 B11 B12 B13 B14 B15 B16 B17 B18 B19 B20 B21 B22 B23 B24 B25
```

`BOX_TAG=B3 ./run_box.sh` runs the certificate stages of one box in order
(Hopf surface, cone parts, exterior, cells, chart, Floquet, joins), resuming
after an interruption. For box B2, B3 or B4 prefix the commands with `BOX_TAG=B2` (five cone parts,
`PART=0..4`), `BOX_TAG=B3` or `BOX_TAG=B4` (four cone parts). Costs for B1: chart 6.4 CPU-h, exterior 1.0 CPU-h, cells
0.6 CPU-h, joins 1.0 CPU-h, the rest minutes. For B2: chart 9.9 CPU-h,
exterior 1.4 CPU-h, joins 1.4 CPU-h, cells 0.3 CPU-h, cone 0.3 CPU-h. For B3:
chart 11.8 CPU-h, exterior 3.0 CPU-h, joins 1.2 CPU-h, cells 0.5 CPU-h,
cone 0.3 CPU-h. For B4: chart 11.6 CPU-h, exterior 4.0 CPU-h, joins 29 min
wall on 4 workers, cells 0.7 CPU-h, cone 0.4 CPU-h. For B8 (seven cone
parts): chart 13.2 CPU-h, exterior 3.5 CPU-h, joins 28 min wall on 4
workers, cells 0.7 CPU-h, cone 8 min wall. For B9 (nine cone parts):
chart 10.4 CPU-h, exterior 3.1 CPU-h, joins 28 min wall, cells 1.4 CPU-h,
cone 14 min wall. For B10 (eleven cone parts, chart to δ ≤ 0.0791):
chart 10.8 CPU-h, exterior 2.3 CPU-h, joins 25 min wall, cells 1.5 CPU-h,
cone 17 min wall. For B11 (thirteen cone parts, chart to δ ≤ 0.1101):
chart 10.9 CPU-h, exterior 2.5 CPU-h, joins 29 min wall, cells 28 s,
cone 15 min wall. For B12 (fourteen cone parts, chart to δ ≤ 0.1101):
chart 9.8 CPU-h, exterior 2.7 CPU-h, joins 28 min wall, cells 27 s, cone
18 min wall. For B13 (three cone parts): chart 12.6 CPU-h, exterior
3.8 CPU-h, joins 29 min wall, cells 0.9 CPU-h, cone 5 min wall. For B14 (two
cone parts): chart 12.6 CPU-h, exterior 3.5 CPU-h, joins 24 min wall (first
run) and 49 min wall (second run, after `FAILED.md` W20, sharing the
machine), cells 0.7 CPU-h, cone 4 min wall. For B15 (two cone parts): chart
11.5 CPU-h, exterior 5.1 CPU-h, joins 20 min wall, cells 0.9 CPU-h, cone
3 min wall. For B16 (two cone parts): chart 13.0 CPU-h, exterior 2.4 CPU-h,
joins 21 min wall, cells 1.0 CPU-h, cone 3 min wall. For B17 (two cone
parts): chart 12.3 CPU-h, exterior 2.1 CPU-h, joins 25 min wall, cells
1.1 CPU-h, cone 3 min wall. For B18 (two cone parts): chart 12.5 CPU-h,
exterior 2.7 CPU-h, joins 20 min wall, cells 1.3 CPU-h, cone 3 min wall.
For B19 (two cone parts): chart 10.6 CPU-h, exterior 2.0 CPU-h, joins
20 min wall, cells 1.2 CPU-h, cone 2 min wall. For B20 (two cone parts):
chart 11.2 CPU-h, exterior 2.3 CPU-h, joins 21 min wall, cells 1.3 CPU-h,
cone 3 min wall. For B21 (two cone parts): chart 12.0 CPU-h, exterior
2.4 CPU-h, joins 23 min wall, cells 1.9 CPU-h, cone 2 min wall. For B22
(two cone parts): chart 11.0 CPU-h, exterior 3.0 CPU-h, joins 23 min wall,
cells 2.1 CPU-h, cone 3 min wall. The eighteen boxes of W took about
330 CPU-hours in all. For B23 (two cone parts): chart 14.3 CPU-h, exterior
2.6 CPU-h, joins 26 min wall, cells 2.1 CPU-h, cone 3 min wall. For B24
(two cone parts, refined initial chart grid): chart 12.2 CPU-h, exterior
3.2 CPU-h, joins 29 min wall, cells 2.4 CPU-h, cone 3 min wall. For B25
(two cone parts, refined initial chart grid): chart 15.4 CPU-h, exterior
3.8 CPU-h, joins 37 min wall, cells 4.3 CPU-h, cone 4 min wall. The three
boxes above W took about 67 CPU-hours. `BOX_TAG=B8 ./post_box.sh` runs
the steps after the certificates (exact assembly, derived bounds, margins,
negative controls, Lean export and kernel check, a seeded sampled replay).
