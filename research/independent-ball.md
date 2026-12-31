# Independent state integration and fold inclusion

Run python research/independent_ball.py with python-flint 0.9.0. [Raw output](independent_ball.log). The earlier [numerical check](second_fold.py) discards radii. This version uses ball enclosures throughout, with explicit recentering error, no imports from the other integrators and no variational jets. It shares Arb, the section, the adapted basis and the analytical complex-neighborhood lemma of [the first proof](fold.md). It is not an independent kernel or library audit.

## Real integration

Write the gates as 1−2/(1+exp(200u/43)). The series for the exponential follows by differentiating and the quotient by triangular division. The real exponential has positive constant term, so the gate divisions are regular. For each of 320 steps the radius .012 tube contains both the exact state and the recentered initial point. The velocity test gives displacement below .0119, and the inherited physical error is below 10⁻¹². Thus both paths stay in the tube. Terms through 63 at the midpoint and the 64th coefficient evaluated over the tube enclose the recentered endpoint by Taylor's theorem.

In adapted coordinates the difference of the two paths satisfies a linear equation with coefficient in Q J(tube) P by convexity. At any maximizing absolute coordinate its upper right norm derivative is bounded by the largest diagonal-plus-absolute-off-diagonal row sum times the norm. The exponential update follows by Gronwall; add the enclosure of the recentered local error in the same basis. Initial rounding is included. The first exploratory tubes (.005 and .012 with the expanded expression 10x−xy) failed the velocity test. Grouping x(10−y) before evaluation restored the margin.

## Cauchy ledger

Use the [complex displacement estimate](fold.md) on the radius 10⁻⁹ input polydisc. The 320-bit center differs from the 192-bit center by less than 10⁻⁵⁴ per coordinate (roundoff at magnitude below 17). Use radius 0.999 × 10⁻⁹ about the new center and subtract the **old** constant residual. Each component then has modulus below 3 × 10⁻⁶. Write M for this bound, a for the reduced radius and t=h/a with h=10⁻²¹.

* The fourth-order centered first derivative stencil kills degrees 0,2,3,4. Its tail is bounded by M(16t⁵/(1−t)+2(2t)⁵/(1−2t))/(12h), below 10⁻⁴¹.
* The diagonal second derivative stencil has tail at most 2Mt⁴/((1−t)h²). The mixed stencil retains only odd powers in each variable, with tail bounded by Mt²((1−t²)⁻²−1)/h². Both are below 10⁻¹⁰.
* On the cube of radius 10⁻³⁰ put s=10⁻³⁰/a. Differentiating the four-variable geometric majorant gives first derivative drift at most M((1−s)⁻⁵−1)/a and second derivative drift at most 2M((1−s)⁻⁶−1)/a². These are below 3 × 10⁻¹⁷ and 5 × 10⁻⁸ respectively.

The code evaluates the augmented residual at center, encloses its derivative on the cube by determinant multilinearity, then checks contraction and strict inclusion. The minor and curvature use the same implicit identities as the first proof. Inclusion in the original uniqueness box identifies the same orbit, so the original primitive-period and stability arguments transfer.
