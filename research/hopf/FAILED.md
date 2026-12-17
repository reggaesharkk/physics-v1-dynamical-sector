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
