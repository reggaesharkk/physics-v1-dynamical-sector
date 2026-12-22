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

* Balls are recorded with `str(n, radius=True)`; Arb guarantees that the
  printed ball contains the computed one.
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
