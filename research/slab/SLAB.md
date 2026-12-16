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

## 7. Status ledger

See `README.md` in this directory for the current obligation table.
