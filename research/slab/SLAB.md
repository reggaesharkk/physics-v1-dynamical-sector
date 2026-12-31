# Global classification on the bistability slab

Working document for the slab programme. Statements are labelled by
evidence class: PROVED, COMPUTER-ASSISTED CERTIFIED, NUMERICALLY SUPPORTED,
CONDITIONAL, OPEN, NOT EXECUTED.

## 0. Provenance

* Branch `research/global-slab-classification`, created from `d406f5a`
  (`research/interval-multiplicity-audit`, "Audit NEON-02 joins and anchors;
  reduce global multiplicity to one-sided neutral-cycle exclusion"). Its
  parent is `2e667f1`, which descends from the Stage II head `8677313`
  (`research/exact-global-cycle-count`). So this branch contains both the Stage II
  exact count at the single gain b and the d406f5a reduction of
  multiplicity on the slab to a neutral-cycle exclusion.
* Choice of baseline: `d406f5a` is the newest reviewed head containing all
  of the fold, continuation and exterior material. The branches
  `research/floquet-formal-v47` and `research/floquet-formal-recovery-v46`
  belong to a separate campaign. They are neither used nor modified here.
* External NEON-02 evidence (ledger sha256 `59779fe3…`, archive
  `b09d815a…`) is referenced in `research/multiplicity/README.md` but is not
  in the repository. Nothing below relies on it.

## 1. System, parameters, slab

    x' = z(1-x) - x
    y' = H := (x(10-y) - tanh(y/E))/2
    z' = e tanh(z/E) H + 1 - z,          E = 43/100.

* b = 5292434/10^6 (the Stage II target gain).
* f = 5.29242459657590115242906477119 ± 2·10^-28: the certified fold
  (`research/fold.md`).
* The slab is S = [e₋, b] with e₋ = 52924245/10^7 < f. The bistability interval
  is (f, b] ⊂ S.
* p = (1/2, p_y, 1) with p_y ∈ [8, 8 + 10^-13] is the unique equilibrium for
  every e: the equilibrium equations do not involve e.

The objective is, for every e ∈ (f, b], exactly two nonconstant periodic
orbits in the closed nonnegative octant; exactly one (neutral) at e = f; none
for e ∈ [e₋, f); and uniqueness of the fold on S.

## 2. Lemma K′-mono (PROVED)

**Lemma.** Let K be the box produced by `global-closure/kbox.py` at gain b
(Lemma K′ of Stage II). For every gain e ∈ (0, b] the global attractor A_e
is contained in K.

*Proof.* Fact F1 (A_e is a nonempty compact invariant subset of
0 ≤ x ≤ 1, 0 ≤ y ≤ 10, z ≥ 0) holds for every e > 0. Its absorbing-set
argument does not depend on the value of the gain. We show by induction that each
iterate K_n of `kbox.step`, computed at gain b, contains A_e.

K_0 contains A_e by F1. Suppose K_n ⊇ A_e. The range [H_l, H_h] of H on K_n
does not depend on e, and the code certifies H_l < 0 < H_h. At a point of A_e
where z is minimal, z' = 0, so z − 1 = e tanh(z/E) H with H ≥ H_l. Put
φ_e(z) = z − 1 − e tanh(z/E) H_l. Then φ_e(z_min) ≥ 0, and φ_e is strictly
increasing because −e H_l sech²(z/E)/E > 0. The certified sign gives
φ_b(z_l) < 0. Moreover

    φ_e(z_l) = φ_b(z_l) + (b − e) tanh(z_l/E) H_l ≤ φ_b(z_l) < 0,

since tanh ≥ 0 on z ≥ 0 and H_l < 0. Hence z_min > z_l.

At a maximum point, ψ_e(z_max) ≤ 0 with
ψ_e(z) = z − 1 − e tanh(z/E) H_h. This function is convex on z ≥ 0 and
ψ_e(0) = −1. The code certifies ψ_b(z_u) > 0, and
ψ_e(z_u) = ψ_b(z_u) + (b − e) tanh(z_u/E) H_h ≥ ψ_b(z_u) > 0. So
{ψ_e ≤ 0} ∩ [0, ∞) is an interval [0, ρ_e] with ρ_e < z_u, and z_max < z_u.

The x- and y-bounds of the step use only x' = 0 and y' = 0, which do not
involve e. Intersecting with K_n preserves containment. ∎

*Consequence.* Every Stage II statement that uses only "A ⊂ K′" holds verbatim
for all e ∈ S. This includes the lower endpoint Y_L = 3.034966121 of the exterior ray.

A direct check with an interval gain fails (`'zu'`). It is a
non-strict comparison caused by the interval width, not a counterexample, and
it is superseded by the monotonicity argument above.

## 3. Gain-augmented validated return map (new tool)

`rr4.py` adjoins the gain as a fourth state variable with e' = 0, using the
same Taylor recursion, remainder bounds and QR-Lohner transport as
`global-closure/rigorous_return.py`. The only addition is the Jacobian column
∂z'/∂e = tanh(z/E)·H. A gain interval then enters the return map through a
fourth column of the mean-value form, instead of as an untracked ball
radius.

Measured effect on the strip y ∈ [3.0814695, 3.1279729] (T ≈ 18.65):

| gain representation          | P_y enclosure width | outcome        |
|------------------------------|---------------------|----------------|
| point gain b (3D, Stage II)  | 3.73e-3             | C0 pass        |
| ball S, 3D                   | —                   | 'return tube'  |
| ball S/16, 3D                | 9.94e-3             | C0 pass        |
| S as 4th state (rr4)         | 3.44e-3             | C0 pass, 3.0 s |

## 4. Exterior exclusion over the slab

`slab_exterior.py` reruns the Stage II strip procedure (fences and ribbons) for
all e ∈ S simultaneously. Fences use the gain ball S, because the backward
flights are short. Ribbons use rr4. See §7 for the status.

## 5. Structure of the graph zone

NUMERICALLY SUPPORTED, from `rr4` at y = 7.96, z = 1.01723, e = 5.29242638
(point boxes). The return map's derivative on the section, in the coordinates
(y, z, e), is

    P_y: ( 0.9107, −0.2082, −0.05037)
    P_z: (−0.3906,  0.0893,  0.02400)

This has rank one to visible precision (second multiplier ≈ exp(−3.25 T)). Its
second derivatives are of order 1 to 5.

COMPUTER-ASSISTED (probe only, not a ledger). On the box
y ∈ 7.96 ± 5·10^-6, z ∈ 1.01723 ± 10^-5, e ∈ S, the interval Jacobian of
(z, e) ↦ P(y, z; e) − (y, z) has determinant in −0.050 ± 0.0018. It is regular,
so for each y the box contains at most one fixed point of P_e over all e ∈ S.
The same test fails at radii (5·10^-5, 10^-4).

## 6. Failed attempts (kept)

* Parametric Krawczyk tubes in unknowns (z, T, e), using the NEON-01 C++
  integrator (`tube_probe.cpp`), on y ∈ [7.96, 7.960004], r_T = 10^-4,
  r_e = 2·10^-5:

  | r_z      | contraction L | det B (lower) |
  |----------|---------------|---------------|
  | 2.5e-6   | 0.863         | —             |
  | 1e-5     | 1.47          | 3.2e-5        |
  | 1e-4     | 30.5          | < 0           |
  | 3e-4     | 225           | —             |

  At r_z = 2.5e-6 the Krawczyk image is still not inside the box (scaled
  components 1.17, 0.38, 0.94). The boxes needed to contain the fence band
  (height ≈ 2·10^-4) cannot be made to contract in this formulation.
* Ribbons with the gain carried as a ball: see §3. Log in
  `logs/failed_ball_gain_results.jsonl`.

## 7. Coverage of the section ray, uniformly in e ∈ S

By the section lemma (`../section-count.md`) every nonconstant periodic
orbit of gain e lies in the attractor A_e and meets the lower ray
R = {x = 1/2, 0 < y < p_y, z > 1} exactly once, transversally. Here
A_e ⊂ K′ for every e ∈ S (Lemma K′-mono). So the set Σ of pairs (point, gain)
with e ∈ S whose point is a fixed point of the first return P_e lies in
R ∩ K′ × S. The ray is cut, in exact rationals, into the following pieces:

| ordinates on R | method | ledger | gain |
|---|---|---|---|
| y < Y_L = 3.034966121 | outside K′ (Lemma K′-mono) | `global-closure/kbox.py` | all e ∈ (0, b] |
| [Y_L, Y_B] | fences + gain-augmented ribbons | `exterior_slab_ledger.json` | S |
| [Y_B, Y_C], Y_C = 79845/10^4 | z-fences, stage 1 (thinning, (z, e) Krawczyk), stage 2 (C² shooting) | `cells_ledger.json` | S |
| 447/50000 < p_y − y ≤ 155/10^4 + 10^-14 | blow-up chart with the scale tracked as a state; c-range from the order fences | `blowup_ext_ledger.json` | S |
| 5·10^-3 + 10^-14 ≤ p_y − y ≤ 447/50000 | blow-up chart; c-range from the zone P− cone | `blowup_ext_ledger.json` | S |
| 10^-8 ≤ p_y − y ≤ 5·10^-3 + 10^-14 | blow-up chart; c-range from the zone P− cone | `blowup5_ledger.json` | S |
| 0 < p_y − y ≤ s0 = 11414799/10^15 | Lyapunov ball, 20 gain pieces | `lyapunov_slab.json` | S |

Here Y_B = y_a(b) − 7/100 + 10^-9 is the Stage II value. The cone ledger
`cone_slab_results.jsonl` (596 zone P− pieces, each valid for all e ∈ S,
covering 0 ≤ s ≤ 447/50000) gives the range of c = (z − 1)/s on the inner
blow-up cells and the Lyapunov piece. For larger s the order fences give it
(Lemma F, uniform in S). Since p_y ≥ 8, the outer blow-up cell contains
s = p_y − Y_C. So the closed blow-up ledger also covers the right end
y = Y_C of the cell ledger. Its first piece
gives the slopes c used in the ray radius s0. Since s0 > 10^-8, the last two
rows overlap, and the 10^-14 accounts for the uncertainty of p_y. All joins
are equalities of rationals, checked by `assemble_slab.py`.

## 8. Main theorem

Write S = [e₋, b] with e₋ = 52924245/10^7, b = 5292434/10^6, and let f be the
certified fold gain of `../fold.md` (|f − 5.29242459657590115242906477119| < 2·10^-28).

**Theorem S (COMPUTER-ASSISTED CERTIFIED, subject to the acceptance
conditions of §11).** At E = 43/100, for every gain e ∈ S the system has the
unique equilibrium p = (1/2, p_y, 1), a hyperbolic sink. In the closed
nonnegative octant, its nonconstant periodic orbits are:

1. none for e₋ ≤ e < f;
2. exactly one for e = f. It is non-hyperbolic: besides the trivial
   multiplier it has a second unit Floquet multiplier, at a quadratic fold
   (e″ > 0);
3. exactly two for f < e ≤ b: an orbitally asymptotically stable cycle
   C_a(e) and a saddle cycle C_s(e), both hyperbolic.

Moreover the set of all cycles with gain in S is one smooth arc
{γ(y) : y ∈ J} in the marked solution space. The gain along it, g(y), is
strictly decreasing, then strictly convex, then strictly increasing, with
its only critical point at the fold. Consequently:

* the fold is globally unique on S;
* there are no disconnected families, isolas, off-component neutral
  returns or singular folds with gain in S;
* no family accumulates on the equilibrium or on the boundary of the octant
  while its gain stays in S.

### Proof

(a) *Localisation.* By §7, every element of Σ has its ray point in a cell of
the cell ledger labelled DEC, CONVEX or INC, or nowhere. Every other
piece is EXCLUDED: its closed box contains no fixed point of any P_e with
e ∈ S. An exclusion is proved by one of the following:

* C0: the validated image of the box misses the box;
* K: the (z, e) Krawczyk image misses the box;
* L: a fixed linear functional of the displacement P(ξ) − ξ is sign-definite;
* thinning to the empty set.

(b) *Graph cells.* On a graph cell [y0, y1], stage 1 encloses
Σ ∩ ([y0, y1] × section × S) in a box σ. The assembly checks that
σ × (period window) ⊂ U. The parametric Krawczyk operator for
R(y; z, T, e) = φ_T(1/2, y, z; e) − (1/2, y, z) maps U into its interior for
every y ∈ [y0, y1]. This uses the C² Lohner integrator `c2flow.py`, with the
centre and the uniform derivative enclosure. Hence R(y, ·) has exactly one
zero u(y) = (z, T, e)(y) in U, B = R_(z,T,e) is invertible on U (so M ≠ 0),
and u is C² by the implicit function theorem. Σ over the cell is contained
in the graph of u.

(c) *Block and joins.* Let the block be the maximal run of graph cells that
contains the fold ordinate. Here it is [3181/400, Y_C] = [7.9525, 7.9845]. Its
left neighbour is an EXCLUDED cell, and its right end is Y_C. A graph cell
outside the block (there are 114, all with y < y_a) also certifies a unique
zero curve. Its whole-cell Krawczyk image K, which contains that curve, has
gain component disjoint from S. Such a cell therefore holds no cycle with gain
in S.

For consecutive block cells, the endpoint Krawczyk enclosure of one cell at
the common ordinate lies in the uniqueness box of the other. So the local
curves agree there, and u is one C² function on the block J.

(d) *Signs.* For a DEC (INC) cell the mean-value form
e′(y) ∈ e′(y_c) + [−1, 1]·sup|e″|·r is negative (positive). The supremum is
taken over U, or, when that fails (`curv_box = U2`), over a box U2 that contains
the Krawczyk image K. This is valid because for each y the unique zero in U
lies in K. The assembly checks K ⊂ U and K ⊂ U2 exactly. Here e′(y_c) is
enclosed by a separate tight run with radius 10^-11, whose box lies inside U
and therefore isolates the curve point u(y_c). For a CONVEX cell e″ > 0 on U
(or on U2). The labels read DEC* CONVEX* INC* from left to right. So g = e∘u is
strictly decreasing, then strictly convex, then strictly increasing, and has
exactly one critical point y*, where it attains its minimum.

(e) *The minimum is f.* The certified fold point of `../fold.md` (with error
2·10^-28) lies in U of the cell containing its ordinate. By uniqueness it is
u(y_f), and e′(y_f) = 0 there. So y* = y_f and min g = f.

(f) *Ends.* The left neighbour of the block is an EXCLUDED closed cell.
The right end of the block is y = Y_C, which the closed outer blow-up cell
excludes. So the endpoint values of g are not in S. Since g ≥ f > e₋, both endpoint
values exceed b.

(g) *Counting.* By (a)–(f), the cycles with gain e ∈ S correspond bijectively
to g^-1(e) ⊂ J. This set is empty for e < f, is {y_f} for e = f, and has two points
for f < e ≤ b. Primitive periodicity follows from the section lemma: each cycle
meets R exactly once.

(h) *Stability.* Let μ1, μ2 be the nontrivial Floquet multipliers, the
eigenvalues of the 2×2 return derivative DP_e on R at the fixed point.

* By Liouville's formula det DP_e = exp(∫_0^T div f dt) > 0. The normal
  speeds at the start and end of the return coincide at a fixed point.
* `floquet_slab.py` encloses DP_e on every graph cell's localisation box σ,
  which contains every return of the cell, for all e ∈ S. It certifies
  tr DP_e > 0 and det DP_e < 1 there (ledger `floquet_slab.json`, checked
  by the assembly).
* Along the graph det A = x′·det(DP_e − I) = −M e′. Here x′ = (z − 1)/2 > 0
  on R, and M = det B ≠ 0 on J has constant sign, positive at the fold.

So sign det(DP_e − I) = −sign e′.

* If e′ < 0 (decreasing side) and the μi are real, they have the same sign
  because det > 0. They are positive because tr > 0. Both are below 1, because
  (μ1 − 1)(μ2 − 1) > 0 and μ1μ2 < 1. If they are complex, |μi|² = det < 1.
  Either way C_a(e) is hyperbolic and orbitally asymptotically stable.
* If e′ > 0 (increasing side), (μ1 − 1)(μ2 − 1) < 0. The multipliers are
  real, one above 1 and one in (0, 1), so C_s(e) is a hyperbolic saddle.
* At the fold e′ = 0, so 1 is a multiplier of DP_f and the cycle is
  non-hyperbolic.

(i) *Equilibrium.* The equilibrium equations do not involve e. So p is the
unique equilibrium for every e, and the 20 Lyapunov pieces show it is a
hyperbolic sink with a certified attracting ball for every e ∈ S. ∎

Steps (a), (b), (d) and the trace and determinant bounds in (h) are
computer-assisted. Every other step is an exact rational check
(`assemble_slab.py`) or a classical theorem.

Figure: `fig_slab.png`. It shows, for each graph cell, the certified gain
enclosures of the zero curve at both cell ends (blue: DEC, orange: CONVEX,
green: INC, grey: graph cells outside the block, whose gain lies outside S),
and the label of every cell along the ray (light grey: EXCLUDED; hatched:
the blow-up strip). Every element is read from the ledgers; nothing is
sampled.

## 9. The d406f5a obligation

`../multiplicity/README.md` reduces the global count on [f, b] to excluding
the set

    G = 0 AND (M = 0 OR det DG ≤ 0),   G = (R, det A),

on all physical primitive upward returns with f ≤ e ≤ b. Here R is the
shooting residual, A = R_(y,z,T) and M = det R_(z,T,e).

**Corollary 9.1 (COMPUTER-ASSISTED CERTIFIED, with Theorem S).** The bad
set is empty on S ⊃ [f, b].

*Proof.* Every return with gain in S lies on the graph u (Theorem S, (a)–(c)).
There M ≠ 0, by the invertibility of B on every U. G = 0 means a return with
det A = 0, that is e′ = 0. By (d) this happens only in a CONVEX cell, where
det DG = M² e″ > 0. ∎

Definitions were re-derived before use. The identities det A = −M e′ and
det DG = M² e″ at neutral points are those of `../multiplicity/README.md`.
`c2flow.curvature` computes e′ = −det(R_(y,z,T)) / M and e″ from the second
derivative tensor by implicit differentiation. At the fold it gives
e″ = 0.105995 ± 2.5·10^-9, which encloses the independent value
0.1059945522630 (`selftest_slab.py`, check 2).

The argument of `../multiplicity/README.md` (descending in gain, each
minimum removes two solutions) is therefore no longer needed. Theorem S
gives the count directly. It also does not depend on the external NEON-02
archive.

## 10. Three-parameter neighbourhood

Theorem S is uniform in the gain over S at fixed widths 43/100. It says
nothing quantitative about varying the two gate widths.

* **PROVED (qualitative), conditional only on Theorem E.**
  `../persistence-count.md` and `../multiplicity/README.md` already give an
  open neighbourhood of (b, 0.43, 0.43) in (e, E_y, E_z) with exactly two
  cycles. Its inputs at b are Theorem E (Stage II, certified). No radius
  follows from that argument.
* **OPEN (quantitative).** No explicit width box is certified. Persistence
  is not assumed anywhere in Theorem S.

*Certificate strategy (executable, not executed).* Adjoin (E_y, E_z) as two
more constant states, exactly as the gain is adjoined in `rr4.py`.

* The equilibrium moves with the widths. The blow-up chart then needs p(E)
  as a function, which is available in closed form from x = 1/2, z = 1 and
  8 − tanh(p_y/E_y)·2 = 0.
* The fold becomes a curve f(E_y, E_z), so a fixed slab [e₋, b] no longer
  brackets it. Use instead the slab {e ≥ f(E) − η}, with η bounded below by
  the derivative of f in the widths. That derivative comes from the
  bordered system already integrated in `c2flow.py`.
* The fence lemma (Lemma F) and K′-mono both rest on sign conditions that are
  monotone in the gain only. For the widths they must be rechecked with
  interval widths.

The cost driver is the graph-zone stage 2, whose e″ enclosure grows linearly
with the box radius (about 1.5·10^6 per unit of radius in (y, z, T, e); §12).

## 11. Acceptance conditions

Theorem S is accepted when all of the following hold:

1. `assemble_slab.py` prints SLAB_ASSEMBLY_PASS on the committed ledgers;
2. `negative_tests_slab.py` rejects every corruption, and none of its
   soundness probes reports EXCLUDED on a box that contains a known cycle;
3. `selftest_slab.py` agrees with the Stage II integrator and the
   independent fold-curvature value;
4. every ledger entry is replayed by `verify_slab.py`, completely, with an
   identical outcome (CI jobs `cells-complete-replay`,
   `exterior-complete-replay` and `assembly`);
5. `SHA256SUMS` matches.

## 12. Further failed or abandoned approaches (kept)

* Unpinned floating-point kernels (ledger of commit eb2cb68). It was valid,
  but replays on CPUs that use other OpenBLAS kernels changed the seeds, and
  4 of about 1040 replayed cells were not re-certified. Superseded by the
  pinned regeneration (REPORT.md §4a).

* Interval gain directly in the attractor box (kbox): fails ('zu') because
  of interval width. Superseded by Lemma K′-mono (§2).
* Near-equilibrium cells in physical coordinates (`slab_pcells.py`, stage 1
  of the cell test): the gain column of the return derivative has an
  absolute floor of about 5·10^-9, which is larger than the displacement of
  order s². Every cell fails. Replaced by the blow-up chart.
* Blow-up chart with the scale δ as a ball (`blowup_p.py`): the enclosure
  inflates by the δ-width. Replaced by tracking δ as a fifth state (`Chart5`).
* Blow-up cells with ratio-2 widths: DP varies by about 400·h_δ, so cells
  of width 5·10^-5 are needed. The Y-test alone cannot thin, because the
  centre map is nearly the identity; the L-test was added.
* Graph cells at width 5·10^-4·√d (d = distance to the fold): the
  mean-value error of e′ is about 2.3·10^6·r², against |e′| ≈ 0.106·d, so
  the ratio is about 1.3 independently of d and most cells failed. Above
  y = 7.959784030551 the factor was reduced to 3·10^-4. The failed cells are
  kept in `cells_results.jsonl` and were bisected.
* Graph cells with the curvature enclosed on U only: on the saddle side
  (y > 7.972) the ratio of the e″ wrapping to |e′| grew above 1. The period
  window of U (radius about 3·10^-4) is much wider than the zero curve's
  (about 10^-5). The second curvature box U2 ⊃ K repairs this. The 181 first
  attempts are kept in `logs/cells_superseded_sign_failures.jsonl`.
* Stage 1 requiring gain contraction: toward the saddle side the gain
  sensitivity of the return, det ∂(P − id)/∂(z, e) ≈ P_y,e, falls from
  −0.04 (y = 7.97) to −0.02 (y = 7.98). Interval widths of J of 0.006 then
  prevent the (z, e) Krawczyk step from contracting the gain. The thinned
  box is still a valid enclosure, and stage 2 succeeds with the full slab
  as gain range. The 312 first attempts are kept in
  `logs/cells_superseded_gain_contraction.jsonl`. Whether stage 2 is tried
  is decided by a floating-point switch (graph gain within 2·10^-6 of S),
  which carries no proof weight.
* Physical-chart cells off the graph in [7.9845, 7.995]: there the slab lies
  1.5–8·10^-6 below the graph gain. The physical-coordinate return has an
  absolute floor of about 5·10^-9 against a displacement of order
  s²·A ≈ 10^-9, so stage 1 cannot exclude them at any width. These attempts
  are kept in `cells_results.jsonl`, outside the ledger range. The strip is
  covered instead by the blow-up chart (`blowup_ext.py`), where the same
  cells are excluded by the L-test in about 15 s each.
* SharkByte / SharkByte Certify: no such package, repository or tool was
  found in the repository, its branches, or the Python package index
  reachable from the execution environment. All validated arithmetic uses
  python-flint 0.9.0 (Arb ball arithmetic).
