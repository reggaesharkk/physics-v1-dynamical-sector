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
