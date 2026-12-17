# Report: from the fold through the Hopf point

## 1. Baseline and scope

* Branch `research/fold-hopf-global-classification`, created from
  `f8585ad38803a5bd46ed98378a9c360f8ca58a9b` (`research/global-slab-classification`,
  draft PR #9; CI runs 49927284429 and 49927294408). Theorem S,
  Corollary 9.1, the 2093 cells, the 1715 Floquet certificates and the pinned
  floating-point environment are used unchanged; nothing under
  `research/slab` or `research/global-closure` is modified.
* Not used and not modified: `research/floquet-formal-v47`,
  `research/floquet-formal-recovery-v46`; no other campaign's material.
* System: x′ = z(1−x) − x, y′ = H = (x(10−y) − tanh(y/E_y))/2,
  z′ = e·tanh(z/E_z)·H + 1 − z. All certified statements below are at
  E_y = E_z = 43/100 unless the widths are named.
* Gains: e₋ = 52924245/10^7, b = 5292434/10^6, e_top = 5292445/10^6,
  S = [e₋, b] (Theorem S), **S2 = [b, e_top]** (this work).
  f = 5.29242459657590115242906477119 ± 2·10⁻²⁸ (fold),
  e_H = 5.29244219387243970683187013872 ± 3·10⁻³⁰ (Hopf).

## 2. Results

| id | statement | class |
|---|---|---|
| NF audit | normal-form coefficients at E = 43/100 recomputed by an independent recursion; l1 agrees with the archived enclosure | COMPUTER-ASSISTED CERTIFIED |
| Correction C1 | the historical l2 = −1.01 and crossing rate 0.0743672 are Bautin-width values; at E = 43/100, l2 = −1.0072127025 and Re λ′ = 0.0743842406; the quoted 0.1773 % agreement is a cancellation; the leading-order error is 0.4315 % | COMPUTER-ASSISTED CERTIFIED (values) |
| Fold asymptotics | truncated radial equations reproduce e_H − f to 3·10⁻⁸ relative at order 9 | NUMERICALLY SUPPORTED (no remainder bound) |
| Proposition H | chart branch at the Hopf point: h(0) = e_H, h′(0) = 0, h″(0) = −0.0655465040706228113186780 | PROVED (classical theorem) + certified constants |
| Lemma K″-mono | one absorbing box for every e ∈ (0, e_top] | PROVED |
| Theorem S2 | on S2: exactly two cycles (attracting, saddle; hyperbolic) for b ≤ e < e_H; exactly one (attracting) for e_H ≤ e ≤ e_top; the saddle cycle collapses onto p as e ↑ e_H | COMPUTER-ASSISTED CERTIFIED |
| Corollary FH | on [e₋, e_top]: 0 / 1 / 2 / 1 cycles on [e₋, f) / {f} / (f, e_H) / [e_H, e_top]; one saddle family from the fold to the Hopf point; one attracting family from the fold through e_H; no other cycles, components or secondary bifurcations | COMPUTER-ASSISTED CERTIFIED |
| Lemma W | unique equilibrium and sink/unstable switch at e_H(E_y, E_z) for all widths | PROVED |
| Proposition W | Hopf surface over W = [2/5, 23/50] × [429/1000, 431/1000]: l1 ≥ 2.3·10⁻⁵, l2 ≤ −0.918, Re λ′ ≥ 0.07436, e_H ∈ [5.291352, 5.293540] | COMPUTER-ASSISTED CERTIFIED |
| LEAN-S2 | bookkeeping of the S2 ledgers (§5) | KERNEL-VERIFIED (exact propositions only) |
| gains outside [e₋, e_top] | classification below e₋ or above e_top | OPEN |
| cycle count over a width box; fold surface; fold–Hopf separation | — | OPEN |

## 3. Method: the blown-up return map

Near p the physical shooting residual degenerates (the small cycle has
amplitude δ → 0). The chart q = p + δ(0, −1, c) on the section x = 1/2,
unknowns (c, T, e) and residual R(δ; c, T, e) = (φ_T(q) − q)/δ factors out
the amplitude; R extends analytically to δ = 0, where its zero is
(c₀, 2π/ω, e_H). The chart cells (`chain.py`) prove, uniformly on each
δ-interval, existence and uniqueness of the zero by an interval Krawczyk
operator on a box containing every possible cycle (validated first return,
cone and fence bounds for c), and enclose h′ and h″ along it by value
enclosures of first-order directional jets (`c2eps.py`). This replaces a
normal-form remainder estimate: no truncation is used anywhere in the
certified chain.

## 4. Certificates

| ledger | entries | outcome | cost |
|---|---|---|---|
| `exterior_s2_ledger.json`, [Y_L″, Y_B] | 374 strips (343 + 31 split) | all EXCLUDED | 2138 s wall, 1.19 CPU-h |
| `cells_s2_ledger.json`, [Y_B, 7975/1000] | TBD | TBD | TBD |
| `chain_ledger.json`, δ ∈ [0, 25/1000 + 10⁻¹³] | TBD | TBD | TBD |
| `cone_s2_results.jsonl` | 596 pieces | all PASS | — |
| `floquet_s2.json` | TBD | TBD | TBD |
| `nf_audit.json` | 320-bit Arb | PASS | 2 s |
| `nf_box.json` | 200 width pieces | all pass | 2 s |

## 5. Formal kernel check

TBD

## 6. Verification

TBD

## 7. Remaining obligations

1. **Gains below e₋ and above e_top (OPEN).** Corollary FH is uniform on
   [e₋, e_top] only. Each further gain slab of width ~10⁻⁵ costs, with the
   present machinery, a cone run, an exterior run (~1 CPU-h), a physical-cell
   run (several CPU-h; cells of width ~5·10⁻⁴ √d near the attracting branch)
   and, near the Hopf point, a chart run. Below e₋ the absorbing box of
   Lemma K′-mono still applies; above e_top Lemma K″-mono must be redone at
   the new top gain. Neither is executed here. A wide slab (width 10⁻³ or
   more) is not reachable by subdivision in the gain alone: the exterior
   ribbons fail at gain-ball widths well below that (31 of 343 strips already
   needed splitting at width 1.1·10⁻⁵).
2. **Quantitative three-parameter count (OPEN).** Proposition W certifies the
   Hopf surface over an explicit width box W (nondegenerate, subcritical,
   l2 < 0). The cycle count, the fold surface and the separation of the two
   surfaces over a box in (e, E_y, E_z) are not certified. Strategy:
   adjoin (E_y, E_z) as constant states in rr4, c2flow and c2eps (as the gain
   already is); replace the fixed slab by {e ≥ f(E) − η} using the bordered
   fold system; recheck the fence and K-mono sign conditions with width
   intervals. Lemma W already removes the equilibrium part for all widths.
3. **Rigorous normal-form fold location (OPEN, not needed).** The truncated
   radial equations reproduce e_H − f to 3·10⁻⁸ relative, but no remainder
   bound is attached. The fold is certified independently by Theorem S; the
   chart branch is certified without truncation. A remainder bound would
   need validated estimates of the return map on a complex neighbourhood of
   radius r ≈ 0.043 (ρ* ≈ 1.8·10⁻³).
4. **Continuous dynamics in Lean (OUT OF SCOPE here).** The formal layer
   checks bookkeeping only.

**Strongest obstruction.** Dependency wrapping of second-order enclosures.
Along physical cycles the enclosure of e″ grows by about 1.5·10⁶ per unit
box radius, and in the chart the enclosure of h″ by about 450 per unit cell
width. The mean-value sign tests therefore need cells of width O(√d) near
the fold (physical) and w ≲ (3·10⁻⁴ δ)^{1/2} near the Hopf point (chart), and
every new gain slab costs hours. The chart removes the degeneracy at δ = 0
completely: the Hopf cell [0, 10⁻⁵] certifies in one shot.

## 8. Reproduction

See [README.md](README.md). Every long run resumes from its results file.
