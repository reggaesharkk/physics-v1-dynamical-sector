# Failed attempts, corrections and abandoned routes (Bautin box)

Entries are in the order in which they occurred (UTC, 28 December 2026).
None of them affects a certificate of the parent phase (`../widths`).

**B1. Approaching E_B by further δ-chart boxes (route abandoned).** The width
boxes B1–B25 need the label word CONCAVE0 CONCAVE* DEC* CONVEX+ INC+ of the
δ-chart. At the Bautin width h″(0) = 2K_s(0) = 0 (Proposition M), so no box
containing E_B admits the label CONCAVE0, and the certified curvature
margins of B25 were already of the order of the enclosure widths
(`../widths/WIDTHS.md` §7zp). The δ-chart is kept only for completeness
(statuses UNIQUE, OUTSIDE, EXCLUDED, no second-order labels); the shape of
the branch comes from the symmetric s-chart (`BAUTIN.md` §§4–6).

**B2. Correlation loss in the parametric Krawczyk operator (corrected).**
The first s-chart test cell [0, 10⁻⁵] × E certified a unique zero, but with
useless enclosures: gain radius 3.8·10⁻⁵, K′ ∈ [−0.17, 0.17],
K″ ∈ [−115, 174]. Diagnosis: the product of the preconditioner C with the
residual box R(y_c; S, E) loses the correlation between the six components
(the radii, about 5·10⁻⁵, were the genuine variation of R in s); in
addition the C¹-over-box Jacobian wraps about 80 times in the s direction,
and the genuine second derivatives in s are large (R₅,ss ≈ 614,
R₄,ss ≈ 348). Fix: the mean-value form (C·R_s)·[±h_s] + (C·R_E)·[±h_E] at
the cell centre, intersected with the direct enclosure (`schart.py`). The
gain enclosure went from ±5.7·10⁻⁶ to ±1.4·10⁻⁸ and K″ to [19.8, 40].

**B3. Tangency on the first δ-cell (corrected).** The δ-chart cell
[0, 1/2000] came back OPEN (tangency of the return window, after 146 s).
The chain grid of the width boxes, starting with [0, 10⁻⁵], certifies:
[0, 10⁻⁵] is UNIQUE (64.5 s; κ = 5.19230769230785 ± 1.74·10⁻⁸,
det B̃ ≈ 0.2628).

**B4. The δ-chart link lies further out than planned (corrected).** The cell
[0.024, 0.0244] is UNIQUE but not OUTSIDE: its gain enclosure
5.1923123313 ± 2.15·10⁻⁶ meets K_TOP because of the width of the E_z range.
So δ_link ≈ 0.025–0.0275, and the s-chart top S_TOP was raised from its
first value to 7·10⁻⁴ (δ₊(S_TOP) ≈ 0.02756).

**B5. Decimal strings are not uniqueness domains (corrected).** The recorded
Arb strings of the result enclosures are outward roundings; reading them
back does not give the boxes on which uniqueness was proved, and a
uniqueness statement holds only for the box actually used. `bexact.py`
records the exact rational ends of the boxes U₀, U and Y used, and
outward dyadic enclosures of the results.

**B6. U ⊄ U₀ in the δ-chart (proof corrected).** On the test cell
[0.05, 0.051] (OUTSIDE, κ = 5.19238014504 ± 1.52·10⁻⁵, 243.9 s) the final
Krawczyk box U is not contained in U₀ in the κ component. The first draft of
the openness step of Lemma I assumed U ⊂ U₀. Corrected: the iteration
`krawczyk_cell` keeps every zero of U₀ in the current box, so every zero in
U₀ lies in the final box U, and uniqueness in U suffices (`BAUTIN.md` §7).

**B7. Wide δ-cells near the link (corrected).** The cell [0.03, 0.031] of
width 10⁻³ is UNIQUE but not OUTSIDE (κ = 5.1923187604 ± 9.82·10⁻⁶; the
gain enclosure is about 3.7 times wider than on cells of width 1/2000).
Cells of width 1/2000 are used up to 0.035 and every UNIQUE cell beyond
D_FORCE = 55/2000 is halved (`bchart.py`). Tests of the edge cells
[0.0275, 0.028] (OUTSIDE, lower gain end ≈ K_TOP + 1.9·10⁻⁶, 302.5 s) and
[0.033, 0.0335] (OUTSIDE, 284.0 s) confirmed that S_TOP = 7·10⁻⁴ reaches the
link.

**B8. Anchor slope (assembly corrected before use).** The first anchor check
compared γ with the c-component of U₀; the δ-chart variable is the crossing
slope c₊ = (γ + ρβ_z)/(1 − ρβ_y). The check uses the recorded enclosure of
c₊ over the first s-cell.

**B9. Reach of the s-chart (assembly corrected before use).** The first check
of δ₊(S_TOP) ≥ δ_link used the lower end of the δ enclosure of the last
cell, which bounds δ₊ over the whole cell, not at S_TOP. It uses the point
bound δ₊(S_TOP) ≥ r − S_TOP·sup β_y with a rational r ≤ √S_TOP.

**B10. Floquet entries on OUTSIDE leaves (assembly corrected).** The first
check required trace and determinant bounds on every leaf before the link,
OUTSIDE leaves included. An OUTSIDE leaf holds no cycle with gain in the
slab; the check is on the UNIQUE leaves.

**B11. Point-jet driver (corrected before any record).** The first draft of
`bpoint.py` read a key that `bautin_locate.json` does not have and carried
a placeholder normal-form line. It reads `bracket.E_lo`, `bracket.E_hi` and
evaluates the closed-form coefficients over E_z ∈ [a, b].

**B12. Exact replay boxes (corrected).** The first reconstruction of a
recorded s-cell box from its exact ends (`arb(m, r)` with m, r read as
rationals) did not reproduce the ends, because Arb stores the radius with a
30-bit mantissa. `schart.exact_box` tries the candidate doubles for the
radius and accepts only an exact reproduction of the recorded ends;
otherwise the replay is rejected.

**B13. Fold upper bound valid only at the column centre (assembly
corrected).** The upper bound of the fold value per column used the point
enclosure K(s_c; E_c) at the centre E_c of the column, which bounds the gain
at E_c only. It now uses min(K over the cell, K(s_c; E_c) + sup|K_E|·w_E/2)
(`bassemble.k_upper`), valid for every E of the column.

**B14. Centre zero not tied to the cell (assembly corrected).** K′(s_c),
used in the INC label through the mean-value form, is computed at a point
Krawczyk box at the cell centre. The assembly did not check that this zero
is the zero of the cell. It now requires its enclosure to lie in the cell
box Y; every cell satisfies it.

**B15. Continuity of K_s(0; ·) across columns (gap closed).** Within a column
the first s-cell carries one zero curve; nothing tied the zero curves of
adjacent columns at their common face, so "K_s(0; ·) is increasing on each
column" did not give a single sign change on N. Added E-joins: at s = 0 and
each interior face E*, a point Krawczyk box whose image lies in the first
cell boxes of both columns (`schart_run.py ejoins`).

**B16. Point jets tied to the column zeros (gap closed).** The sign of
K_s(0) at the bracket ends a, b and the jets over [a, b] come from separate
point boxes (`bpoint.py`). The assembly now checks that these boxes lie in
the first s-cell box of the column that contains a, b and [a, b], so the
jets are those of the s-chart branch.

**B17. Cone parts computed with the registry of the full slab
(recomputed).** `run_widths.py` imported the box registry before executing
the driver, so the κ sub-slab that `../widths/wcone.py` sets for its part
(environment variable KSLAB, read when the registry is imported) never
reached the registry: both parts were computed with the slab ends of the
full slab, part 1 (κ ∈ [103846163/20000000, 1622597/312500]) also with the
slab ball of the full slab (κ radius 4.11·10⁻⁶ instead of 1.86·10⁻⁶), and
both were recorded with their sub-slabs in the `kslab` field. A
computation for the full slab covers each sub-slab, so the pieces were
valid, but the records did not describe the computation, and a replay that
sets the sub-slab would not reproduce them. `run_widths.py` now sets the
sub-slab (and the E_z sub-box) of PART=k before the registry is imported,
as `wcone.py` and `verify_w.py` do, and both parts were recomputed: all 596
pieces of each pass again; in part 0, 99 records differ from the first run,
only in the step at which the sign was established (`sign_step`). The first
records are kept in `box_BA/superseded_cone_fullslab/`. The δ-chart, the
only consumer of the cone knots, was started after the recomputation.

**B18. Physical cells just below the chart (chart extended).** With the
chart extension 2/100 of the width boxes (Y_STAR_W = 7.927858875128,
δ-chart top 0.0721411248721) the physical cells of BA (13:19–14:00) were
certified on [Y_B, 7.919155750128] (313 EXCLUDED leaves) and failed above:
after four rounds of halving, 654 cells of width 1.6·10⁻⁵–3.1·10⁻⁵ remained
on [7.919156, 7.927859] (δ ≈ 0.072–0.081), and of the 412 cells of the
fourth round 327 were OPEN, a fraction that grew from round to round (60 %,
67 %, 72 %, 79 %). Stage 1 stops with "no gain contraction": at δ ≈ 0.072
the return image of a cell overlaps the cell (P_y ∈ [7.927823, 7.927929] for
y ∈ [7.927843, 7.927859]) and the κ enclosure has radius about 8.5·10⁻⁴,
while the branch gain there lies only about 4·10⁻⁴ above K_TOP (estimate
from the quadratic model of `BAUTIN.md` §9, not certified). This is the
conditioning of the physical return map near a weakly damped focus, the
case of `../widths/FAILED.md` W15 and W16 (boxes B10–B12), and halving does
not remove it. As there, the chart is extended: BA uses the chart extension
3/100 (`wslab.py` of this directory), so the δ-chart covers
δ ≤ 0.0821411248721 (the Cauchy bounds W1X, W2X of `c2eps.wbounds` hold for
|δ| ≤ 0.12) and the physical ledger ends at Y_STAR_W = 7.917858875128, the
midpoint of an initial cell that the run had halved and whose lower half was
EXCLUDED. The 489 records below the new end are kept in
`box_BA/cells_results.jsonl` and give the 313 EXCLUDED leaves of the new
ledger without new computation; all 1233 records and the log are in
`box_BA/failed_B18_cells_results.jsonl` and
`box_BA/logs/failed_B18_cells.log`. The exterior strips and the cone do
not depend on the chart extension and are kept; the δ-chart had not been
started.

**B19. Run time in a compared record.** `bautin_locate.json` records its
own run time (`sec`), and the CI step that recomputes it compared the whole
file byte for byte, which would have failed on every run (as
`../widths/FAILED.md` W9). Found by rerunning the step locally: the
recomputed file differs from the committed one only in `sec` (0.7 s
against 1.0 s). The step now compares the parsed records without `sec`;
the committed file is unchanged. The other recomputed files compared in CI
(`box_BA/assembly.json`, `union_U21_BA.json`) carry no run times, and the
replays compare fixed key lists without `sec`.

**B20. Wrapping in the first evaluations of Proposition G.** Two first
versions of `l1_structure.py` failed to certify, without any error in the
mathematics:
(a) G3 evaluated l1 at E_lo and E_hi with the coefficients c_i as single
balls over the E_y data box. Each c_i is known to about 5·10⁻¹³ there, so
the enclosures [1·10⁻¹² ± 9.3·10⁻¹³] and [0 ± 1.6·10⁻¹²] did not separate the
signs at the two ends of the bracket. Replaced by the mean value form in
the data (p_y, T′, T″, T‴) around the idealized data, with the partial
derivatives over the box by dual numbers: radius 5.6·10⁻¹⁴, signs certified.
(b) G4 evaluated a = κ_H·2u/sinh(2u) on whole pieces u ∈ [k/100, (k+1)/100]:
on [1/100, 2/100] numerator and denominator each vary by a factor two, the
quotient ball is [0.5, 2] and the bound of l1 was [± 2.63]. Replaced by
the monotonicity of x/sinh(x) and of u²sech²(u) (below u = 119/100, where
u·tanh(u) < 1), giving sup l1 ≤ −0.2245 on (0, 6/5].

**B21. Two hostile controls of Corollary G that did not fail.** The first
control of `bautin_curve.py` evaluated the curve certificate on the bracket
[431/1000, 4311/10⁴], which contains no zero of l1 (l1 > 1.9·10⁻⁵ there), and
the second on a bracket of width 10⁻⁹ placed 10⁻⁹ above E_hi. Both were
certified, because the check that l1 vanishes on the bracket used the plain
ball enclosure of the recursion over the E_z ball, whose radius
(8.4·10⁻¹² on the true bracket, far more on the wide one) exceeds |l1| on
these brackets: the control could not detect a misplaced bracket. The check
now uses the mean value form l1(mid) + dl1·[−r, r] (radius about
1.72·10⁻¹² on the true bracket), and both corrupted brackets are rejected; a third control
(a wrong y-gate slope T′ = 1/100) is rejected as well. The certificate
itself (l2 < 0, dl1/dE_z < 0, crossing rate > 0, third eigenvalue < 0) was
not affected: those are sign conditions that hold on any bracket near E_B.

**B22. Floquet bounds on the physical box fail for the small cycles.** The
first Floquet run on BA used the routine of `../widths/wfloquet.py`: the
variational equation integrated from the physical box of the leaf (the
crossing box of every cycle of the leaf with gain in the slab). It failed
on 37 of the 67 UNIQUE leaves, all with δ < 0.0103 ('return speed',
'return window', 'tangency' and 'return tube'); the other 30 passed (7 of
them only after splitting), with tr ≥ 0.0372 and det ≤ 0.8615. The cause is
geometric, not a defect of the bounds: near p the box is not small compared
with its distance from p, and the speed across the section is proportional
to δ, so the validated return of the box degenerates as δ → 0. The width
boxes never met this, because their δ-charts certify the Floquet bounds on
cells at δ ≥ 0.0149 and the Hopf cell by the chart itself. Replaced by the
same integration in the blow-up chart of the δ-chart (BAUTIN.md §8), where
the return is uniform in δ and is conjugate to the physical return for
δ > 0: all 67 leaves certify with one piece, tr ≥ 0.6315 and det ≤ 0.2806.
The failed run is kept as `box_BA/failed_floquet_physical.json` and
`box_BA/logs/failed_floquet_physical.log`.
While testing the new routine on the leaf [0, 10⁻⁵], the printed trace ball
"[+/- 1.26]" was read as a ball containing 0, and a split of the δ-range into
ten pieces was explored. The ball did not contain 0: Arb prints "+/-" with
no midpoint digits whenever no digit of the midpoint is certain, and the
exact outward lower end was 0.6315. The records now store exact outward ends
(`tr_out`, `det_out`) and the assembly reads only those; no printed ball
enters a certificate.

**B23. Three assembly checks that rejected correct data on the first BA
run.** The first exact assembly of the complete BA data failed three times,
each time on a check that was stricter than the mathematics, never on the
data; each check was corrected before the first pass.
(a) 'return window not in U0': the check compared the recorded return-time
ball with U₀[1]. The record keeps that ball only as a display string, with
the radius rounded up to three digits, so it exceeds U₀[1] at its ends on
107 leaves although U₀[1] = τ ∪ [predictor ± 10⁻⁴] contains τ by
construction (asserted on the Arb ball in `../widths/wchart.py`, `cell`, and
re-executed by the complete δ-chart replay). The assembly now checks only
that the midpoint of the display ball lies in U₀[1].
(b) δ-joins (I2): the check required the right-end enclosure of each leaf
in U₀ of the next leaf. That holds on 46 of the 67 joins; on 19 the
enclosure lies in the final box U of the next leaf instead, and on 2 the
left-end enclosure of the next leaf lies in U of the leaf. Both forms
identify the two zero curves at the common end (the zero in U is unique), so
(I2) now accepts the three forms (BAUTIN.md §7).
(c) Gain floor: the check required the cell enclosure of K on every s-cell
above K_LO. Those enclosures, over s-cells of width 4·10⁻⁵ and E_z-columns of
width 10⁻⁵, are about 6·10⁻⁶ wide, wider than the slab, while the fold lies
at most 9.2·10⁻⁸ below κ_H. The check was replaced by the Taylor bound
of Section 9, K ≥ κ_H − q₂²(E_hi − 431041/10⁶)²/(2m) ≥ 5.1923075979 on the
whole box, more than 1.69·10⁻⁶ above K_LO, checked in exact arithmetic; the per-column
fold enclosures use the same bounds. The control that lowered one cell
enclosure below K_LO was replaced by two controls that break the floor
through m and q₂.

**B24. A soundness probe chosen inside the resolution of the δ-chart.** The
probe P4 of `negative_tests_b.py` gave one δ-cell, [1/200, 11/2000], the gain
slab [K_LO, κ_H − 2·10⁻⁷], which lies below the fold surface (κ_F ≥
κ_H − 9.2·10⁻⁸ on BA), and required the cell to certify no cycle. It returned
UNIQUE with the gain enclosure [κ_H − 1.27·10⁻⁶, κ_H + 1.31·10⁻⁶]: the
δ-chart works over the whole box BA at once, and its gain enclosures over a
leaf are about ±1.3·10⁻⁶ wide (on the certified leaves next to δ = 0.005,
[κ_H − 1.57·10⁻⁶, κ_H + 1.62·10⁻⁶]), so a slab 2·10⁻⁷ below κ_H cannot be
separated from the branch. That is an inconclusive cell, not a false
certificate: the enclosure is not inside the slab, and the theorem never uses
the δ-chart to resolve gains near κ_H (the count comes from the s-chart; the
δ-chart is used for uniqueness in U and for the exclusion beyond δ_link). The
probe had not been run before the first complete BA assembly. It is replaced
by two probes: a slab [κ_H − 4·10⁻⁶, κ_H − 2.5·10⁻⁶], below the fold surface by
more than the resolution, must be excluded (it is OUTSIDE), and the original
slab must not yield a zero whose gain enclosure lies inside it. A second
trial slab, [κ_H − 5·10⁻⁶, κ_H − 3·10⁻⁶], did not finish within 300 s and was
not used.

**B25. Decimal bounds rounded to nearest instead of outward.** The first
complete run of `audit_decimals_b.py` on the finished records rejected nine
quoted bounds. None changes a statement beyond its last printed digit, and
no certificate depends on a printed decimal; the quotations were wrong all
the same.
(a) `bautin_locate.py` recorded its four uniform bounds (dl1/dE_z, l2,
dRe λ/dκ, the third eigenvalue) with Arb's `str(12, radius=False)`, which
rounds the exact endpoint to nearest. For dl1/dE_z this was inward: the
record and the documents gave dl1/dE_z ≤ −3.32227785513, below the exact
upper end; the outward value is −3.32227785512. The script now rounds each
endpoint outward in exact arithmetic (`ostr`), `bautin_locate.json` was
recomputed (only `sup_dl1` and the run time changed), and the quotations
were corrected.
(b) Eight decimals derived from the point jets at the bracket (the lower end
of K_sE(0; E_B), C_sep, C_amp, the normal-form prediction of K_ss and of
C_sep) had been copied from the nearest-rounded display of `bpoint.py` into
BAUTIN.md, REPORT.md and README.md; each is now the outward rounding of the
exact record (e.g. C_sep ≤ 14.1409831048, not 14.1409831047).
(c) The audit itself read the Floquet bounds from their float values
(`repr` of a double, which can lie on the wrong side of the exact end in the
seventeenth digit); it now reads the exact fields. It also did not recognize
a two-decimal quotation such as λ₃ ≤ −3.25 as outward, and reported it as
missing. The largest exact upper end over the 159 pieces lies about
1.8·10⁻¹⁷ below −13/4 (as it must: λ₃ = −(3 + m) with m > 1/4, Lemma H-κ),
so the quotation is correct; the printed ball [−3.25 ± 3.92·10⁻¹⁵] had
first been misread as allowing values above −13/4. The audit now accepts
two-decimal outward forms. Two
quotations that coincide digit for digit with an unrelated bound (the radius
3.8·10⁻¹⁰ of ρ, the ball of l2 at E_B) are exempted only when the match lies
inside the quoted phrase, and the three balls of the Hopf data at E_B
(l2, dRe λ/dκ, ω) are now checked for containment of the record.

**B26. Unresolvable library pins in the first CI runs of the result commit.**
The push run 52361986194 and the pull-request run 52362082195 of `cfcdc25`
(18:49–18:51 UTC on 28 December) stopped in the installation step of every
job, before any certificate was checked. The workflow pinned mpmath==1.4.1,
the pin of the earlier workflows, together with sympy==1.14.0, which
requires mpmath < 1.4; pip refused the set. The container had met the same
conflict when sympy was installed (11:17 UTC on 28 December) and resolved it
by replacing mpmath 1.4.1 with 1.3.0, so every record of this directory was
produced with mpmath 1.3.0, and the README stated the wrong version. No
certificate path loads mpmath: of all modules run by the workflow, only the
symbolic check `l1_structure_sym.py` imports it, through sympy (checked by
importing each module and the replay driver of `../widths` and inspecting
`sys.modules`); so no record depends on the choice. The workflow and the
README now pin mpmath==1.3.0, the set that was used (a dry-run resolution
from PyPI succeeds for it and reproduces the failure for the old set). The
Lean job also lacked the library installation (the ledger export reads the
records with python-flint) and failed on `import flint`; it now installs the
pinned set.

