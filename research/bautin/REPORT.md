# Report: the Bautin point — location, unfolding and exact cycle count across it

## 1. Baseline and scope

* Branch `research/bautin-unfolding-closure`, created from
  `7f1460ecd69367816411b9e28aff9c8f07852b71`
  (`research/three-parameter-bifurcation-classification`, draft PR #12;
  push run 52154615511 and pull-request run 52154622043, 267/267 jobs
  each). Theorems W1–W25, Corollary W-U21, Proposition W-ext and all their
  ledgers are used unchanged; nothing under `research/widths`,
  `research/hopf`, `research/slab` or `research/global-closure` is
  modified. PR #12 and its checkpoint are untouched.
* Not used and not modified: the Floquet closure of the coefficient-20
  configuration (PR #11, accepted at `f0db748`) and the `research/floquet-*`
  branches. No statement about the coefficient-20 configuration is made or
  transferred.
* System, for gate widths (E_y, E_z) > 0 and gain e > 0, in the closed
  nonnegative octant: x′ = z(1−x) − x, y′ = H = (x(10−y) − tanh(y/E_y))/2,
  z′ = e·tanh(z/E_z)·H + 1 − z; κ = e·tanh(1/E_z).
* Bautin box BA = [2/5, 23/50] × [431041/10⁶, 4312/10⁴]; gain slab
  κ ∈ [51923059/10⁷, 1622597/312500]. The face E_z = 431041/10⁶ is the
  upper face of U₂₁ (Corollary W-U21).
* Mathematics: [BAUTIN.md](BAUTIN.md). Failed attempts and corrections:
  [FAILED.md](FAILED.md). History: [CHRONOLOGY.md](CHRONOLOGY.md).
  Decisions: [ACCEPTANCE.json](ACCEPTANCE.json). Manifest:
  [SHA256SUMS](SHA256SUMS).

## 2. Results

| Result | Statement | Class |
|---|---|---|
| Proposition M (§2) | h″(0) = 2K_s(0; E) on the δ-chart; at the Bautin width h″(0) = 0, so the label word of the width boxes fails on every box containing E_B, and its margins vanish like E_B − E_z | PROVED |
| Proposition L (§3) | for every E_y ∈ [2/5, 23/50], l1(E_y, ·) has exactly one zero E_B(E_y) on N, transversal (dl1/dE_z ≤ −3.322), E_B ∈ [E_lo, E_hi] of width 5.72·10⁻¹³; l2 ≤ −1.008 on N; (κ, E_z) ↦ (Re λ, l1) is regular there | COMPUTER-ASSISTED CERTIFIED |
| **Proposition G** (§3a) | on the Hopf surface l1 = c₀ + c₁a + c₂a² + c₃b, with a = e·g′(1), b = e·g″(1) the slope and curvature of the z-gate at the equilibrium and c_i depending on E_y only; at the idealized data (c₀, c₁, c₂, c₃) = (78√26/1498181485)·(1957236, −958723, 80652, 721215) | PROVED (reduction; exact coefficients by symbolic computation) |
| Proposition G (iii) | for every E_y ∈ (0, 23/50] the Hopf bifurcation is subcritical for every E_z < E_B(E_y) and supercritical for every E_z > E_B(E_y): l1 has exactly one zero on (0, ∞), in (E_lo, E_hi) | COMPUTER-ASSISTED CERTIFIED |
| Proposition G (v) | E_B* = 0.431106009243929698779584591249… (root of an explicit equation with integer coefficients; the Bautin width of the limit E_y → 0⁺), and \|E_B(E_y) − E_B*\| ≤ sech²(8/E_y)(A₀ + A₁/E_y + A₂/E_y² + A₃/E_y³) ≤ 5.3·10⁻¹⁵ | COMPUTER-ASSISTED CERTIFIED |
| Corollary G (§3a) | over E_y ∈ (0, 23/50], E_z > 0 every Hopf point is nondegenerate except on the Bautin curve E_z = E_B(E_y), whose points are nondegenerate Bautin points: l2 ≤ −1.0096749, dl1/dE_z ≤ −3.3225141 along the whole curve (`bautin_curve.py`) | COMPUTER-ASSISTED CERTIFIED (hypotheses); local diagrams by the Hopf and Bautin theorems |
| Lemma S (§4) | the symmetric half-period chart is real-analytic in the squared amplitude s = ρ², through s = 0 | PROVED |
| Lemmas B and I (§§6–7) | the count in s; the s-chart branch carries every nonconstant periodic orbit with gain in the slab | PROVED (with certified inclusions) |
| **Theorem BA** (§10) | exact cycle counts below, on and above the Bautin surface, stability and hyperbolicity, one analytic branch, the certified quadratic unfolding with explicit remainder and validity domain, the fold surface with uniform scaling bounds, the degenerate Hopf amplitude law | COMPUTER-ASSISTED CERTIFIED |
| Theorem L (§9) | (κ_H − κ_F)/(E_B − E_z)² → C_sep ∈ [14.1396, 14.1410], s_F/(E_B − E_z) → C_amp ∈ [0.97273, 0.97283] | PROVED; constants COMPUTER-ASSISTED CERTIFIED |
| Proposition N (§9) | K_ss(0; E_B) = −2l2c²α′/ω: the s-chart and the closed-form l2 agree (relative difference below 5.1·10⁻⁵) | PROVED; consistency COMPUTER-ASSISTED CERTIFIED |
| **Corollary BA-U** (§11) | classification over [2/5, 23/50] × [429/1000, 4312/10⁴], across the Bautin curve, one analytic fold surface ending on the Hopf surface exactly along it | COMPUTER-ASSISTED CERTIFIED |
| **Theorem BA-G** (§11a) | global attractor and basins on BA × [K_LO, K_TOP]: 𝒜 = {p} without cycles; in the bistable window the Stage II Theorem G structure (basins of p and C_a separated by W^s(C_s), basin of p inside 𝒜 of extent < 2√s_F); on and above the Hopf surface C_a attracts every orbit off the curve W^s(p); at the fold only the limit sets | COMPUTER-ASSISTED CERTIFIED (Theorem BA, (F1), (F2) and classical theorems) |
| Lean ledger (§10 here) | coverage, tag words, link and brackets of the exact ledgers | KERNEL-VERIFIED |
| Closing check in the original system | sampled s-chart orbits close under an unrelated integrator | NUMERICALLY SUPPORTED |
| Value of E_B | E_B ≈ 0.43110601, not 0.4311067 as written in `../widths` | correction (§11 here) |
| Gains outside the slab; widths outside U; basins at the fold surface; extent of W^s(C_s) outside 𝒜 | | OPEN |
| Remainder of the truncated normal form | replaced by the certified model of K in s | NOT EXECUTED |

Section numbers in the table refer to [BAUTIN.md](BAUTIN.md) unless
stated otherwise.

## 3. The mechanism

The width boxes parametrize the small cycles by the crossing distance δ and
need a label word with h″ < 0 at δ = 0 and h″ > 0 on the fold block.
Proposition M (BAUTIN.md §2, PROVED): h″(0) = 2K_s(0; E) with K the gain as
a function of the squared amplitude s, K_s(0; E) ∝ −l1(E); so h″(0) = 0 at
the Bautin width, no box containing it admits the label word, and the
margins of the δ-chart vanish like (E_B − E_z) as E_z ↑ E_B. In B25 they
were already of the order of the enclosure widths; approaching E_B by
further boxes cannot terminate. In s the branch is non-degenerate uniformly
across E_B: K(0; E) = κ_H(E_y), K_s(0; ·) changes sign transversally at
E_B, and K_ss(0; E_B) > 0. The Bautin point is an ordinary quadratic fold of
s ↦ K(s; E) that moves into s = 0 as E_z ↑ E_B; the separation of the fold
from the Hopf surface is the depth K_s²/(2K_ss) of that fold, quadratic in
E_B − E_z.

Why l1 changes sign, and only once (Proposition G, BAUTIN.md §3a). On the
Hopf surface the equilibrium and its linearization do not depend on E_z,
and E_z enters the cubic terms only through the slope a = e·g′(1) and the
curvature b = e·g″(1) of the z-gate at z = 1; the invariant formula for
l1 is affine in the cubic terms and quadratic in the quadratic ones, so
l1 = c₀ + c₁a + c₂a² + c₃b exactly. The constant c₀ > 0 is the
contribution of the bilinear couplings x·z and x·y: with a gate of zero
slope and curvature the Hopf bifurcation would be subcritical. Both gate
terms are stabilizing, and at the Bautin width they balance c₀:
c₀ ≈ 0.5196, c₁a + c₂a² ≈ −0.1139, c₃b ≈ −0.4057, the curvature carrying
78 % of the cancellation. Narrowing the gate (E_z ↓) moves the operating point z = 1
into saturation, where a and |b| decrease monotonically; so l1 increases
monotonically back to c₀ and has exactly one zero, transversal. The y-gate
is saturated at the equilibrium (p_y ≈ 8, p_y/E_y > 17), and E_y enters
only through terms of order e^(−16/E_y).

The chart in s is the symmetric half-period chart (BAUTIN.md §4): a pair of
points W± = p ± ρa + sb on the section plane, joined by two flights with
times T̄ ± ρΔT, with the six closing conditions written for the blown-up
variables a, b, in which only s = ρ² appears. The residual is real-analytic
in s up to and including s = 0 (Lemma S).

## 4. Location of the Bautin surface

`bautin_locate.py` evaluates the closed-form normal-form recursion of
`../bautin.py` in Arb (512 bits) on the Hopf surface κ = κ_H(E_y), with E_y
as one ball over [2/5, 23/50] and E_z as a first-order jet, on 159 pieces of
N. Proposition L: for every E_y, l1(E_y, ·) has exactly one zero E_B(E_y)
in N, and

    E_B(E_y) ∈ [E_lo, E_hi] = [431106009243583679/10¹⁸, 107776502311038971/(25·10¹⁶)],

an interval of width 5.72·10⁻¹³ (E_B ≈ 0.43110600924), so the dependence of
the Bautin width on E_y over the whole range is below 5.72·10⁻¹³.
Proposition G (`l1_structure.py`, a different method: the invariant formula
in closed form, Arb, 256 bits) confirms the bracket independently, shows
that it contains the only zero of l1 on all of E_z > 0 for every
E_y ∈ (0, 23/50], and sharpens the E_y-dependence to
|E_B(E_y) − E_B*| ≤ 5.3·10⁻¹⁵ around the idealized Bautin width
E_B* ≈ 0.43110600924392969878 (5.4·10⁻¹⁶ at E_y = 43/100). On N:
dl1/dE_z ≤ −3.32227785512 (transversality), l2 ≤ −1.00828579068 (the second
Lyapunov coefficient is negative and bounded away from 0), dRe λ/dκ ≥
0.0758187528039 and λ₃ ≤ −3.25; the map (κ, E_z) ↦ (Re λ, l1) is regular at
the Bautin point. These are the hypotheses of the Bautin theorem; the
theorem itself, which is local and non-quantitative, is not used.

An unrelated computation confirms the location: validated shooting of the
full system (`bpoint.py`) gives K_s(0; a) < 0 < K_s(0; b) with
[a, b] = [E_lo − 10⁻⁹, E_hi + 10⁻⁹], and the identification
K_s(0; E) = −(ω/α′)l1(E)/c₀² (BAUTIN.md §6) shows that the zero of K_s(0; ·)
is the zero of l1. The earlier audit of the equal-width path
(`../orbit-stability.md`) is consistent with Proposition L.

## 5. Theorem BA: the unfolding and the exact cycle count

Theorem BA is stated in full in [BAUTIN.md §10](BAUTIN.md). In short, for
every (E_y, E_z) ∈ BA and every gain κ ∈ [K_LO, K_TOP]:

* below the Bautin surface (E_z < E_B(E_y)): 0, 1, 2 and 1 nonconstant
  periodic orbits for κ below, at, between, and at or above the fold and
  Hopf surfaces; between them a hyperbolic saddle cycle and a hyperbolic
  attracting cycle;
* at and above the Bautin surface: no cycle for κ ≤ κ_H, one hyperbolic
  attracting cycle for κ_H < κ ≤ K_TOP; no fold, no saddle cycle;
* the equilibrium is unique, a hyperbolic sink for κ < κ_H;
* all cycles lie on one real-analytic branch parametrized by the squared
  amplitude s, whose gain K(s; E) satisfies the certified two-sided model
  K − κ_H − K_s(0; E)s ∈ [m, M]s²/2 on an explicit interval of s, with
  K_s(0; E) proportional to E_z − E_B within [q₁, q₂].

The two-parameter unfolding of the Bautin point in the original
three-dimensional system is the family K(s; E_y, E_z) − κ = 0: a quadratic
fold in s that moves into s = 0 as E_z ↑ E_B, with explicit remainder and
validity domain, certified uniformly across E_B.

## 6. Scaling laws

Over BA below the Bautin surface, uniformly in E_y (Theorem BA (5)):

    s_F ∈ [0.7111433289, 1.504148181]·(E_B − E_z),
    κ_H − κ_F ∈ [10.12143452, 22.32006390]·(E_B − E_z)²,
    ∂κ_F/∂E_z ∈ [20.22519713, 44.64012779]·(E_B − E_z),
    e_H − e_F ∈ [10.3188544064, 22.7561727316]·(E_B − E_z)²,

with the sharp limits of Theorem L, C_amp ∈ [0.972737361676, 0.972826515325]
and C_sep ∈ [14.1396282315, 14.1409831048]; δ_F/(E_B − E_z)^{1/2} →
C_amp^{1/2} ∈ [0.986274, 0.986320] for the crossing distance of the fold
cycle. At E_z = E_B(E_y), for 0 < κ − κ_H ≤ m·s_C²/2, the attracting
cycle born at κ_H has squared amplitude
s ∈ [(2(κ − κ_H)/M)^{1/2}, (2(κ − κ_H)/m)^{1/2}] (Theorem BA (6)), so its
amplitude grows like (κ − κ_H)^{1/4}.

The uniform constants bracket the limits within a factor of 1.6
because the K″ enclosures of the s-cells are wide (§12). The leading-order
normal-form predictions of the separation and of the fold amplitude are
asymptotically exact (Theorem L with Proposition N:
(ω/α′)l1′²/(4|l2|) ∈ [14.1402667909, 14.1403445155] ⊂ C_sep).

## 7. Corollary BA-U: the union with W-U21

Corollary BA-U ([BAUTIN.md §11](BAUTIN.md)) composes Corollary W-U21 and
Theorem BA across the face E_z = 431041/10⁶ (`bunion.py`,
`union_U21_BA.json`). Over U = [2/5, 23/50] × [429/1000, 4312/10⁴], with the
gain slab of each box: bistability below the Bautin curve, a unique
attracting cycle and no fold at and above it; one real-analytic fold surface
with κ_F(E_y, 431041/10⁶) ∈ [5.192307606099, 5.192307632572] on the face, κ_H − κ_F ≥
5.973·10⁻⁸ on U₂₁, κ_H − κ_F ∈ [10.12143452, 22.32006390]·(E_B − E_z)² on BA, and
contact with the Hopf surface exactly on the Bautin curve. There is no gap
between the certified regions: U₂₁ ends where BA begins, both cover the
same E_y range, and the two certificates give intersecting fold enclosures
on the common face.

## 7a. Theorem BA-G: global attractor and basins

Theorem BA-G ([BAUTIN.md §11a](BAUTIN.md)) turns the counts into a global
classification on BA × [K_LO, K_TOP]. It uses three things: the standing
facts (F1) (absorbing box, competitive structure) and (F2) (injective
projection of the attractor, one crossing per ray, nesting), which are
proved for every positive parameter; the counts, Floquet types and
equilibrium type of Theorem BA; and classical theorems (the competitive
Poincaré–Bendixson theorem, the Hartman–Grobman theorem and the reduction
principle at p, the argument of the Butler–McGehee lemma). The
classification:

* without cycles (below the fold, or at and above the Bautin curve with
  κ ≤ κ_H) the global attractor is {p} and every orbit converges to p;
* in the bistable window the structure of the Stage II Theorem G holds:
  the attractor is the disk bounded by C_a, and the basins of p and of C_a
  are open, with W^s(C_s) as their common boundary in the open octant.
  Inside the attractor the basin of p is the disk bounded by C_s, of extent
  below 2√s_F along the section line;
* above the Hopf surface, and on it below the Bautin curve (where p is a
  non-hyperbolic, weakly repelling focus), the attractor is the disk
  bounded by C_a, filled by the unstable set of p, and C_a attracts every
  orbit off the one-dimensional stable set W^s(p).

At the fold only the limit sets are classified.

## 8. Certificates

| Certificate | Record | Content | Wall time |
|---|---|---|---|
| Bautin surface, closed form (Proposition L) | `bautin_locate.json` | l1 on 159 pieces of N, E_y as one ball: E_B(E_y) ∈ [E_lo, E_hi] (width 5.72·10⁻¹³), dl1/dE_z ≤ −3.32227785512, l2 ≤ −1.00828579068, dRe λ/dκ ≥ 0.0758187528039, λ₃ ≤ −3.25 | 1 s |
| Invariant formula (Proposition G) | `l1_structure.json`, `l1_structure_sym.py` | G0–G5: Hopf nondegeneracy for E_y ∈ (0, 23/50], the coefficients c_i, one zero of l1 on E_z > 0, E_B* and the bound 5.3·10⁻¹⁵ on \|E_B(E_y) − E_B*\|; exact c_i at the idealized data | seconds |
| Bautin curve (Corollary G) | `bautin_curve.json` | l2 ≤ −1.0096749 and dl1/dE_z ≤ −3.3225141 along the whole curve, E_y ∈ (0, 23/50] | seconds |
| Exterior strips | `box_BA/exterior_ledger.json` | 613 strips on [Y_L, Y_B], all EXCLUDED | 6047 s |
| Physical ray cells | `box_BA/cells_ledger.json` | 313 cells on [Y_B, Y_STAR_W], all EXCLUDED | — |
| Zone P− cone | `box_BA/cone_part0of2.jsonl`, `box_BA/cone_part1of2.jsonl` | 299 + 299 knots on two κ sub-slabs | 371 s + 413 s |
| δ-chart | `box_BA/bchart_ledger.json` | 135 leaves on [0, D_TOP]: 67 UNIQUE, 60 OUTSIDE, 8 EXCLUDED; δ_link = 255000000001/10¹³; 67 joins (46 in U₀, 21 in U) | about 2 h, three processes |
| s-chart | `box_BA/schart_ledger.json` | 16 columns × [0, 7/10⁴], 502 cells (189 CONVEX, 313 INC), every column word C⁺I⁺ | about 4 h, one to four processes |
| s-joins, E-joins | `box_BA/schart_joins.jsonl`, `box_BA/schart_ejoins.jsonl` | 486 and 15 Krawczyk joins, none failing | 951 s, 23 s |
| Point jets at the bracket | `box_BA/bpoint.json` | K_s(0; a) < 0 < K_s(0; b), K_ss(0; E_B), K_sE(0; E_B), C_sep, C_amp, Proposition N | 59 s |
| Floquet bounds | `box_BA/floquet_b.json` | 67 UNIQUE leaves, blow-up chart, one piece each: tr DP ≥ 0.6315, det DP ≤ 0.2806 | 51 s |
| Exact assembly | `box_BA/assembly.json` | all checks of BAUTIN.md §§7–10; gain floor K ≥ 5.1923075979 | 1 s |
| Union with W-U21 | `union_U21_BA.json` | Corollary BA-U across the face E_z = 431041/10⁶ | below 1 s |

Logs of every run are in `box_BA/logs/`; the failed physical-box Floquet run
is kept as `box_BA/failed_floquet_physical.json` (`FAILED.md` B22). Wall
times are on a four-core container; the δ-chart and the s-chart were
interrupted by a container restart and resumed from their records
(CHRONOLOGY.md).

## 9. Verification

Complete replays in CI (each recomputes the certificate from the recorded
inputs and compares the fixed record fields; any difference rejects):

* every s-cell (6 shards), every s-join and E-join, the point jets at s = 0;
* every δ-chart leaf (6 shards) and every Floquet bound;
* every zone P− cone piece of both parts, every exterior strip and every
  physical ray cell (3 shards each);
* the closed-form Bautin surface (`bautin_locate.py`, compared without its
  run time, `FAILED.md` B19), the exact assembly and the union (compared
  byte for byte);
* determinism: one s-cell shard (1/25 of the cells) is replayed with the
  alternative libm code path (`GLIBC_TUNABLES=glibc.cpu.hwcaps=-AVX2,-FMA`,
  which clears the FMA and AVX2 bits of the active CPU features); CAPD
  encloses exp by its own Taylor series with directed rounding, so the C
  library enters only the step-size control;
* hostile controls of the replays themselves (`replay_hostile.py`): a
  corrupted s-cell, s-join, E-join, δ-leaf and Floquet entry are each
  rejected by the replay function of CI, uncorrupted entries accepted.

Hostile controls (`negative_tests_b.py`, `formal/lean_negative.py`): 53 corruptions of the certificate data and 8 of the union are each
rejected by the exact assembly or by `bunion.py`. They cover the exterior,
ray and cone ledgers; the δ-chart (labels, gaps, the chart top, Krawczyk
images, end enclosures, joins, the link, OUTSIDE gains, det B, U₀); the
s-chart (labels and column words, K′, K″, dδ/dρ, crossing slopes, flight
times, the gain floor through m and through q₂, Krawczyk images, centre
zeros, κ_H at s = 0, K_sE, the reach); the s-joins and E-joins; the anchor;
the point jets; the Floquet entries and pieces (bounds, c-range, tiling,
leaf ends); and the union. Twelve soundness probes pass: an INC label where
K′(0) < 0 is not certified, a bracket end below E_B, a replay with a
displaced box, sign changes of the closed form and of the invariant l1 on
brackets that miss E_B, an exact coefficient changed by one unit, the
Bautin curve on a bracket without a zero of l1 and with a wrong y-gate
slope, and an interval Newton ball displaced by 10⁻⁵⁰ are all rejected; a
δ-cell given gains 2.5·10⁻⁶ to 4·10⁻⁶ below κ_H is excluded, and one given
gains from K_LO to 2·10⁻⁷ below κ_H certifies no cycle inside that slab
(`FAILED.md` B24). The Lean kernel rejects ten corruptions
(`formal/lean_negative.py`, §10).

Independent check of the new integrator (NUMERICALLY SUPPORTED, no proof
weight; `check_orbits_float.py`): from the certified s-chart data the
original three-dimensional system is integrated with scipy (DOP853,
rtol 10⁻¹³), not with the s-chart code; every sampled half-orbit
W₊ → W₋ → W₊ closes with relative defect below 7.9·10⁻¹¹ in units of ρ (52 sampled orbits) and no interior crossing
of the plane x = 1/2. A wrong field or closing condition in
`capd/schart.cpp` would give defects of order one. Two further consistency
checks come from unrelated computations: the zero of K_s(0; ·) (validated
shooting of the full system) lies in (a, b) ⊃ [E_lo, E_hi] (closed-form
normal form), and Proposition N matches K_ss(0; E_B) with the closed-form
l2 to relative below 5.1·10⁻⁵.

Decimal audit (`audit_decimals_b.py`): every decimal bound quoted in
BAUTIN.md, REPORT.md and README.md is an outward rounding of the exact
certificate value, and no inward rounding of a certified end occurs.

## 10. Lean

`formal/BLedger.lean` (generated by `formal/gen_ledger_b.py` from the
ledgers; `SlabCoverage.lean` is a byte-identical copy of
`../slab/formal/SlabCoverage.lean`) proves by `decide`, for the exact
rational endpoints of the ledgers:

* the ray ledger (exterior strips and physical cells) tiles
  [Y_L, Y_STAR_W] without gap or overlap, every cell is EXCLUDED;
* the δ-chart tiles [0, D_EXT] and meets the ray ledger
  (Y_STAR_W + D_EXT ≥ 8 + 10⁻¹³ ≥ p_y); its tag word is accepted by the
  automaton (1|4)* 1 (0|4)*, it starts with a UNIQUE cell at δ = 0, the cells
  from the link on are OUTSIDE or EXCLUDED, every OUTSIDE gain enclosure
  misses the slab, and DELTA_LINK is at most the certified reach of the
  s-chart;
* the E_z columns of the s-chart tile N, and in every column the s-cells
  tile [0, S_TOP] with a tag word accepted by 2+ 3+ (CONVEX+ INC+);
* the brackets 431041/10⁶ < a ≤ E_lo < E_hi ≤ b < 4312/10⁴.

`formal/HopfIdeal.lean` (hand-written) proves by `decide` the exact algebra
of the idealized Hopf data of Proposition G: for M = 104·A at κ = 135/26
the characteristic coefficients computed from the entries are those of
(μ + 338)(μ² + 1664), i.e. det(λI − A) = (λ + 13/4)(λ² + 2/13); the Hopf
gain 135/26, ω² = 2/13 and the crossing rate 169/2229, cross-multiplied.

`AxiomsB.lean` prints the axioms of every theorem: 68 of the 73 printed theorems depend on no axiom; `Slab.BA.ray_zo`, `Slab.BA.ray_kOK` and `HopfIdeal.char_poly_factors` depend on `propext`, and `Slab.cover_of_chainOK` and `Slab.BA.ray_chain` on `propext` and `Quot.sound`. No `sorry`,
`admit`, `native_decide` or `Classical` appears. `formal/lean_negative.py`
corrupts eight entries of a copy of the ledger (a gap in the ray, a wrong
ray tag, a δ-chart starting with EXCLUDED, a UNIQUE cell after the link, a
CONVEX s-cell after the INC block, the chart top and the ray ledger not
meeting, non-nested brackets, the link beyond the reach) and two of
`HopfIdeal.lean` (a matrix entry, the crossing rate); the kernel rejects
each. These are statements about finite rational data only
(KERNEL-VERIFIED); the validated integration, the Krawczyk and sign tests
and the analytical lemmas are not formalized.

## 11. Corrections to earlier statements

* **The value E_B ≈ 0.4311067 is wrong in the seventh significant digit.**
  It appears in `../widths/README.md`, `../widths/REPORT.md`,
  `../widths/WIDTHS.md`, `../widths/CHRONOLOGY.md` and the description of
  PR #12; the certified value is E_B ∈ [E_lo, E_hi] =
  [0.4311060092435, 0.4311060092442] (Proposition L), i.e. E_B ≈ 0.43110601,
  as `../hopf/NORMAL_FORM.md` (E_z ≈ 0.431106) and `../orbit-stability.md`
  (0.431106008887 < ε* < 0.431106009484 on the equal-width path) state.
  Consequently the distance from the top of U₂₁ to the Bautin width is
  E_B − 431041/10⁶ ≈ 6.5·10⁻⁵, not 6.6·10⁻⁵. No certificate of the width
  boxes used the value: it entered only the prose and the floating-point
  survey constant "κ_H − κ_F ≈ 14.09 (E_B − E_z)²" of `../widths`, which is
  superseded by the certified limit C_sep of Theorem L. The files of
  `../widths` are not modified (they are the accepted state of PR #12); the
  correction is recorded here.
* **Ray split of the Bautin box.** The chart extension of the width boxes
  (2/100) does not suffice on BA: the physical cells just below the chart
  cannot be certified there (`FAILED.md` B18). BA uses the extension 3/100;
  this changes no statement of the width boxes.
* No other correction to an existing claim was found.

## 12. Open obligations and the remaining obstruction

* **Gains outside the slab** (over BA): OPEN. Large-amplitude cycles at
  gains far above κ_H are not excluded or counted.
* **Widths outside U = [2/5, 23/50] × [429/1000, 4312/10⁴]**: the cycle
  counts are OPEN there. The local classification of the Hopf surface
  extends to E_y ∈ (0, 23/50], E_z > 0 (Proposition G, Corollary G), without
  certified neighbourhood sizes.
* **Basins**: classified by Theorem BA-G on BA × [K_LO, K_TOP] except, beyond
  the limit sets, on the fold surface; the extent of the separatrix W^s(C_s)
  outside the attractor is not quantified. OPEN there.
* **Remainder of the truncated normal form**: NOT EXECUTED and not needed;
  the certified quadratic model of K in s replaces it, and the normal-form
  fold predictions are shown to be asymptotically exact (Theorem L,
  Proposition N).
* **Continuous dynamics in Lean**: not formalized; the Lean development
  covers the bookkeeping and the exact algebra of the idealized Hopf data
  only.

The remaining obstruction to wider parameter regions is not at the Bautin
point any more: the s-chart is uniform across it. It is the cost of the
global exclusion pieces (cone, exterior strips, physical ray cells and the
δ-chart near the chart top, `FAILED.md` B18) for wider width ranges, and
the width of the second-derivative enclosures in s (the union of the K″
enclosures over the CONVEX cells, [19.73, 40.03], lies within about ±34 %
of K_ss(0; E_B) ∈ [29.884, 29.887]), which keeps the uniform constants of Theorem
BA (4) within a factor of 1.6 of the sharp limits. The smallest
missing lemma for sharp uniform constants is a third-derivative enclosure
of K in s on [0, s_F].

## 13. Reproduction

See [README.md](README.md#reproduction).
