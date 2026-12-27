# Failed attempts and corrections (width-box phase)

Numbering continues the convention of `../hopf/FAILED.md` (F1–F10) with the
prefix W. Every failed record listed here is kept in the repository; none of
them is used by `wassemble.py`.

## W1. Zone P− cone over the full κ slab (60 of 596 pieces NOSIGN)

`wcone.py` was first run over the whole slab [K_LO, K_TOP] = [5.1922898,
5.1923104] for box B1. 536 pieces passed and 60 pieces (indices 238–297)
returned NOSIGN: the comparison sign could not be certified.

*Cause.* The slab width. The same 60 pieces fail at the single width
E_y = E_z = 43/100 over the full slab, so the width box is not responsible.
The S2 cone (`../hopf/cone_s2_results.jsonl`) was run on a gain slab of width
1.4·10⁻⁵ in e (1.37·10⁻⁵ in κ); the width-box slab is 2.06·10⁻⁵ in κ because
it must hold the fold surface and the Hopf surface for every width in the box.

*Fix.* The slab is cut into `CONE_PARTS = 4` equal closed sub-slabs
(`wslab.part`). Each part certifies the same plan (596 pieces, all PASS);
`wconfig.load_cone_parts` checks that the parts carry this box and their
sub-slab, have identical knots and tile the slab. Records:
`box_B1/cone_fullslab_failed.jsonl`, `box_B1/logs/cone_fullslab_failed.log`.

## W2. E_z as an untracked ball (exterior ribbons and stage-1 sections OPEN)

In the first width version the z-width entered every enclosure as a ball
E_z = 43/100 ± 10⁻⁵. Sample exterior ribbons on B1 returned OPEN (Krawczyk on
the ribbon edges could not contract); with radius 10⁻⁶ the same strips were
excluded. The physical stage-1 section Krawczyk returned "no gain
contraction" for the same reason.

*Cause.* Wrapping. A ball parameter enters each Taylor step as an interval
that the integrator cannot correlate between steps; along a return of length
T ≈ 16 the resulting spread is two to three orders of magnitude larger than
the true variation ∂φ/∂E_z · 10⁻⁵.

*Fix.* E_z is adjoined as a constant state (E_z′ = 0) with its own column of
the variational matrix (`rr4.chart_series`, column `i_z`;
`c2eps.base_series`, state `IZ`), so the width interval enters through a
mean-value term DP·[−r_z, r_z]. `wext.install` (ribbons) and
`wext.install_cells` (stage-1 sections, Pc widened by DP[:,4]·[−r_z, r_z])
use it. The column was checked against central finite differences
(agreement to the printed digits, see `CHRONOLOGY.md`).

## W3. E_y as an untracked ball on orbits that reach y ≈ 3

With E_z tracked (W2) the exterior run on B1 still returned OPEN on its first
four strips (y ≈ 3.03–3.17; one `domain`, three `tangency` failures in the
ribbon integration). The point box E_y = 43/100 with the same E_z ball passed
the bottom strip; E_y ∈ [2/5, 23/50] with E_z exact failed it.
Records: `box_B1/exterior_untracked_failed.jsonl`,
`box_B1/logs/exterior_untracked_failed.log`.

*Cause.* In the physical chart the y-gate is written as
α₀ = CP·(b/E_y)·tanhc(u)/(1 + TP·tanh u), u = b/E_y, with CP = sech²(p_y/E_y)
and TP = tanh(p_y/E_y). Over the E_y ball CP is a ball around 0 of radius
≈ 3·10⁻¹⁵, which is harmless near p but, at y = 3 (b ≈ −5), the quotient form
overestimates the gate term about five-fold and the tubes widen until a
tangency or domain test fails.

*First attempt (abandoned).* A direct difference tanh((p_y + b)/E_y) − TP in
the physical chart; the bottom-strip test did not finish within 25 minutes
(the E_y ball still enters every Taylor coefficient untracked) and was
stopped. The edit was reverted (`rigorous_return.py` is unchanged).

*Fix.* E_y is adjoined as a sixth constant state in the physical chart
(`rr4.chart_series`, argument `i_y`, physical chart d = 1 only), with
∂G/∂E_y = (y/(2E_y²))·sech²(y/E_y) entering through its own column. The
column agrees with central finite differences (relative difference 3·10⁻⁴ on
a coefficient of size 3·10⁻⁸, 3·10⁻⁵ on the others; `CHRONOLOGY.md`). With
E_z and E_y tracked the bottom strip of B1 is EXCLUDED (36 ribbon parts,
209 s), and the exterior was rerun from scratch.

## W4. Physical C² cells next to the chart top over a width box

The physical-cell procedure (`../hopf/cells_s2.py`) on [Y_B, Y_STAR] resolved
the cells near Y_STAR at the point width but not on B1: sample cells at
y ≈ 7.934–7.9478 returned OPEN at stage 2 (`krawczyk`, once `singular B`),
and halving did not help (width 3.1·10⁻⁵ still OPEN on B1, EXCLUDED at
E = 43/100).

*Cause.* The C² shooting integrator (`c2flow.py`) carries both widths as
untracked balls (W2, W3), and stage 2 needs a full Krawczyk contraction in
(z, T, κ) over the cell.

*Fix.* The chart (which tracks E_z and is a rescaling valid for every δ > 0,
`c2blow.py` Cauchy bounds for |δ| ≤ 0.12) is continued beyond D_TOP. A first
extension by 1/100 (physical ledger ending at Y_STAR − 1/100 = 7.937858875128)
was not enough (W7); the final split is D_EXT = D_TOP + 2/100,
Y_STAR_W = Y_STAR − 2/100 = 7.927858875128 (`wslab.py`). All S2 physical
cells that held a branch piece lay above 7.9424
(`../hopf/cells_s2_ledger.json`).

## W5. First-order slope over the whole cell

The first chart version labelled DEC/INC from a first-order enclosure of h′
over the Krawczyk box K. Its width (±5·10⁻³) was larger than |h′| on every
cell. The label is taken from the second-order bound
h′(δ_c) + h″·[−r, r] as in `../hopf/chain.py`; the first-order box slope
was removed before any ledger record was written.

## W6. Recorded balls without their inaccurate midpoint digits (chart pass 1)

The first complete B1 chart run (`box_B1/chart_results_pass1.jsonl`,
`box_B1/chart_ledger_pass1.json`, 149 leaves: CONCAVE0, 86 DEC, 7 CONVEX,
34 INC, 21 OUTSIDE; logs `box_B1/logs/chart_pass1.log`,
`chart_ext_pass1.log`) decided every label in Arb, but recorded its balls with
`arb.str(n, radius=True)`. Arb then prints only the accurate midpoint digits
and enlarges the radius: over a width box the centre slopes and gain
enclosures are balls of relative width 10⁻⁷–10⁻⁶, so the printed balls lost
one to two digits. A preliminary exact pass over that ledger found:

* centre slopes printed as `[+/- r]` (e.g. cell [10⁻⁵, 2·10⁻⁵]: computed
  slope bounds [−1.730·10⁻⁶, −1.993·10⁻⁷], printed centre slope
  `[+/- 1.39e-6]`), so the slope recomputed from the record had no sign on
  7 cells;
* the two OUTSIDE cells next to the end of the attracting run
  (δ ∈ [0.0519, 0.05264]) have K_κ above K_TOP in Arb, but the printed balls
  (`[5.19231 +/- 4.55e-6]`) meet the slab.

No label was wrong; the record was too coarse for an independent exact
re-check. *Fix:* balls are printed with `more=True` (midpoint with n digits,
radius rounded up; containment checked on 20 000 random balls at 10–20
digits). The chart was rerun from its initial grid with the fixed recording
(`box_B1/chart_results.jsonl`); joins and Floquet entries are computed from
the new ledger only. Pass 1 is kept and not used.

## W7. Physical cells just below the first chart extension

With the physical ledger ending at Y_STAR − 1/100, 93 of its 217 first-level
cells were OPEN; after one halving every child below y = 7.9337 was EXCLUDED,
but 28 children on [7.9337, 7.9372] remained OPEN at stage 2 (`krawczyk`).
Their stage-1 localisation reaches the top of the slab (e.g. κ ∈
[5.19230946, 5.1923104] at y = 7.93373): the attracting branch passes there
with gain just above K_TOP, which stage 1 cannot separate from the slab over
the width box, and stage 2 runs the C² integrator with untracked widths
(`AUDIT.md` A4). The run was stopped before a second halving; its records
stay in `box_B1/cells_results.jsonl` (those above Y_STAR_W are not ledger
leaves), log `box_B1/logs/cells_to_7.9379.log`. *Fix:* the chart is extended by a
further 1/100 (D_EXT = D_TOP + 2/100) and the physical ledger ends at
Y_STAR_W = Y_STAR − 2/100, on the same cell grid (boundaries at multiples of
1/4000 from Y_STAR).

## W8. Box B2: cells next to the Hopf point without a slope sign

The first B2 chart pass left the 16 cells on (0, 7.27·10⁻⁴] OPEN (records in
`box_B2/chart_results_open_before_concave.jsonl`, log
`box_B2/logs/chart_before_concave.log`). Their curvature enclosures were
negative (sup h″ ≤ −0.013), but over the wider E_z interval the slope
enclosure h′(δ_c) + h″·[−r, r] straddled 0: near δ = 0 the slope is of order
h″·δ ≈ −7·10⁻⁵·(δ/10⁻³) while the E_z spread contributes about 3.5·10⁻⁵.
Halving the cells would not remove the E_z part. Fix: a label CONCAVE
(sup h″ < 0, no slope sign), admitted by the assembly only in a contiguous
block right after the CONCAVE0 cell, where h′(0) = 0 (Proposition H) and
h″ < 0 on [0, δ] give h′ < 0 (Lemma U as restated). The B1 ledgers do not use
the label and are unchanged; the assembly of B1 reproduces `assembly.json`
byte for byte.

## W9. Cone replay in CI compared the wall-time field

The first exact-head CI run on `4fd4bd4` (runs 51177515607 and 51177645136)
failed in the assembly job: the complete replay of cone part 0 reported a
mismatch on all 596 pieces. Every recomputed piece had status PASS, as
recorded; the comparison skipped a key `sec`, but cone records store the wall
time under `seconds`, so every record differed. `verify_w.py` now skips
`seconds`; sign steps, plans, gains and statuses are still compared. A
seeded sample of 4 pieces from parts 0 and 3 then replayed identically. The
certificates were not changed. The local checks before that push had
covered the chart, joins and EY43 replays but not the cone replay.

## W10. A soundness probe with a box-specific premise

The fold-scale probe of `negative_tests_w.py` reruns the chart procedure
with a gain slab chosen below the fold and must not certify a cycle there.
Its slab [5.19228, 5.192289] had been chosen below the B1 fold
(κ_F ≥ 5.1922901). On B2 the fold reaches down to 5.1922871, so cycles with
gains in that slab exist, and the chart certified one (CONVEX); the probe
reported a failure although the procedure behaved correctly. The probe now
takes its slab as [κ_F,lo − 9.1·10⁻⁶, κ_F,lo − 10⁻⁷] from each box's
certified fold bound; it then passes on both boxes (OUTSIDE), and the 43
ledger corruptions are rejected on both boxes.

## W11. A common gain slab for a union of boxes

The first version of `wunion.py` stated the union classification on one
common slab [max K_LO, min K_TOP]. Run on B2 and B3 it rejected its own
output: max K_LO = 5.192292 (the B3 bottom) lies above the B2 fold surface,
whose minimum is 5.1922871. Across B2 ∪ B3 the fold surface rises by about
1.1·10⁻⁵, more than the gap of 6·10⁻⁶ between the two slab bottoms, so no
single lower slab end serves both boxes. The union statement now uses the
slab of the box that contains each width (on the common face, the union of
the two slabs), and `wunion.py` checks instead that the two fold enclosures
intersect on the face. No certificate changed.

## W12. Zone P− cone over an E_z range of 4·10⁻⁴ (B5), and a pipeline gap

Box B5 = [2/5, 23/50] × [859/2000, 4299/10⁴] has twice the E_z range of B2.
Its cone was run on nine κ sub-slabs of width 4.7·10⁻⁶ (B2: five of
4.9·10⁻⁶). In every part 74–76 of the 596 pieces (indices 220–297, the
pieces that failed in W1) returned NOSIGN
(`box_B5/failed_W12_cone_part{0..8}of9.jsonl`).

*Cause.* The width of the box in E_z, which enters these pieces as an
untracked ball: with the same κ sub-slab, the E_z sub-box
[859/2000, 4297/10⁴] (range 2·10⁻⁴) passes the failing pieces 220, 224, 240,
260, 280, 297 (upper) and 222, 262 (lower) with the usual sign steps.

*Pipeline gap.* `wcone.py` exited 0 although pieces were NOSIGN, so
`run_box.sh` went on to the exterior, the physical cells and the chart. The
exterior (476 strips) and the cells (405 leaves) do not use the cone and are
unaffected. The chart, which needs the cone ledger for c-bounds on
δ ≤ CONE_TOP, marked every such cell OPEN ("no cone ledger for box B5")
without certifying anything, and began halving them; it was stopped after
74 records (`box_B5/failed_W12_chart_results.jsonl`, 40 DEC and 34 OPEN).
No B5 claim was made.

*Fix.* (i) The cone is certified on a grid of κ sub-slabs × E_z sub-boxes:
`wslab.CONE_EZ` (2 for B5 and B6, 1 otherwise) and part k covers κ sub-slab
k mod CONE_PARTS and E_z sub-box ⌊k/CONE_PARTS⌋ (`wconfig.cone_sub_box`);
`wconfig.load_cone_parts` checks that every part certifies the same plan,
that for each E_z sub-box the κ sub-slabs tile the slab, and that the E_z
sub-boxes tile the E_z range of the box. Boxes B1–B4 are unchanged
(CONE_EZ = 1, the same files and checks). (ii) `wcone.py` now exits 1 when a
piece does not pass, and `run_box.sh` has a stage `cone_check`
(`load_cone_parts`) before the exterior, so a box without a complete cone
stops before any chart cell is run.

## W13. Chart over an E_z range of 4·10⁻⁴ (B5)

With the cone of W12 complete, the B5 chart was rerun (13:15–14:19). It
certified the Hopf cell, 16 CONCAVE cells, 51 DEC cells up to δ = 0.031 and
CONVEX cells from δ ≈ 0.0336, but the cells in [0.031, 0.0336] were OPEN:
their slope enclosures reach +1.4·10⁻⁴ to +2.7·10⁻⁴ and their h″
enclosures, e.g. [−0.0074, 0.160] at δ = 0.0325, contain 0. In the
floating-point model of WIDTHS.md §9 the true h″ there is ≥ 0.065 for every
width in B5 (the inflection point δ_F/√3 ≤ 0.0243), so the enclosures are
wide by about 0.07 in h″ and 8·10⁻⁴ in the slope. This width comes from the
E_z range of the box, not from the cell width (the h″ lower ends move
across the 1/8000 cells only by the δ-variation of the true h″), so halving
in δ cannot close the gap; the run was stopped after 95 records
(`box_B5/failed_W13_chart_results.jsonl`: CONCAVE0 1, CONCAVE 16, DEC 51,
CONVEX 4, OPEN 23). B5 is not certified. The region below B2 is covered
instead by boxes with an E_z range of 2·10⁻⁴ (B8–B11; B12: 10⁻⁴), the range
that certifies for B2–B4. The boxes B6 and B7, configured with ranges
3·10⁻⁴ and 2·10⁻⁴ but never run, were replaced by B10–B12.

## W14. Fence pad halving in the exterior of B9; incomplete stages exiting 0

The B9 exterior (19:43–20:45) excluded every strip except those meeting
y ∈ [3.0805, 3.0824], where the lower fence (the validated backward orbit
of (1/2, y₁, ridge(y₁) − pad), Lemma F) failed at every step size
(`why: h`). The strip procedure inherited from `global-closure/exterior.py`
halves the pad at every split, so repeated fence failures drove the fence
points to within 3·10⁻⁸ of the floating-point escape-type boundary, where
the escape-type boundary is steep (ridge slope about −65 in z per unit y)
and the backward orbits cannot be validated; the 4963 records end with
2877 OPEN strips of width 7·10⁻⁷ (`box_B9/failed_W14_exterior_results.jsonl`).
A changed floating-point guide (separate widths in tanh(y/E_y) and
tanh(z/E_z)) moves the ridge by less than 10⁻⁸ and does not help. With the
pad held at 2·10⁻³ the strips [3.0805, 3.0808], [3.0813, 3.0816],
[3.0821, 3.0824] and [3.07929, 3.08236] are all EXCLUDED (pads 5·10⁻⁴ and
10⁻³ fail). For B9–B12 a fence failure now doubles the pad of the
children, up to 2·10⁻³, instead of halving it (`wconfig.FENCE_PAD_UP`);
B1–B4 and B8 keep the original rule and replay unchanged. The pad is a
procedure parameter, recorded in each strip and used by the replay.

The same run showed a second pipeline gap of the kind found in W12:
`wexterior.py` printed W_EXTERIOR_INCOMPLETE but exited 0, so `run_box.sh`
would have gone on to the physical cells and the chart. `wexterior.py`,
`wcells.py` and `wchart.py run` now exit 1 when a leaf is not certified
(OPEN; for the exterior and the cells, any status other than EXCLUDED); the
ledgers of B1–B4 and B8 meet these conditions. The B9 chain was stopped at
20:46 and the exterior restarted at 20:50.

## W15. Physical cells just below the chart in B10

The B10 physical cells (01:57–02:46) certified everything except y ∈
[7.9219, 7.9242], i.e. δ ≈ 0.076–0.078, just below the lower end
Y_STAR − 2/100 = 7.92786 of the chart. There stage 1 cannot exclude the
slab (its κ enclosure has radius about 5·10⁻⁴ over the E_z range of the
box) and stage 2, the second-order gain enclosure, fails: the enclosure of
d²e/d(·)² is about ±2·10³ and the Krawczyk image for κ has radius 0.017,
far wider than the slab. In B9 the same cells were excluded in stage 1;
toward smaller E_z the attracting branch leaves the slab at larger δ
(floating-point survey), so the gain of these cycles comes closer to
K_TOP. Halving to width 3·10⁻⁵ did not help (984 records,
`box_B10/failed_W15_cells_results.jsonl`). The chart method (blow-up
coordinates, E_z tracked) is the one built for this band: B10 now uses
CHART_EXT = 27/1000, as then configured for B11 and B12 (changed in W16), so the chart covers δ ≤ 0.0791 and the
physical cells end at y = 7.920859. The B10 exterior (480 strips, all
EXCLUDED) and cone do not depend on the chart extension and are kept. The
cells and chart were restarted at 02:47.

## W16. Physical cells just below the extended chart in B11

With CHART_EXT = 27/1000 (D_EXT = 0.0791) the B11 physical cells (07:13–07:52)
left y ∈ [7.9058, 7.9209], i.e. δ ≈ 0.079–0.094, OPEN after four rounds of
halving (833 OPEN records among 1341, `box_B11/failed_W16_cells_results.jsonl`,
`box_B11/logs/failed_W16_cells.log`). Stage 1 stalls: its κ enclosure has
radius about 7·10⁻⁴ there, independent of the E_z range (a test cell with the
E_z range halved gives the same radius) and of the cell width, while the
floating-point branch gain at δ ≈ 0.088 lies only about 1.8·10⁻⁴ above K_TOP
at E_z = 4291/10⁴ (2.1·10⁻⁴ at 4293/10⁴, where the B10 cells still
excluded). Thirty stage-1 rounds raise the lower gain bound only to
K_TOP − 1.8·10⁻⁵; stage 2 (the second-order enclosure) fails as in W15.
The radius is the conditioning of the physical return map near the
equilibrium, which is what the blow-up chart removes. c2eps.wbounds already
carries the Cauchy bounds W1X, W2X for |δ| ≤ E_y·3/10 = 0.12, so B11 and B12
now use CHART_EXT = 58/1000: the chart covers δ ≤ 0.1101 and the physical
cells end at y = 7.889859. The `D_EXT ≤ 8/100` assertion of `wslab.py` (the
range of W1, W2 alone) is replaced by `D_EXT ≤ 12/100`. The B11 exterior and
cone do not depend on the chart top and are kept; the cells were restarted at
07:53.

## W17. Box-inclusion check of the Hopf surface stage

The first B12 stage (`hopf_surface.py`, 11:07) stopped at its final
assertion that the box lies in the Proposition W box. The assertion
compared arb balls of the rational ends; B12 is the first box whose end
E_z = 429/1000 coincides with an end of W, and the two balls of 429/1000
overlap, so `≤` could not be certified. Only the bookkeeping check was
affected; it now compares the exact rationals. The Hopf surface records of
the other boxes are reproduced byte for byte.

## W18. Decimal quotations rounded inward

The certificates compare exact rationals, but the documents quote decimal
roundings, typed by hand for B4 and B8–B11. An audit (`audit_decimals.py`,
written for this purpose) compares every quotation with the exact ends of
`assembly.json`, `derived.json`, `union/*.json` and `margins.json`, and found
50 quotations rounded inward in the last digit, e.g. the B10 fold
enclosure quoted as κ_F ≥ 5.192261657093 against the certified
5.1922616570925…, the B9 separation upper end 3.64265006·10⁻⁵ against
3.642650061…·10⁻⁵, and margins such as "OUTSIDE gains ≥ K_TOP + 1.60·10⁻⁷"
against 1.596·10⁻⁷ (B10). Each was replaced by the outward rounding with the
same number of digits (the same slip as `AUDIT.md` A10 for B1 and B2). One
automatic replacement matched another box's value and was reverted (B2's
curvature bound −0.0130 is correct); 17 reviewed quotations of this kind
(correct for their own box or table, or floating-point survey values) are
listed in the script. The audit now runs in CI and fails on any inward quotation.
No certificate or theorem statement changes beyond the last digit of the
quoted decimals.

Extending the scientific-notation candidates of the audit from three to two
significant digits (15:17) flagged four more quotations: the B4 and B10
OUTSIDE margins in WIDTHS.md §9, quoted as 1.6·10⁻⁷ against 1.58·10⁻⁷ and
1.596·10⁻⁷ (now 1.5·10⁻⁷), and two approximate values that are not bounds
(the survey separation at E_z = 431/1000 in REPORT.md §7 and the rise of the
fold surface across U in WIDTHS.md), now marked "≈". The fixed-point
candidates still start at three decimals; two-decimal quotations in the
documents are ratios and estimates, not certificate bounds.

## W19. Negative controls that assumed four cone parts

The first `post_box.sh` run for B13 (20:07) stopped inside
`negative_tests_w.py`: the controls "cone part file removed" and "cone
piece of another κ sub-slab" addressed the cone parts 2 and 3 by fixed
index, and B13 has three cone parts (B14 two). The certificates were not
involved. The two controls now use parts min(2, n − 1) and
min(3, n − 1) / min(2, n − 2) of the n parts, which is the same choice as
before for every box with at least four parts (B1–B4, B8–B12), so their
logs are unchanged; for B13 both corruptions are rejected.

The workflow had the same assumption: its cone replay step required at least
four cone part files (`test "$n" -ge 4`), so the B13 job of both CI runs on
`ea4cf14` failed at that step (push run 51660805754, 22:08; pull-request run
51660812034, 22:29) after its manifest, assembly and negative-control steps
had passed; every other job that completed in those runs passed (79 of the
123 jobs in the push run, 38 in the pull-request run). The runs were
cancelled at 01:06. The step now requires the number of part files to equal
the configured number of cone parts of the box (`wslab.NCONE`), a stricter
test.

## W20. A chart label stronger than its rounded record (B14)

The first exact assembly of B14 (00:48) stopped with "INC slope
247659/10000000": the chart cell [0.0247659, 0.025] (the cell of width
2.34·10⁻⁴ between the initial grid near the Hopf point and the refined fold
block) carried the label INC from the cell procedure, whose Arb slope bound
over the cell was ≥ 5.45·10⁻⁷, while the assembly, which re-derives every
label from the outward-rounded record (centre slope ball
[1.46463·10⁻⁴ ± 1.30·10⁻⁴], curvature ball [0.06404 ± 0.0772], radii
printed with three digits), obtained the slope bound −6.8·10⁻⁸. The
assembly is the stricter of the two and its rejection is correct: the label
was not certified by the record. No other ledger was affected: re-deriving
every label of B1–B13 with the assembly criterion changes nothing.
`wchart.py` now checks every label of a cell whose gain enclosure meets the
slab with the assembly criterion (`assembly_label`) and reports the cell as
OPEN otherwise, so that it is halved; records written before the check are
re-read the same way. Cells whose gains miss the slab keep their label (the
assembly does not use it), so ledgers that passed the assembly replay
unchanged. The B14 chart was resumed (the cell was halved into two INC
cells), followed by new Floquet bounds and joins; the logs of the first run
are kept as `box_B14/logs/*_before_W20.log`.

The same difference affects the margins quoted in the documents. They were
read from the cell-procedure bounds (`margins.json`), which are rigorous
Arb enclosures replayed exactly by `verify_w.py`, but are not the bounds the
acceptance test re-derives. Every `margins.json` now also carries the
assembly re-derivations (`assembly_*`; the earlier fields are unchanged and
the CI comparison regenerates both), WIDTHS.md §7t tabulates them for every
box with an exact check in `audit_decimals.py`, and the B14 margins are
quoted from the assembly. In every box both kinds have the required sign;
the largest gaps are the DEC slope of B8 (−1.02·10⁻⁶ against −1.25·10⁻⁷)
and the INC slope of B14 (5.46·10⁻⁷ against 5.09·10⁻⁸).

In B16, where the check ran from the start, it withdrew one label during
the chart run: the cell [0.0002382, 0.0002977] next to the Hopf cell had a
cell-procedure DEC slope bound ≤ −1.9·10⁻⁹, but the bound re-derived from
its rounded record is ≤ +6.2·10⁻¹⁰. The cell was reported OPEN, halved, and
both halves certified DEC (slopes ≤ −3.1·10⁻⁷ and ≤ −7.7·10⁻⁷).

In B21 it withdrew one label: the cell [0.0147659, 0.0152659] beyond the
fold had a cell-procedure INC slope bound ≥ 4.0·10⁻⁸, but the bound
re-derived from its rounded record is only ≥ −1.8·10⁻⁷. The cell was
reported OPEN, halved, and both halves certified INC (slopes ≥ 4.6·10⁻⁵ and
≥ 5.3·10⁻⁵).

## W21. A decimal-audit match that ignored superscript digits

The B16 text quotes the re-derived slope bound "+6.2·10⁻¹⁰" (W20).
`audit_decimals.py` reported it as an inward quotation of a B13 trace
bound, 6.2·10⁻¹ (exact 0.6181…): its pattern ended with `(?![\d])`, and
superscript digits are not matched by `\d`, so the candidate "6.2·10⁻¹"
matched the first characters of "6.2·10⁻¹⁰". The look-ahead now excludes
superscript digits as well. The error could only produce false reports, not
hide an inward quotation (a candidate with a two-digit exponent is matched
in full); with the fix no earlier quotation changes status.

## W22. A manifest line hashed from the working tree, not the commit (`01dedfa`)

`SHA256SUMS` is regenerated at each result commit over the git-tracked
files. At `01dedfa` (Theorem W21) the box B22 was running, and its result
directory was already tracked through a checkpoint commit (09:47). The
manifest was computed from the working tree, where
`box_B22/exterior_results.jsonl` had grown since that checkpoint, while
the commit kept the checkpoint version; the manifest line for that file
did not match the committed file, and the CI step `sha256sum --check
--strict SHA256SUMS` would have rejected the commit. No certificate was
affected. The manifest is now computed from the staged contents
(`git show :./<file>`), which are exactly what is committed; for
`01dedfa` the regenerated manifest differs in that one line and checks
cleanly in a fresh checkout. The CI runs on `01dedfa` were cancelled in
favour of the corrected head.

## W23. Manifest not updated by the CI-record commits

The CI runs of a result commit finish after it is pushed, so their outcome
was recorded in `REPORT.md` §8 and `CHRONOLOGY.md` by later commits marked
`[skip ci]`. Those commits changed two files listed in `SHA256SUMS`
without regenerating it, so at each such head (for example `f78d480`,
`6ad2592`, `3091666`, `026808a`) `sha256sum --check SHA256SUMS` reports
two mismatches, `REPORT.md` and `CHRONOLOGY.md`. Every result commit that
CI ran on (all heads not marked `[skip ci]`, apart from `01dedfa`, W22)
passed the manifest step, and no certificate file was touched by a
CI-record commit. The baseline `8396f69` checks cleanly in
`research/hopf`. From this point on, no commit follows the final result
commit; the outcome of its CI runs is recorded in the pull request.

## W24. Fold blocks that did not refine the initial chart grid (B4, B13–B22)

`wchart.initial_cells` builds the grid in two loops: the grid of
`../hopf/chain.py` on [0, 25/1000 + 10⁻¹³] (widths up to 1/2000), then
cells of width 1/2000 with the fold block refined to width 1/8000. The
fold block is applied only in the second loop. For B15–B22 the whole
block lies below 25/1000 + 10⁻¹³, so it refined nothing: all 13 to 15
initial cells in the block have width 1/2000, and the fold cells of
widths 1.25·10⁻⁴ and 6.25·10⁻⁵ reported for these boxes came from the
adaptive halving of OPEN cells. For B4, B13 and B14 the part of the block
below 25/1000 + 10⁻¹³ ([0.024, 0.025), [0.0205, 0.025) and [0.0185,
0.025)) was not refined either. Found while reading the B23 chart log
(13 OPEN cells of width 1/2000 in [0.007, 0.0125]).

No certificate is affected: the exact assembly and the replays check the
chart leaves (their tiling of [0, D_EXT], labels and joins), not the
initial grid, and every leaf was certified as recorded. The cost was
higher than necessary (each halving level of a fold cell is computed and
then discarded). The fold-block intervals quoted for B15–B22 in
`WIDTHS.md` and `REPORT.md` describe the configuration in `wchart.py`,
not the grid that was run; the notes added there say so. B23 was run with
the same initial grid as B22 (its fold block is not applied either). For
B24 the initial grid is refined directly (`wchart.py`, PRESPLIT): each cell
of the common grid is divided into the number of equal parts that the
halvings of the B23 chart produced, with the fold zone moved down by
7·10⁻⁴ to follow δ_F. The grids of B1–B23 are unchanged.

## W25. Floquet bound lost on a wide chart box (B25)

The first run of `wfloquet.py` for B25 gave tr DP ≥ −0.0091 on the INC
chart cell [0.0132659, 0.0137659], the first cell of width 5·10⁻⁴ after the
refined part of the initial grid; all other 100 boxes passed (tr ≥ 0.0476,
det ≤ 0.8499). The stage printed W_FLOQUET_FAIL but exited 0, so the
pipeline went on to the joins; the exact assembly then stopped on
"chart floquet bounds 132659/10000000", as it should. The run is kept as
`box_B25/logs/floquet_whole_box_only.log` (its `floquet.json` is in the
checkpoint `d84a486`).

The failure is wrapping, not dynamics: on the two halves of the same cell
the bound is tr ≥ 0.669. The physical box of a chart cell [d0, d1],
y ∈ [8 − d1, 8 + 10⁻¹³ − d0], z ∈ [1 + d0 c_lo, 1 + d1 c_hi], κ ∈ K_κ,
contains every crossing of the cell because y = p_y − δ and z = 1 + δc with
c ∈ [c_lo, c_hi], c_lo > 0; for every [a, b] ⊂ [d0, d1] the box
y ∈ [8 − b, 8 + 10⁻¹³ − a], z ∈ [1 + a c_lo, 1 + b c_hi], κ ∈ K_κ contains
the crossings with δ ∈ [a, b] by the same argument. `wfloquet.py` now cuts
a chart box whose bounds fail into 2, 4, 8 or 16 equal δ-pieces and records
the pieces when all of them pass; the record's `tr_lower` and `det_upper`
are then the minimum and maximum over the pieces, and the whole-box values
are kept as `whole_box_tr_lower` and `whole_box_det_upper`. The pieces are
computed from the chart box alone, so the complete replay (`verify_w.py
floquet`) recomputes them. `wassemble.py` checks that the pieces tile
[d0, d1], rebuilds each piece box from the chart record's K box, and
checks the bounds of each piece; four negative controls (a piece removed,
a piece bound not positive, a piece box moved, the pieces dropped) are
added for boxes whose Floquet ledger has pieces, so B25 has 47 controls.
`wfloquet.py` now also exits non-zero on W_FLOQUET_FAIL. A cell that passes
on its whole box is recorded exactly as before, so the Floquet ledgers of
B1–B24 are unchanged (B24: seeded replay of 8 records accepted with the new
code; B25: complete replay accepted).

The same width effect sets the smallest trace bounds of B24 and B25
(0.0483 and 0.0476, on the cell [0.0137659, 0.0142659] of width 5·10⁻⁴);
they are not a trend of the multipliers toward the Bautin width.
