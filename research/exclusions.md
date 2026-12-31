# Section exclusions and a second bistability window

Computer-assisted arguments, not Lean proofs. Run from the repository root with python-flint 0.9.0:

    python research/wider.py
    python research/expanded.py
    python research/strip.py
    python research/sink_ball.py
    python research/interior.py

Require two PASS lines for each shooting script and STRIP_PASS and SINK_PASS respectively. Keep the runs in separate processes. The first four use the [original gain window](wider.md). The last one changes only the gain center and shooting seeds.

## Three exclusions at |e−5.292434| ≤ 4 × 10⁻¹⁶

Let a denote one of the two authenticated upward crossings or the equilibrium. Consider any other attractor point on x=1/2 with entropy difference of absolute value u in (0,10⁻⁵]. Then its processing difference has absolute value **less than 2u**.

Indeed by [section ordering](section-count.md) the differences have opposite signs. Compare with the artificial initial point a + t(0,−1,2), where t is the signed decrease in entropy, |t|=u. Integrate backward the reference A and the divided difference d between this artificial solution and A (divide by t). The exact equation is d' = −∫ J(A+θtd) d dθ over 0≤θ≤1. The [checker](strip.py) uses interval Euler with step 1/4096, bounding that whole segment by A + [−10⁻⁵,10⁻⁵]d. Strict speed tests on padded boxes prove enclosure by first exit, including existence of the artificial reverse path. The initial boxes contain the earlier radius-10⁻¹² solutions and the equilibrium (using the inner Krawczyk images and the equilibrium bracket). At the [logged steps](strip.log) d has signs (−,+,+). Thus the artificial point has become strictly comparable to the reference in signed coordinates. If the actual processing difference were at least as large in magnitude, the actual point would initially be weakly farther in that same signed order than the artificial point. Reverse comparison in the convex physical strip then makes it strictly comparable to the reference, impossible on the attractor. This also handles negative t by reversing order. The first coarse 1024-step test was inconclusive.

* Around either true crossing, |ΔH| ≤ 4 × 10⁻¹² places any competing crossing inside the [expanded uniqueness square](expanded.log) of radius approximately 10⁻¹¹ by the triangle inequality. The [expanded checker](expanded.py) uses the same proof as wider.py with that larger radius. A competing cycle would have to be fixed by this first return by the single-crossing lemma. Hence neither strip contains another cycle crossing.
* Around the equilibrium, |ΔH| ≤ 2 × 10⁻¹⁰ places every such point in the sink basin. The [quadratic test](sink_ball.py) brackets equilibrium H between 8 and 8+10⁻¹⁴ by strict signs. For adapted displacement w=Q(X−p), the computed symmetric W satisfies 100000 I < W < 2000000 I. Every adapted Jacobian D in the physical max ball of radius r=4 × 10⁻⁸ satisfies DᵀW+WD negative definite by the leading principal minors. Therefore wᵀWw decreases strictly off p by integration on radial segments. The [last check](sink_ball.log) bounds its initial value strictly below the minimum possible on the boundary, giving confinement and convergence by compactness. An unweighted trial had insufficient containment; the third weight 500000 failed the chosen lower matrix bound before 900000 passed.

## Intermediate gain

[Interior replay](interior.py) sets the exact center to 529243/100000 before importing the expanded checker. Thus at every gain within 4 × 10⁻¹⁶ of **5.292430**, the same [shooting argument](wider.md) and [threshold](tensor.log) give a sink, a saddle cycle and an attracting cycle. See [periods and multipliers](interior.log). The [seeds](interior_seeds.log) can be regenerated with python research/interior_seed.py; the nonvalidated seed search originally used a denominator off by ten and failed at step zero before correction. No seed precision assumption enters inclusion.

Neither the two disjoint windows nor the local fold imply connectedness across the unsampled gains. The strips exclude only part of the ordered section. A third orbit elsewhere remains possible.
