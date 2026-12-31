# Adversarial audit of the width-box argument

Each item states what was checked, how, and the outcome. Nothing in this
audit is a substitute for the replays in `verify_w.py`; it records the
hypotheses that the certificates take for granted.

## A1. Equations and parameters

* Field. `rigorous_return.py`, `rr4.py`, `c2flow.py`, `c2eps.py` and
  `kbox.py` of this directory implement
  x′ = z(1 − x) − x, y′ = (x(10 − y) − tanh(y/E_y))/2,
  z′ = κρ(z)·y′ + 1 − z, ρ(z) = tanh(z/E_z)/tanh(1/E_z), κ = e·tanh(1/E_z).
  At the point box P0 (E_y = E_z = 43/100) this is the field of
  `../hopf` with e = κ/tanh(1/0.43): the c2eps residual at the Hopf data agrees
  with the earlier code to the printed digits (`CHRONOLOGY.md`).
* Width columns. The E_z column of the chart series and the E_y column of the
  physical series agree with central finite differences of an independent
  float integrator (scipy DOP853, `CHRONOLOGY.md`).
* Slab. K_LO, K_TOP are exact rationals in `wslab.py`; every ledger records
  the slab and the box, and `wassemble.py` rejects a ledger with another slab
  or box (negative controls).
* `E` is deliberately undefined in the width modules (only `EY`, `EZ` and
  derived balls exist), so no code path can silently use a single width.

## A2. Hypotheses that depend on the widths

* Competitive structure. Off-diagonal Jacobian entries: ∂x′/∂z = 1 − x ≥ 0,
  ∂y′/∂x = (10 − y)/2 ≥ 0, ∂z′/∂x = κρ(10 − y)/2 ≥ 0,
  ∂z′/∂y = −κρ(x + sech²(y/E_y)/E_y)/2 ≤ 0, the others zero. With
  P = diag(1, −1, −1) every off-diagonal entry of PJP is ≤ 0: the system is
  competitive with respect to the orthant (1, −1, −1) for all positive widths
  and gains on the box 0 ≤ x ≤ 1, 0 ≤ y ≤ 10, z ≥ 0. The section lemma
  (`../section-count.md`) and the order fences (Lemma F) use only this
  structure and the absorbing box, so they hold over every width box.
* Fact F1 (absorbing box). Face signs are width-independent (WIDTHS.md §3).
* Equilibrium. Lemma H-κ holds for all positive widths (WIDTHS.md §2).
* Hopf nondegeneracy. Proposition W covers [2/5, 23/50] × [429/1000, 431/1000];
  B1 and B2 lie inside it.
* Proposition H (h′(0) = 0) is applied for each fixed width; it needs only a
  nondegenerate Hopf point with a negative third eigenvalue, which
  Proposition W and Lemma H-κ give at every width of the box.

## A3. Outward rounding of recorded numbers

* Balls are recorded with `str(n, radius=True, more=True)`: n midpoint digits
  (also inaccurate ones) and a radius rounded up so that the printed ball
  contains the computed one (checked on 20 000 random balls at 10–20 digits).
  Without `more=True` Arb drops inaccurate midpoint digits and enlarges the
  radius; the first chart run recorded its balls that way and lost the sign
  of thin slopes in the record (`FAILED.md` W6). Labels are decided in Arb
  before recording; the assembly re-derives them from the records, and also
  requires the slope and curvature recomputed from the centre and cell jets
  to meet the recorded endpoint bounds of the same computation.
* Endpoints recorded with `radius=False` (`h1_cell_bounds`, `h2_cell_bounds`,
  `hz_box` in the chart ledger; `tr_lower`, `det_upper` in the Floquet ledger)
  are rounded to nearest: 12 significant digits in the chart ledger and 10 in
  the Floquet ledger, so the relative error is at most 5·10⁻¹² and 5·10⁻¹⁰.
  `wassemble.dec_bounds` widens them outward by 10⁻⁸ relative before any
  comparison. A first version widened by 10⁻¹⁰, which does not cover the
  10-digit strings; it was corrected before any assembly was run.
* `hopf_surface.py` prints its bounds through `lo_str`/`hi_str`, which widen
  by 10^(1−n) relative before n-digit printing.
* Finding on the accepted S2 work: `../hopf/assemble_s2.py` compares the same
  kind of 12-digit (curvature) and 10-digit (Floquet) strings without
  widening. The margins there are h″ ≤ −0.0606 on the Hopf cell,
  tr ≥ 0.7564 and det ≤ 0.2351, more than ten orders of magnitude above the
  rounding error, so no S2 conclusion changes. No file under `../hopf` is
  modified.

## A4. Wrapping and untracked parameters

* Untracked width balls caused every failure W2–W4 (`FAILED.md`). In the final
  ledgers E_z is a tracked state in every chart, ribbon and stage-1
  computation, and E_y is a tracked state in the physical charts. E_y enters
  the blow-up chart only through p_y, TP and CP = sech²(p_y/E_y) ≤ 3.2·10⁻¹⁵,
  kept as untracked balls; their effect is below 10⁻¹⁴ and is enclosed.
* `c2flow.py` (physical C² shooting) still carries both widths as untracked
  balls. No final ledger relies on its stage-2 output: below Y_STAR_W every
  physical cell is decided at stage 1 (see the cell labels in `REPORT.md`).

## A5. Local-to-global inference

The count is global in the closed nonnegative octant: every nonconstant
periodic orbit lies in the absorbing box (Lemma K-mono-W) and crosses the
lower ray exactly once (section lemma), and the ray ledgers plus the chart
cover the whole ray inside the box for every width and every κ in the slab.
No statement is derived from local persistence alone. The statements are
uniform in the box but say nothing for κ outside the slab or widths outside
the box.

## A6. What the Lean check does not cover

`formal/WLedger.lean` checks bookkeeping only (tiling, tag words, exported
gain bounds against the slab). It does not check the validated integration,
the Krawczyk inclusions, the joins, the Floquet bounds or any statement about
the continuous dynamics.

## A7. Self-tests against the accepted point-width ledger

At the point box P0 (E_y = E_z = 43/100) the width chart, given the c-range of
the corresponding S2 record, reproduces two cells of
`../hopf/chain_ledger.json` and `../hopf/chain_ext_ledger.json`
(`selftest/p0_chart.py`): on [10⁻⁵, 2·10⁻⁵] both are DEC and κ/tanh(1/E_z)
= 5.2924421938650660767 ± 7.5·10⁻¹³ against e = 5.292442193865066 ±
8.3·10⁻¹⁶; on [0.046, 0.0465] both are INC and the centre gains agree to
14 digits. This tests the width modules against independent earlier code on
the same mathematics; it is not an independent method.

## A8. Structural observation (numerical, no proof weight)

In the blow-up chart the y-width enters only through CP = sech²(p_y/E_y):
along the small cycles y stays near p_y ≈ 8, where the y-gate is saturated.
The floating-point survey (`survey/fold_survey.py`) finds κ_F independent of
E_y to about 10⁻¹⁴ over [2/5, 23/50]. The certified enclosures carry the full
E_y interval anyway; the observation explains why the E_y range costs
nothing in the chart, while it does matter in the exterior (y down to 3),
where the y-gate is not saturated.

## A9. The CONCAVE label (added for box B2)

A CONCAVE cell has sup h″ < 0 over the cell and the box but no sign of the
slope. Its use rests on two facts checked separately: h′(0) = 0 for every
width in the box (Proposition H, applied width by width, A7 of the S2
audit), and contiguity: the assembly accepts CONCAVE only in the block
directly after the CONCAVE0 cell (pattern `HK*D*C+I+`), so h″ < 0 holds on
all of [0, d1] and h′(δ) = ∫₀^δ h″ < 0 there. In the fold-value bounds a
CONCAVE cell is treated as decreasing (right-end gain as lower bound), and
in the Lean export it carries tag 1 with the DEC cells. Two negative
controls test misuse: a CONCAVE label inside the DEC block (pattern) and a
CONCAVE cell next to the Hopf cell whose curvature bound is not negative.
B1 has no CONCAVE cells; its ledgers and assembly are unchanged.

## A10. Quoted margins and the union composition

* The margins quoted in REPORT.md §3 and §6 and in WIDTHS.md §7 and §7a at
  `830c4cc` were partly rounded inward in the last digit (B1: det B̃ ≥ 0.2625
  against 0.262498, det DP ≤ 0.2870 against 0.28704, Hopf-cell h″ ≤ −0.0569
  against −0.05689, OUTSIDE gain ≥ 5.192312054 against 5.1923120539; B2:
  det B̃ ≥ 0.2627 against 0.262662, tr DP ≥ 0.7139 against 0.713879,
  h″ ≥ 0.0280 against 0.027970, Hopf-cell h″ ≤ −0.0453 against −0.04528,
  OUTSIDE gain ≥ 5.1923116369 against 5.19231163687). These are statements
  in the documents only: `wassemble.py` and `wfloquet.py` decide every
  inequality on the exact or outward-rounded records, with margins many
  orders of magnitude above the discrepancy. The documents now quote values
  rounded outward from `box_<tag>/margins.json` (`margins_w.py`, regenerated
  and compared in CI).
* `wunion.py` adds no analysis: it checks adjacency and consistency of the
  per-box records in exact rational arithmetic and takes hulls. The only
  mathematical step it relies on, continuity of κ_F across a face, is argued
  in WIDTHS.md §7c (implicit function theorem at the nondegenerate fold,
  certified on both sides). Its records are the per-box assembly, Hopf
  surface and derived files, which the workflow regenerates and compares
  before the union is recomputed.
