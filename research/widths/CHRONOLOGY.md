# Chronology (width-box phase)

Times are UTC (container clock), 2026-12-22 unless stated.

* Baseline: `research/fold-hopf-global-classification` at `8396f69`
  (2026-12-19, push run 50530191114 and PR run 50530235362 green). Branch
  `research/three-parameter-bifurcation-classification` created from it.
* Width-parameterised copies of `rigorous_return.py`, `rr4.py`, `c2flow.py`,
  `c2blow.py`, `c2eps.py`, `kbox.py` in this directory; κ = e·tanh(1/E_z) as
  the gain coordinate; E_z adjoined as a constant state in the chart and
  ε-jet integrators. The E_z column of `rr4.chart_series` was checked against
  central finite differences (chart5: 0.0272608354, 0.1230335861,
  0.0684766150, equal to the printed digits). At the point box P0
  (E_y = E_z = 43/100) `c2eps` reproduces the earlier residual exactly
  (R0 = −0.000283246296 ± 6.68·10⁻¹³).
* 15:44–15:48 zone P− cone over the full κ slab on B1: 60 of 596 pieces
  NOSIGN (`FAILED.md` W1). 15:48–15:54 four κ sub-slabs, 596/596 PASS each.
* Absorbing box over B1 at κ = K_TOP (`kbox.push` added: bracket ends moved
  outward until certified over the width balls); y_l = 379101569/125000000.
* 16:04 checkpoint `ad4befa`.
* Exterior ribbons and stage-1 sections with E_z untracked fail on B1
  (`FAILED.md` W2); E_z adjoined as a state there (`wext.py`).
* Chart run on B1 started (126 cells, 3 workers); exterior run started
  (1 worker).
* 16:22 exterior with E_y untracked: first four strips OPEN (`FAILED.md` W3).
  Direct-difference gate tried and abandoned; E_y adjoined as a sixth state
  in the physical chart. The E_y column agrees with central finite
  differences (−2.76199900·10⁻⁸, 7.3657453·10⁻⁷, −1.78731992·10⁻⁶ against
  −2.76112·10⁻⁸, 7.36594·10⁻⁷, −1.78737·10⁻⁶ with step 10⁻⁵). Bottom strip of
  B1 then EXCLUDED (36 ribbon parts, 209 s). Exterior rerun from scratch;
  the failed records are kept.
* 17:03 checkpoint `72a4d9e`.
* Physical C² cells near Y_STAR do not resolve on B1 (`FAILED.md` W4);
  the chart is extended by 1/100 in δ (D_EXT) and the physical ledger ends
  at Y_STAR_W. Top extension cell: OUTSIDE, K_κ = 5.19236 ± 6.5·10⁻⁶.
* `hopf_surface.py`: κ_H ∈ [135/26, 135/26 + 3.6·10⁻¹⁴] over B1.
* Rounding audit: `h2_cell_bounds` and `hz_box` (12 digits) and the Floquet
  `tr_lower`, `det_upper` (10 digits) are decimals of interval endpoints
  rounded to nearest; the width assembly widens them outward by 10⁻⁸
  relative (`wassemble.dec_bounds`; a first choice of 10⁻¹⁰ did not cover
  the 10-digit strings and was corrected before any assembly run). The same fields are compared unwidened
  in `../hopf/assemble_s2.py` (Hopf-cell curvature); there the margin is
  0.06 against a rounding error below 10⁻¹², so no S2 conclusion changes
  (recorded in `AUDIT.md`).
* 17:30 checkpoint `e7b6f03`.
