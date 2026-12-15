# From the fold to a full interval of bistability

Analytical deduction from computer-assisted inputs, for review. Common width 43/100. Write f for the **actual** certified fold gain and b = 5292434/1000000. Assume the shooting, fold and continuation certificates cited below. No use is made of the archived midpoint Floquet estimates.

**Result.** For every f < e ≤ b there is a sink, an orbitally asymptotically stable periodic orbit and a distinct unstable periodic orbit. Except at finitely many gains one can choose a hyperbolic attracting cycle and a hyperbolic saddle cycle. In particular the closed rational interval [5.292424596575902, 5.292434] is covered. The exact count at b uses [Stage II](global-closure/EXTERIOR.md) separately. Neither constant multiplicity nor uniqueness of the fold is asserted on the interval.

## Inputs and identification

Use the [continuation proof](global-closure/neon01/CONTINUATION_AUDIT.md), with one correction: the [fold](fold.md) is a strict **minimum** in gain, not a maximum. The [checker](bridge.py) authenticates the ordered segment digest, uses the original endpoint checks, and tests the entire independent fold enclosure against the affine uniqueness tube at both ends of its y hull. The rounded centers in the script enlarge the radius of the fold cube to 10⁻¹⁵. The same test applies to the [intermediate pair](interior.log): the radii 2 × 10⁻¹¹ in y,z and 2 × 10⁻⁹ in T include the section squares and return times; the gain radius is 4 × 10⁻¹⁶. Testing endpoints suffices by convexity. These are zeros of the same three closing equations. Thus the certified curve contains all five marked orbits. Merely using a segment named “fold” would not prove this.

Write g(y) for gain along the branch restricted to [a,s], the crossing heights of the target attracting and saddle cycles. Its defining equation is R = flow at T minus initial state, with x initially 1/2 and unknowns z,T,e. Throughout, M = det R_(z,T,e) > 0. The analytic implicit function theorem gives analytic charts through the endpoints as well. Compatibility and local uniqueness glue the charts. The physical bounds and z>1 give positive section speed; the [one-crossing argument](section-count.md) separates cycles with different y at equal gain. The earlier threshold bound exceeds b.

## Signs without a square root

Let P denote the local section return in (y,z) at fixed gain. Differentiating the closing equations along the branch and eliminating time gives

    −M g'(y) = det R_(y,z,T) = x' det(DP − I).

Indeed the time column is the final velocity, and projecting the first two columns along it leaves the two columns of DP − I. The sign of the cofactor in row one, column three is positive. By [reverse positivity](global-dynamics.md) one transverse multiplier lies strictly between zero and exp(−T) and the other is positive and strictly larger. Hence negative slope means attraction, positive slope means a saddle, and zero slope means a simple unit multiplier. This criterion concerns exact periodic points, unlike a midpoint calculation at a numerical predictor.

The branch is nonconstant because g(a)=g(s)=b and g(y_f)=f<b with a<y_f<s. Analyticity on a neighborhood of a compact interval implies finitely many critical points and finitely many intersections with any fixed level. For f<e<b, at least one intersection on the left changes sign from positive to negative for g−e, and at least one on the right changes from negative to positive. This proves the hyperbolic assertion off the finite set of critical values.

## Critical levels

At a sign-changing critical intersection y0 choose linear section coordinates (u,v) centered at the periodic point along the unit and contracting eigendirections of DP. Orient u to increase with y on the branch: the section tangent (1,z') is the unit-multiplier eigenvector there by differentiation at g'=0. Write (A,B)=P−Id in these coordinates, with gain as parameter. Solve B=0 for v=h(u,e) since B_v<0. Put L(u,e)=A(u,h(u,e),e). The derivative of the full section residual in (u,v,e) has rank two: elimination of the time column from the invertible three-column minor M gives rank two already in (z,e). Thus L_e is nonzero at the crossing, since L_u=0 there.

Write the local branch gain as G(u). On the branch, B_v L_u = det(DP−I), while L_u = −L_e G'. At nearby regular points G' has the sign of g'. Consequently L_e<0 there and also at the critical point by continuity and nonvanishing. At fixed critical gain the sign of L is exactly the sign of G(u)−e.

To transfer this sign to dynamics, take a local C¹ center manifold v=k(u), tangent to the u axis. Its displacement d=A(u,k(u),e) satisfies B(u,k(u),e)=k(u+d)−k(u)=o(|d|), in the sense of an upper bound by a factor tending to zero times |d|. Thus |k−h|=o(|d|) and |d−L|=o(|d|). The center map is increasing near zero. A downward sign change gives inward drift on both sides and convergence; an upward change gives outward drift and instability. For the inward case, in coordinates w=v−k(u), |w_next|≤q|w| locally for some q<1 by invariance and continuity. The u perturbation is at most C|w|, hence summable. Starting sufficiently close keeps the orbit local by the bound |u_n|≤|u_0|+C|w_0|/(1−q). The sum of the inward decrements is finite, so these decrements tend to zero and u tends to zero by strict inward drift. This proves asymptotic stability without assuming hyperbolicity. Return-map stability transfers to the orbit by transversality. At b use the existing two certified multiplier bounds.

## Scope

This is an existence statement at every gain, not a claim that every left-hand point is stable, every right-hand point is unstable or every gain has exactly two cycles. The old D3 square-root fallback remains excluded. The proof uses analyticity and a sign change, not a numerical estimate for g' near the fold.
