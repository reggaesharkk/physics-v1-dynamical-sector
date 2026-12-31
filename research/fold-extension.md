# Local continuation and independent numerical replication

[Original proof](fold.md) · [extended log](graph.log) · [attractor shape](attractor-disk.md)

Run python research/second_fold.py and python research/fold_check.py with python-flint 0.9.0. Require NUMERICAL_MATCH and GRAPH_PASS respectively.

The [second implementation](second_fold.py) integrates only the states, using exponentials and quotient series, 224 steps, degree 46, 300 bits. It differentiates the closing residual by centered differences. With B the columns for z,T,e, solve Bv = −R_y. The last component of v is gain slope. For d=(1,v) the last component of −B inverse applied to the directional second derivative of R along d is gain curvature. No determinant differentiation or variational integrator enters this calculation. [Output](second_fold.log): slope near 8.06 × 10⁻³² and curvature near 0.105994552263. Midpoints discard uncertainty. The printed balls do not enclose integration or differencing errors. This independently checks the numbers, not the proof.

## Uniform two-sided continuation

Use the original proof's inflated derivative enclosure D throughout its cube, centered at X. For every |y−X₁| ≤ 5 × 10⁻²⁹ the last test in fold_check.py contracts the three remaining variables into their original box: split off the y column in the mean-value integral and precondition the other three columns by the inverse midpoint. This gives a single smooth graph containing the certified fold. Along it let H = det A and M = det B. The test encloses H' by the last row of D applied to (1,v) and checks sup H' < −0.10 sup M with inf M positive. Thus using H=−M e', on either side of the fold |e'| ≥ 0.10 |y−y_fold|, with sign matching the displacement. The logged fold image places y_fold within 2 × 10⁻³¹ of center. Each endpoint is more than 4 × 10⁻²⁹ away. Integrating, both branches therefore cover

    0 < gain − gain_fold ≤ 8 × 10⁻⁵⁹.

This relative interval is smaller than the absolute uncertainty in gain_fold. It supplies no new decimal test gain. The crossing and stability arguments of the original proof apply throughout the graph. Continuation to gain 5.292434 requires further validated charts and overlap tests; no inference across that gap is made.
