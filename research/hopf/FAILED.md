# Failed approaches (Hopf neighbourhood)

## F1. C² Lohner with second derivatives from derivative output (`c2blow.py`)

A 35-dimensional augmented first-order Lohner scheme in the blow-up chart
(state, first and second variational equations) enclosed h″ on a δ-ball of
radius r_δ with width about 8·10⁵·r_δ (r_δ = 10⁻⁵: ±8.25; 10⁻⁶: ±0.84;
10⁻⁷: ±0.14; 1600 steps instead of 800 did not help). The signal is
h″ ≈ −0.0655, so the Hopf cell would need about 10⁵ sub-cells. At r_δ = 10⁻⁴ the
interval Krawczyk operator was not contained in its box. Cause: the second
derivatives are read from the derivative output of the augmented system, so
the wrapping of the 35-dimensional variational flow multiplies the cell
radius. The same effect was seen in `../slab/c2flow.py` (2.4·10⁶ per unit
radius). Kept for the record; superseded by the ε-jet value scheme.

## F2. Chart Krawczyk with the gain row from the first iterate

The first chain runs iterated the Krawczyk operator on the initial box U only.
The gain row did not contract: U_e had to contain all of S2 (width 1.1·10⁻⁵)
while the branch gain on a cell varies by 10⁻⁹. Iterating on K ∩ U, and after
two iterations replacing U_e by K_e widened by 10 % when only the gain row
fails (all zeros of U lie in K), certifies the Hopf cell in two iterations.

## F3. First return with a fixed period guess and a δ-ball chart

`first_return_window` initially used T = 16.03 for every cell and the
δ-ball chart (rr4.Chart4) for d0 > 0. Results: 'return window', 'tangency',
'return tube' and 'return speed' failures, and c-enclosures of ±0.5 at
δ ≈ 0.02. Replaced by the predictor period and by Chart5 (δ as a tracked
state) for d0 > 0. Superseded records: `logs/chain_results_superseded_format.jsonl`.

## F4. Centre slope from the whole-cell Krawczyk box

The slope h′(δ_c) was first enclosed by value Jacobians over {δ_c} × K, K the
whole-cell Krawczyk box. On [2881/2500000, 8643/5000000] this gave
h′(δ_c) = ±9.97·10⁻⁵ around a true value −9.36·10⁻⁵, and the cell stayed OPEN.
A point Krawczyk solve at δ_c inside K (`centre_box`) gives
h′(δ_c) = −9.35951473·10⁻⁵ ± 6·10⁻¹⁴. The cell was still OPEN, now because
sup|h″| over the cell (0.33 against |h″| ≈ 0.066) times the half-width
(2.9·10⁻⁴) exceeds |h′(δ_c)|. The enclosure of h″ widens about linearly with
the cell width, so the cell rule became w ≤ min(10⁻³, δ/4, 0.8(2.9·10⁻⁴ δ)^{1/2}).
The 14 cells of that run are kept as superseded records (run 3).

## F5. Sign classification near the fold for a slab above it

The physical-cell procedure of Theorem S labels a graph cell only after
resolving the sign of e′ along the curve. For S2 the cells between the
gain-b crossing (y ≈ 7.9525) and the fold carry the attracting branch with
gains in (f, b), outside S2, and the sign test there needs cells of width
down to 10⁻⁷ near the fold (as in Theorem S). Stopping the first run after
534 records, the 46 OPEN records with a successful Krawczyk test were moved
to `logs/cells_s2_superseded_stage2_sign.jsonl` and the OUTSIDE label was
added: the gain along the certified curve is enclosed without a sign, and the
cell is excluded when that enclosure misses S2.

Audit note: the first draft of `assemble_s2.py` checked the localisation box
σ ⊂ U only on cells whose gain meets S2. Excluding a cycle with gain in S2 on
any graph cell also needs σ ⊂ U; the check now covers every non-excluded cell
(Theorem S's `assemble_slab.py` already checked all graph cells). No S2
result had been accepted before the correction.

## F6. Chart cells of width 10⁻³ beyond δ ≈ 0.004 and the fixed period guess beyond the cone

(a) On [42659/10⁷, 71339/10⁷] the gain row of the chart Krawczyk operator
did not contract on cells of width ≈ 10⁻³ (K_e ±5.9·10⁻⁶ against U_e
±5.0·10⁻⁶ after six iterations; the c and T rows were contracted). The width
cap is 5·10⁻⁴ from δ = 42659/10⁷ on.

(b) Beyond δ = 447/50000 the c-range comes from the order fences
(c ∈ [0.374, 0.498] at δ ≈ 0.0086) and the first-return time varies by
±0.02 across it; pieces far from the branch failed with 'return window' or
'return speed' when integrated with the branch period. On those errors the
piece is now retried once with the floating-point return time of its centre
(`predictor.return_time`, no proof weight). Nine records of chart run 4 are
superseded (`logs/chain_results_superseded_format.jsonl`).

## F7. Heuristic stage-2 switch of the physical cells

`slab/slab_cells.py` sends a stage-1 cell whose gain did not contract to
stage 2 only when the floating-point graph gain at its centre is within
2·10⁻⁶ of the slab (a switch without proof weight). For S2 this left the
attracting-branch cells just above e_top to repeated bisection: 329 OPEN
records 'stage1 no gain contraction' (moved to
`logs/cells_s2_superseded_stage2_sign.jsonl`). `cells_s2.py` uses a window
of 10⁻⁴; such cells now reach stage 2 and are usually closed by the OUTSIDE
label. The switch affects only which test is tried, never a conclusion.

## F8. Physical cells near the fold (y ∈ [7.9479, 7.975]); change of chart

With the stage-1/stage-2 procedure of `slab/slab_cells.py`, the physical cells
between the attracting crossing at gain b (y ≈ 7.9525) and y = 7975/1000 did
not close at width 1.25·10⁻⁴: 218 OPEN leaves when the run was stopped
(records kept in `cells_s2_results.jsonl`), with 'stage2 sign' on
y ∈ [7.948, 7.967] and 'stage2 krawczyk' on [7.966, 7.975]. Stage 1 left
the gain uncontracted (K_e ±7·10⁻⁵ against the slab width 1.1·10⁻⁵);
stage 2 gave d²e/dy² enclosures of ±200 to ±640 and e′ box bounds of
±0.03 to ±0.1, against |e′| ≲ 10⁻³ along the branch.

Diagnosis (`logs/f8_reduced.log`, no proof weight for the floats). The
enclosure of the return derivative DP over a physical box
[y-cell] × [z-band] × S2 of radii (6.3·10⁻⁵, 1.3·10⁻⁴, 5.5·10⁻⁶) has entry
radii 0.021–0.031 (∂_y P_y, ∂_z P_y) and 0.004–0.005 (∂_e P_y), and the
reduced derivatives of g̃ below have radii 0.05–0.07, while central
differences give second derivatives of the return map of order 1 (largest
entry ≈ 1.6), i.e. a true variation of DP over the box of about 2·10⁻⁴: the
box enclosure is wrapped by a factor of about one hundred. A reduced displacement test
g̃ = (P_y − y) − a(P_z − z), a = DP_yz/(DP_zz − 1) at the centre (any zero
with gain in S2 is a zero of g̃), was tried: its centre value is
−5…−7·10⁻⁷ on y ∈ [7.9555, 7.97] (gain sensitivity ∂g̃/∂e ≈ −0.056, cycle gain
about 10⁻⁵ below the slab), but the mean-value remainder is ±1·10⁻⁵. Closing it
would need radii of order 3·10⁻⁵ in y and z, several thousand rr4 runs.

Resolution. The blow-up chart (`chain.py`, scale δ = p_y − y) has no such
loss: its Krawczyk boxes in (c, T, e) contract with gain radius ≈ 5·10⁻⁶ on
cells of width 5·10⁻⁴, and the centre solve plus the second-order jet give the
gain along the branch to ≈ 10⁻⁷. The chart is valid for every δ > 0 (it is a
rescaling, not a local approximation), so `chain_ext.py` continues it from
δ = 25/1000 + 10⁻¹³ to δ = 8 + 10⁻¹³ − Y_STAR, Y_STAR = 993482359391/125000000000
≈ 7.947858875, the lower end of the first unresolved physical leaf; every
physical leaf below Y_STAR is resolved (326 leaves). The physical ledger is
assembled on [Y_B, Y_STAR] only (`python cells_s2.py ledger`).

## F9. Stagnation of the chart Krawczyk iteration

The chart cell [157659/10⁷, 162659/10⁷] failed with 'krawczyk' after eight
iterations although the operator was contracting: from the second iteration
on K = U to printed precision (c ±4.67·10⁻⁵, T ±4.14·10⁻⁴, e ±6.04·10⁻⁶).
The update K ∩ U reproduces U on the rows that are already contained, so
strict inclusion is never reached on all rows at once; the single-row
inflation of the gain (introduced for F6a) only moves the failure to the
other rows. `chain.cell` now ends a failed iteration with up to four
ε-inflation steps (every row of K inflated by 10 % of its radius plus
10⁻¹⁵, then one Krawczyk step). Soundness: all zeros of the current U lie in
K, hence in the inflated box, so completeness is preserved; K(U) ⊂ int U on
the inflated box gives uniqueness, K ∩ U = ∅ in a row gives none. The steps
are recorded with `inflated: true`. They are reached only after the original
iteration has failed, so every cell certified before the change replays
unchanged. The superseded record is in
`logs/chain_results_superseded_stagnation.jsonl`.
For the extension cells (`chain_ext.py`) the plain iteration is stopped after
four steps and the inflation steps follow at once (`EARLY_INFLATE`); the two
extension cells computed before this change (both OUTSIDE, 550 s and 745 s,
with five and nine steps) are kept in
`logs/chain_ext_results_superseded_late_inflation.jsonl` and were recomputed.

## F10. Validity range of the entropy-gate bounds in the chart integrator

The two top extension cells ([515/10⁴, 52/1000] + 10⁻¹³ and
[52/1000 + 10⁻¹³, D_TOP]) failed with 'delta range': `c2blow.py` encloses
w0′ and w0″ (the linearised entropy gate) by Cauchy estimates valid for
|δ| ≤ E·U_MAX = 0.0516, and the chart now reaches D_TOP ≈ 0.05214. A second
pair of bounds, W1X and W2X, for |δ| ≤ E·13/100 = 0.0559 (Cauchy radius
3/10, 13/100 + 3/10 < π/2, 1 − TP tan(0.43) > 0) is used by `c2eps.py` only
when |δ_c| + r_δ exceeds the original range (`c2eps.wbounds`); every cell
within the original range uses the original bounds and replays unchanged.
The two OPEN records are in `logs/chain_ext_superseded_delta_range.jsonl`.
