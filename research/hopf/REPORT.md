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
| Theorem S2 | on S2: exactly two cycles (attracting, saddle; hyperbolic) for b ≤ e < e_H; exactly one (attracting) for e_H ≤ e ≤ e_top; both on one certified chart curve; the saddle cycle collapses onto p as e ↑ e_H; the attracting cycle continues through e_H with multipliers in (0, 1) | COMPUTER-ASSISTED CERTIFIED |
| Proposition C (one branch) | the chart zeros for δ ∈ (0, D_TOP], D_TOP ≈ 0.05214, form one continuous curve (every cell UNIQUE, every consecutive pair joined); its gain decreases from e_H, has a minimum (the fold) and increases beyond e_top; the minimum gain is ≥ 5.2924245779 (consistent with f = 5.29242459658 of Theorem S) | COMPUTER-ASSISTED CERTIFIED |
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
| `cells_s2_ledger.json`, [Y_B, Y_STAR] | 326 leaves | 277 EXCLUDED, 22 OUTSIDE, 27 graph cells with gain outside S2 | 1.22 CPU-h (leaves); 5.65 CPU-h for all 722 records, including the abandoned band above Y_STAR (F8) |
| `chain_ledger.json`, δ ∈ [0, 25/1000 + 10⁻¹³] | 67 cells | CONCAVE0 (Hopf cell), 66 DEC | 8.1 CPU-h |
| `chain_ext_ledger.json`, δ ∈ [25/1000 + 10⁻¹³, D_TOP] | 55 cells | 44 OUTSIDE, 11 INC | 5.4 CPU-h |
| `joins_s2.json` | 121 joins | all certified in one Krawczyk step | 17 min wall, 1.1 CPU-h |
| `cone_s2_results.jsonl` | 596 pieces | all PASS | — |
| `floquet_s2.json` | 11 run-B chart boxes, 27 physical graph cells | all tr > 0, det < 1 (tr ≥ 0.7564, det ≤ 0.2351) | 6 s |
| `nf_audit.json` | 320-bit Arb | PASS | 2 s |
| `nf_box.json` | 200 width pieces | all pass | 2 s |

Chart structure found by the assembly: run A = [0, 177659/10⁷] (52 cells; gain at
its right end ≤ 5.2924337796 < b); fold gap of 15 DEC and 42 OUTSIDE cells
with gain below b; run B = [46/1000 + 10⁻¹³, 515/10⁴ + 10⁻¹³] (11 INC cells;
left-end gain ≤ 5.2924335437 < b, right-end gain ≥ 5.2924463387 > e_top);
the two cells above run B are OUTSIDE (gain above e_top). Physical cells: none holds a cycle with
gain in S2. Hence the attracting cycle for e ∈ S2 crosses the ray at
δ ∈ (0.046, 0.0515), i.e. y ∈ (7.9485, 7.954), in the chart.

## 5. Formal kernel check

`formal/S2Ledger.lean` is generated from the four ledgers by
`formal/gen_ledger_s2.py` and checked by Lean 4.35.0 (core library only; no
`sorry`, `admit`, `axiom` or `native_decide`). Theorems: `ray_chain` (the 700
ray cells tile [Y_L″, Y_STAR]), `ray_zo` (every ray cell has tag 0 or 4),
`tag4_out` (every tag-4 ray cell has an exported gain enclosure missing S2;
49 cells), `rayLo_eq`, `rayHi_eq`, `chart_chain` (the 122 chart cells tile
[0, D_TOP]), `chartHi_eq`, `chart_meets_ray`, `chart_first`, `chart_pat`
(tag word 1+ (0|4)+ 3+ (0|4)*), `chart_gOK` (every tag-4 chart cell has an
exported recomputed gain enclosure missing S2; 59 cells). Axioms: at most
`propext` and `Quot.sound` (`logs/lean_axioms_s2.log`). This is bookkeeping
only: no statement about the flow is formalised.

## 6. Verification

* Exact assembly `assemble_s2.py`: S2_ASSEMBLY_PASS.
* Negative controls `negative_tests_s2.py`: 33 ledger corruptions, all
  rejected, and one soundness probe (`logs/negative_tests_s2.log`).
* Complete replays (`verify_s2.py KIND --all`): run by the workflow on every
  ledger (chain, chain_ext, joins, cells, exterior, cone, floquet); locally
  the Floquet ledger was replayed completely and the joins and one early chart
  cell by sampled revalidation (stated as such). CI results are recorded in
  the pull request, tied to the exact head.
* Scope of the exact assembly: inclusions K(U) ⊂ int U and U0 ⊇ windows are
  decided in Arb inside the cell procedures and re-established by the complete
  replays, not by the assembly (the stored decimal balls are outward rounded;
  `CHAIN.md` §4).

## 7. Remaining obligations

1. **Gains below e₋ and above e_top (OPEN).** The chart extension shows the
   way upward: the attracting branch is a chart curve with h′ > 0 and the
   physical cells near the fold are not needed. Corollary FH is uniform on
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
