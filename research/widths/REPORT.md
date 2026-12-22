# Report: quantitative three-parameter bifurcation classification

## 1. Baseline and scope

* Branch `research/three-parameter-bifurcation-classification`, created from
  `8396f6935ff1882d2ef7d2861d5114543492d724`
  (`research/fold-hopf-global-classification`, draft PR #10; CI runs
  50530191114 and 50530235362). Theorem S, Corollary 9.1, Theorem S2,
  Corollary FH, Propositions H and W and all their ledgers are used
  unchanged; nothing under `research/slab`, `research/global-closure` or
  `research/hopf` is modified.
* Not used and not modified: the Floquet closure of the coefficient-20
  configuration (`research/floquet-final-assurance-7bb6f13`, PR #11, accepted
  at `f0db748`), `research/floquet-formal-v47`,
  `research/floquet-formal-recovery-v46`. No statement about the
  coefficient-20 configuration is made or transferred.
* System, for gate widths (E_y, E_z) > 0 and gain e > 0:
  x′ = z(1−x) − x, y′ = H = (x(10−y) − tanh(y/E_y))/2,
  z′ = e·tanh(z/E_z)·H + 1 − z, in the closed nonnegative octant.
  The three parameters are (e, E_y, E_z); all certificates below are
  uniform over boxes in (κ, E_y, E_z), κ = e·tanh(1/E_z).
* Mathematics: [WIDTHS.md](WIDTHS.md). Failed attempts: [FAILED.md](FAILED.md).
  Audit: [AUDIT.md](AUDIT.md). History: [CHRONOLOGY.md](CHRONOLOGY.md).
  Decisions: [ACCEPTANCE.json](ACCEPTANCE.json). Manifest:
  [SHA256SUMS](SHA256SUMS).

## 2. Results

| id | statement | class |
|---|---|---|
| κ-reduction | e·tanh(z/E_z) = κρ(z), ρ(1) = 1; at fixed widths e ↦ κ is an increasing linear bijection | PROVED |
| Lemma H-κ | unique equilibrium for all widths; Hopf surface κ_H(E_y) = 2a_H/TP independent of E_z; sink below, 2-dim unstable manifold above | PROVED |
| Hopf surface over B1, B2 | κ_H ∈ [135/26, 135/26 + 10⁻¹³]; e_H, ∂e_H/∂E_z, \|∂κ_H/∂E_y\| ≤ 2.76·10⁻¹² enclosed | COMPUTER-ASSISTED CERTIFIED |
| Lemma K-mono-W | one absorbing box for every κ ∈ (0, K_TOP] and every width in the box | PROVED (certified signs) |
| Lemma U | joined chart run with labels CONCAVE0 DEC* CONVEX+ INC+ ⇒ unimodal gain, one nondegenerate fold | PROVED |
| **Theorem W1** | over B1 × [K_LO, K_TOP]: 0 / 1 / 2 / 1 cycles below / at / between / at-and-above fold and Hopf surfaces; stability; one branch; fold surface C¹ in E_z with explicit bounds; strictly positive separation | COMPUTER-ASSISTED CERTIFIED |
| Fold-surface E_y sensitivity | κ_F(E_y, 43/100) ∈ [5.1922904259974, 5.1922904281063] for all E_y ∈ [2/5, 23/50] (oscillation ≤ 2.11·10⁻⁹); contains f·tanh(100/43) of Theorem S | COMPUTER-ASSISTED CERTIFIED |
| LEAN-W1 | bookkeeping of the B1 ledgers | KERNEL-VERIFIED (exact propositions only) |
| Box B2 (E_z ∈ [0.4299, 0.4301]) | Hopf surface, cone, exterior, physical cells certified; chart in progress | see §6 |
| Bistability over the Proposition W box | fold below Hopf throughout W, separation ≈ 14.09 (E_B − E_z)² | NUMERICALLY SUPPORTED |
| Full W box | cycle count over [2/5, 23/50] × [429/1000, 431/1000] | OPEN |
| Gains outside the slabs | classification for κ outside [K_LO, K_TOP] | OPEN |
| Normal-form remainder bound | rigorous error of the truncated normal-form fold | NOT EXECUTED |

## 3. Theorem W1 (box B1)

B1 = [2/5, 23/50] × [42999/10⁵, 43001/10⁵], κ-slab
[K_LO, K_TOP] = [51922898/10⁷, 51923104/10⁷]. For every width in B1 and
every κ in the slab (exact statement and proof: WIDTHS.md §7):

| κ | nonconstant periodic orbits | equilibrium p |
|---|---|---|
| K_LO ≤ κ < κ_F(E) | none | hyperbolic sink |
| κ = κ_F(E) | one: fold cycle, multipliers {1, μ}, 0 < μ < 1 | hyperbolic sink |
| κ_F(E) < κ < κ_H(E_y) | exactly two: saddle (0 < μ_s < 1 < μ_u) and attracting (multipliers in (0, 1)) | hyperbolic sink |
| κ = κ_H(E_y) | exactly one: attracting | {±iω, −(3+m)}, l1 > 0 |
| κ_H(E_y) < κ ≤ K_TOP | exactly one: attracting | saddle-focus, 2-dim unstable manifold |

Quantitative data (uniform over B1):

| quantity | certified enclosure |
|---|---|
| fold surface κ_F(E_y, E_z) | [5.192290103558, 5.192290739010] |
| Hopf surface κ_H(E_y) | [135/26, 135/26 + 10⁻¹³] |
| separation κ_H − κ_F | [1.69532978896·10⁻⁵, 1.75887494067·10⁻⁵] |
| separation e_H − e_F | [1.72802086100·10⁻⁵, 1.79279890702·10⁻⁵] |
| dκ_F/dE_z | [0.029760948986, 0.032571277034] |
| de_F/dE_z | [1.12372206470, 1.12693439454] |
| de_H/dE_z | [1.09339093975, 1.09373847583] |
| d(e_H − e_F)/dE_z | [−0.0335434547782, −0.0299835888979] |
| \|∂κ_H/∂E_y\| | ≤ 2.75045·10⁻¹² |
| fold scale δ_F | [34/1000, 703/20000] |
| e-slab at width E_z | [K_LO/t(E_z), K_TOP/t(E_z)], t = tanh(1/E_z); lower end ∈ [5.29241279507, 5.29243512457], upper end ∈ [5.29243378336, 5.29245611285] |

Robustness margins of the certificate (all uniform over B1): DEC slope upper
bounds ≤ −1.985·10⁻⁷ (tightest on the cell next to the Hopf cell);
INC slope lower bounds ≥ 8.91·10⁻⁶; h″ ≥ 0.00525 on the fold block;
h″ ∈ [−0.0717, −0.0569] on the Hopf cell [0, 10⁻⁵]; run-end gain
≥ 5.19231080 = K_TOP + 4.0·10⁻⁷; fold value ≥ K_LO + 3.0·10⁻⁷; det B̃ ≥ 0.2625;
Floquet tr DP ≥ 0.6973, det DP ≤ 0.2870; OUTSIDE gains ≥ 5.192312054 > K_TOP.

The certified fold enclosure contains the floating-point fold values at
E_z = 0.42999 and 0.43001 (5.1922901147 and 5.1922907384, `survey/`), and the
point fold of Theorem S, f·tanh(100/43) = 5.19229042795698 (§5).

## 4. Certificates for B1

| ledger | entries | outcome | cost |
|---|---|---|---|
| `box_B1/hopf_surface.json` | Arb, 200 bits | W_HOPF_SURFACE_PASS | < 1 s |
| `box_B1/cone_part{0..3}of4.jsonl` | 4 × 596 pieces | all PASS | 4 × 250 s |
| `box_B1/exterior_ledger.json`, [Y_L, Y_B] | 379 strips (343 + splits) | all EXCLUDED | 0.97 CPU-h (all records) |
| `box_B1/cells_ledger.json`, [Y_B, Y_STAR − 2/100] | 230 leaves | all EXCLUDED at stage 1 | 0.23 CPU-h (leaves), 0.61 CPU-h all records incl. the abandoned band (W7) |
| `box_B1/chart_ledger.json`, δ ∈ [0, D_TOP + 2/100] | 169 leaves | CONCAVE0 1, DEC 86, CONVEX 7, INC 34, OUTSIDE 26, EXCLUDED 15 | 6.4 CPU-h (pass 2); pass 1 (6.5 CPU-h) superseded, W6 |
| `box_B1/joins.json` | 153 joins | all certified in one Krawczyk step | 1198 s wall on 3 workers |
| `box_B1/floquet.json` | 41 chart boxes (CONVEX, INC) | all tr > 0, det < 1 | 12 s wall |
| `box_B1/assembly.json` | exact rational assembly | W_ASSEMBLY_PASS | < 1 s |

Run structure: one run [0, 257/5000] of 127 cells, word
H D⁸⁶ C⁷ I³³; after it one INC cell with gain above the slab, 26 OUTSIDE
cells and 15 EXCLUDED cells (first return misses the ray) up to
D_EXT = D_TOP + 2/100 ≈ 0.07214. Every consecutive pair of unique cells is
joined, so the cycle curve continues as one curve above K_TOP.

## 5. Sensitivity to E_y and cross-check with Theorem S

`ey_fold.py` recomputes 17 run cells around the fold over
EY43 = [2/5, 23/50] × {43/100} (c-ranges from the B1 records), until no B1
record limits the bound (`box_EY43/ey_fold.json`):

    κ_F(E_y, 43/100) ∈ [5.1922904259974, 5.1922904281063]   for every E_y ∈ [2/5, 23/50],

so |κ_F(E_y, 43/100) − κ_F(E_y′, 43/100)| ≤ 2.11·10⁻⁹ (COMPUTER-ASSISTED
CERTIFIED). The enclosure contains f·tanh(100/43) = 5.192290427956977 ±
1.6·10⁻¹⁵, where f = 5.29242459657590115… is the fold gain of Theorem S,
certified by bordered physical cells at E = 43/100 (`../slab`): two
certificates by different methods agree. In the chart the y-width enters only through
CP = sech²(p_y/E_y) ≤ 3.2·10⁻¹⁵ (`AUDIT.md` A8); the floating-point survey
finds κ_F independent of E_y to about 10⁻¹⁴.

## 6. Box B2 (E_z ∈ [4299/10⁴, 4301/10⁴])

Status at this report: Hopf surface certified
(κ_H ∈ [135/26, 135/26 + 10⁻¹³], e_H ∈ [5.29233286, 5.29255161],
∂e_H/∂E_z ∈ [1.09183, 1.09530]); zone P− cone on 5 κ sub-slabs
(5 × 596 pieces, all PASS); exterior 399 strips, all EXCLUDED
(1.41 CPU-h); physical cells to Y_STAR − 2/100: 238 leaves, all EXCLUDED
(0.31 CPU-h); chart (216 initial cells, refined fold block
[300/10⁴, 390/10⁴] at width 1/8000) running. No B2 cycle count is claimed
until its assembly passes; B2 files are not in the manifest yet.

## 7. The Proposition W box

Floating-point survey (WIDTHS.md §9, `survey/fold_survey.json`): fold below
Hopf at every sampled width of W, κ_H − κ_F ≈ 14.09 (E_B − E_z)²,
δ_F² ≈ 1.12 (E_B − E_z), E_B ≈ 0.4311067 (Bautin width). Bistability is
therefore expected throughout W (NUMERICALLY SUPPORTED), with separation
1.6·10⁻⁷ at E_z = 431/1000. Not certified outside B1 (and B2 once
assembled). Obstruction: WIDTHS.md §9.

## 8. Verification

* Exact assembly `wassemble.py`: W_ASSEMBLY_PASS on B1.
* Negative controls `negative_tests_w.py`: 43 ledger corruptions, all
  rejected (41 at `4fd4bd4`, where this report miscounted them as 43; two
  controls for the CONCAVE label were added since), covering exterior, cells, chart labels, slopes and curvatures, Hopf cell,
  Hopf-surface file, run pattern and end, fold value, OUTSIDE gains, Floquet
  bounds and boxes, det B̃, joins inside and beyond the run, gaps, top,
  cone parts of other boxes or sub-slabs), and 2 soundness probes
  (`box_B1/logs/negative_tests.log`).
* Self-tests at E_y = E_z = 43/100 (`selftest/`): the width chart reproduces
  two cells of the S2 ledgers (DEC and INC), centre gains agreeing to
  14–16 digits.
* Complete replays (`verify_w.py KIND --all`): run by the workflow
  `.github/workflows/width-box.yml` on every B1 ledger (chart 6 shards,
  cells 2, exterior 3, cone 4 parts, joins, Floquet). CI results are
  recorded in the pull request, tied to the exact head.
* Scope of the exact assembly: inclusions K(U) ⊂ int U and the first-return
  windows are decided in Arb inside the cell procedures and re-established by
  the complete replays; the assembly re-derives labels and bounds from the
  outward-rounded records (`AUDIT.md` A3).

## 9. Formal kernel check

`formal/WLedger.lean` is generated from the B1 ledgers by
`formal/gen_ledger_w.py` and checked by Lean 4.35.0 (core library only; no
`sorry`, `admit`, `axiom` or `native_decide`). Theorems: `ray_chain` (the 609
ray cells tile [Y_L, Y_STAR_W]), `ray_zo`, `tag4_out`, `rayLo_eq`,
`rayHi_eq`, `chart_chain` (the 169 chart cells tile [0, D_EXT]),
`chartHi_eq`, `chart_meets_ray`, `chart_first`, `chart_pat` (tag word
1+ 2+ 3+ (0|4)*), `chart_gOK` (27 tag-4 chart cells with exported gain
enclosures missing the slab). Axioms: at most `propext` and `Quot.sound`
(`box_B1/logs/lean_axioms.log`). Bookkeeping only; no statement about the
flow is formalised.

## 10. Remaining obligations

1. **Full Proposition W box (OPEN).** Certified: B1 (and B2 when
   assembled). The obstruction is the Bautin point at E_z ≈ 0.431106
   (WIDTHS.md §9): separation ∝ (E_B − E_z)², fold amplitude
   ∝ (E_B − E_z)^{1/2}, Hopf-cell curvature ∝ E_B − E_z. Boxes must shrink
   geometrically toward E_B and the Bautin point itself needs a
   two-parameter blow-up.
2. **Gains outside the slabs (OPEN).** Each theorem is uniform only on its
   κ-slab. Below K_LO the absorbing box still applies (Lemma K-mono-W); above
   K_TOP it must be recomputed.
3. **Normal-form remainder (NOT EXECUTED).** The certified fold comes from
   the chart without truncation; a remainder bound for the truncated normal
   form was not attempted.
4. **Continuous dynamics in Lean (out of scope).**

**Strongest obstruction.** Dependency wrapping in the second-order chart
enclosures, now in two directions: the cell width in δ (as in S2) and the
box width in E_z. Tracking E_z as a state (a mean-value column) instead of
an untracked ball is what made B1 possible (`FAILED.md` W2); the remaining
cost is about 6 CPU-hours of chart cells per box, and the boxes must shrink
toward the Bautin width.

## 11. Reproduction

See [README.md](README.md). Every long run resumes from its results file.
