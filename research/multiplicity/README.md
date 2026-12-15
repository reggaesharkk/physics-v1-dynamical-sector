# How could a third cycle enter?

Audit following [2e667f1](https://github.com/reggaesharkk/physics-v1-dynamical-sector/commit/2e667f1b8e72d1591dd7472b8ae687a54fbc7d9b). Analytical arguments for review, no Lean claims. Widths 43/100 unless varied explicitly. Let b=5.292434 and f be the [actual minimum](../fold.md), approximately 5.29242459657590115. The bistability statement is on (f,b]; the known fold belongs to its closure, not its interior.

## Evidence and adversarial checks

* Claude [Stage II, E](../global-closure/EXTERIOR.md) supplies the global count two **at b**, together with the two shooting results. Both global-closure SHA256SUMS and SHA256SUMS_II passed here. Integrity is not re-integration. The ordering and exclusion boxes at one gain cannot be swept through the slab by continuity alone.
* Theorem G needs care: the basin-boundary equality is relative to the open octant. In its local saddle argument use a transverse section and a flow box. In conjugacy coordinates fix a small nonzero unstable coordinate of either sign at exit, and approximate (0,s) by (u_exit / mu_weak^n,s). The nth images converge to (u_exit,0) in the corresponding open basin, while intervening iterates stay in the chart. Pull back along finite flow. This proves two-sided accumulation without assuming an arbitrary exiting point is on the unstable manifold. The counting argument below uses neither disk filling nor this boundary assertion.
* [NEON-01 bridge](../bridge.md): the shooting minor gives local graphs, not global exhaustion. A sign change can give attracting drift with unit multiplier; the intermediate value argument alone does not imply hyperbolicity. No midpoint multiplier fallback is needed.
* NEON-02 gives a stronger **conditional** result below. No sampled trajectory, approximate Floquet value or plot is used to exclude other cycles.

## Compactness of marked primitive cycles

Here is a shorter route to [three-parameter persistence](../persistence-count.md). It also works at a neutral cycle. Take any compact parameter set in the positive family where the unique equilibrium is a hyperbolic sink and the competitive comparison and [one upward crossing](../section-count.md) apply. This includes [f,b] by the threshold bound. Use the common interior box of the absorption argument. Near each limiting parameter a fixed small ball about its sink misses all nearby cycles: use a quadratic Lyapunov form for the limiting linearization translated to the moving equilibrium, with uniformly negative derivative on a sufficiently small punctured ellipsoid. This is local in parameter; no single quadratic form over the slab is assumed.

Take converging parameters and a subsequence of upward marks converging to q. By continuous dependence on every finite time window the limiting trajectory is complete in the box and avoids the sink ball. Competitive Poincaré–Bendixson (Smith, Thm 3.4.1, as in Stage II) makes its omega limit a cycle C. Let c be C's upward mark. At arbitrarily late **finite** times the limiting trajectory comes arbitrarily close to c. A flow box about c sends every sufficiently close visit, allowing a small signed time adjustment, to an upward crossing arbitrarily close to c, also for nearby parameters. Fix one such time before taking the subsequence limit. Every approximating cycle then crosses there, and its only upward point is its original mark. Hence q=c. This rules out convergence to a nonperiodic connection without assuming bounded periods.

Near the primitive period of C, transversality gives a continuous return time. There is no earlier upward crossing: use uniform signs near the initial, downward and final crossings, and positive distance from the plane on the remaining compact arcs. Thus primitive periods converge too. The marked solution space including primitive time is compact, with a finite but **non-effective** upper time bound.

At b both fixed points have invertible return residual derivative. Local implicit uniqueness plus compactness now excludes all other cycles nearby in the three independent parameters: an escaping sequence would converge to one of those two marks. Stability types persist. This proves the qualitative exact-count neighborhood conditional on the fixed-gain inputs, without assuming structural stability of the entire attractor. No numerical width follows.

## One turn on the covered component

External input PHYSICS_NEON_02_CONTINUATION_CLOSURE.zip, SHA256
b09d815a1b789d93cd1ecf516c6e9ec924109c876af7b7744b88be9f4bdcc05f.
From the extracted archive, with python-flint 0.9.0 and Python >=3.10:

    sha256sum --quiet -c SHA256SUMS.txt
    python3 src/independent_checker.py --ledger ledgers/coverage_ledger_v2.json --audit-log logs/audit_iv_raw.log --milestones ledgers/milestones.json --arb-spot-check 9
    python3 -O /path/to/research/multiplicity/check.py ledgers/coverage_ledger_v2.json

Archive checks passed; supplied checker ACCEPTED (29 transcendental records, nine spot checks). This is not an independent C++ flow or second-variation replay. The archive is external; the digest alone cannot regenerate it. The [additional checker](check.py) pins the ledger and interprets round-tripped binary64 values as exact rationals. It assumes the producer's uniform Krawczyk, midpoint derivative and second derivative enclosures are valid for the original shooting equations. In particular the normalized J2 step is interval 1/steps and the width interval 43/100; no exact binary representation of 1/192 or 0.43 is necessary.

Observed output:

    reverse join 4980
    5000 tubes; 4999 joins; 1641 decreasing / 400 convex / 2959 increasing; ends above b
    inner [4979]
    outer [13]
    fold [1840, 1841]
    PASS: ledger implications only

The first left-to-right-only test failed at 4980 (zero based). Either direction suffices: the enclosed solution of one chart lies in the other uniqueness box. Intersection of boxes alone would not suffice. At the midpoint K_pt_hi < rho identifies the midpoint root. On each flank the mean-value bound uses the larger distance to either endpoint, not half the nominal width. The central 400 charts have strictly positive curvature, so continuity and the opposing flank slopes force exactly one critical point. The entire [fold cube](../bridge.py) fits piecewise across the seam. The [target boxes](../wider.log) fit at the two indicated indices. These are containment tests against affine predictors with uniform radii, hence endpoint tests suffice.

At every point z>1 ensures a transverse upward start. The repetition number of the shooting time is locally constant: all crossings on a period are transverse and the count on the time circle persists. It is one at the target, hence everywhere. Both ends have gain above b. Therefore **on this connected graph** there is one primitive cycle at f and exactly two at every f<e<=b. The bridge determinant identity and positive minor give attraction on the decreasing side and saddle type on the increasing side, strictly hyperbolic throughout (f,b]. This strengthens the bridge conditional on NEON-02. Even a second solution at the same y but different gain or time need not be inside a uniqueness tube.

## A one-sided global exclusion test

The graph restricted to the slab is compact and relatively open in the marked solution space: the minor is nonsingular, including at the fold, and both chart endpoints are outside the slab. Thus the complement is compact. If nonempty it has a highest gain strictly below b by Stage II. There must be a local maximum of gain on the full solution set there (relative to gains above f if the maximum is f). If the maximum exceeds f, regular continuation in gain is impossible. This includes isolated solutions and singular components. Conversely an off-graph maximum above f witnesses extra multiplicity. Thus only the upper ends of possible extra families matter.

A convenient sufficient test even **without** NEON-02 is as follows. In variable order (y,z,T,e), define

    R = flow_T(1/2,y,z;e) - (1/2,y,z)
    A = R_(y,z,T),  M = det R_(z,T,e),  G = (R,det A).

On all physical primitive upward returns with f <= e <= b exclude

    G = 0 AND (M = 0 OR det DG <= 0).

Indeed det A = x' det(DP-I), so every exceptional return has a unit multiplier. When M is nonzero use y as coordinate. Along the graph det A = -M e'. At a neutral point add the other columns times (z',T',e') to the first column of DG and expand down it. This gives

    det DG = -M (det A)' = M² e''.

Thus passing the test makes every neutral point an isolated strict quadratic minimum. Compactness makes their number finite (the neutral set is closed). Regular fibers are finite by compactness and isolation, and the same holds at critical levels by the quadratic charts. Outside small disjoint charts no additional roots can approach a given level, again by compactness. Descending in gain, each minimum removes two regular solutions, counting simultaneous minima separately. At b there are two; the known minimum at f already requires both just above f. Hence no other minimum is possible, exactly two cycles occur throughout (f,b], and exactly one occurs at f. This proof does not presuppose a generic unfolding. The test is sufficient, not necessary: a stationary inflection may fail it harmlessly.

**OPEN.** No global exclusion of that bad set was found. A minimal geometric certificate is absence of off-graph gain maxima (including isolated components at f for the closed claim). For a practical stronger test, cover the remaining ordered section and gain slab, rejecting nonreturns by trapping or exclusion, and use validated first returns with derivatives through order two to reject the displayed bad set. Equivalently use shooting with proved time coverage. The graph's 16<T<17 is not a global time bound. An outward lower bound for f can enlarge the search safely. No global uniqueness, quantitative three-parameter box or Lean acceptance is inferred from these checks.
