# The Bautin point of the soft-wall system: location, unfolding and exact cycle count across it

## 0. Scope and provenance

Parent: `7f1460ecd69367816411b9e28aff9c8f07852b71` (head of the three-parameter
phase, Theorems W1–W25 and Corollary W-U21, `../widths/WIDTHS.md`). Every file
under `../widths`, `../hopf`, `../slab` and `../global-closure` is used
read-only; this directory adds the Bautin box to the box registries through
two shims (`wconfig.py`, `wslab.py`) that execute the unchanged registries
with one extra entry each.

System (closed nonnegative octant, κ = e·tanh(1/E_z), §1 of `../widths/WIDTHS.md`):

    x′ = z(1 − x) − x,
    y′ = H = (x(10 − y) − tanh(y/E_y))/2,
    z′ = e·tanh(z/E_z)·H + 1 − z.

Bautin box and gain slab:

    BA = [2/5, 23/50] × N,   N = [431041/10⁶, 4312/10⁴] = [0.431041, 0.4312],
    κ ∈ [K_LO, K_TOP] = [51923059/10⁷, 1622597/312500] = [5.1923059, 5.1923104].

The face E_z = 431041/10⁶ is the upper face of U₂₁ (Corollary W-U21); the
Bautin width E_B ≈ 0.4311060 lies inside N.

Evidence classes as in `../widths/WIDTHS.md`: PROVED (analytical),
COMPUTER-ASSISTED CERTIFIED (validated interval computation plus an exact
rational assembly), KERNEL-VERIFIED (Lean, bookkeeping only),
NUMERICALLY SUPPORTED, OPEN.

## 1. Inherited facts (PROVED; values COMPUTER-ASSISTED CERTIFIED)

* **Lemma H-κ** (`../widths/WIDTHS.md` §2). For all E_y, E_z > 0 the
  equilibrium p = (1/2, p_y, 1) is unique; κ_H(E_y) = 2a_H/TP does not depend
  on E_z; over E_y ∈ [2/5, 23/50]: 135/26 ≤ κ_H(E_y) ≤ 135/26 + 3.6·10⁻¹⁴ and
  p_y ∈ [8, 8 + 10⁻¹³]. p is a hyperbolic sink for κ < κ_H and has a
  two-dimensional unstable manifold for κ > κ_H; the third eigenvalue is
  ≤ −13/4.
* **Lemma K-mono-W** (§3 there): one absorbing box K serves every κ ≤ K_TOP
  and every width in the box; every nonconstant periodic orbit lies in K.
* **Section lemma** (`../section-count.md`): every nonconstant periodic orbit
  crosses R = {x = 1/2, y < p_y, z > 1} exactly once per period
  (competitive sign structure, all positive widths).
* **Reverse positivity** (`../global-dynamics.md`): both transverse Floquet
  multipliers of a nonconstant periodic orbit are real and positive.
* **Bridge identity** (`../bridge.md`, `../hopf/CHAIN.md` §6): on a chart cell
  with det B̃ > 0, det(DP − I) = M h′(δ)/x′ with M/δ² = det B̃ > 0 and x′ > 0 on R.

## 2. The mechanism: why the δ-chart degenerates at the Bautin point (PROVED)

The width boxes B1–B25 parametrize the branch of small cycles by the crossing
distance δ = p_y − y on R and read the gain as a function h(δ) along it
(`../widths/WIDTHS.md` §5). Their count needs the label word
CONCAVE0 CONCAVE* DEC* CONVEX+ INC+, in particular h″ < 0 on a cell [0, d₁]
and h″ > 0 on the fold block (Lemma U).

Let K(s; E) be the gain on the branch as a function of the squared amplitude
s (Section 3; K is real-analytic in s at s = 0) and δ = δ₊(s) = √s − sβ_y(s)
the crossing distance. Inverting, s = δ² + 2β_y(0)δ³ + O(δ⁴), hence

    h(δ) = κ_H + K_s(0; E)·δ² + 2β_y(0)K_s(0; E)·δ³ + (K_ss(0; E)/2 + O(K_s))·δ⁴ + O(δ⁵),
    h″(0) = 2K_s(0; E).

By the classical branching formula (Hassard–Kazarinoff–Wan 1981, Ch. 1;
Kuznetsov 2004, §3.5) K_s(0; E) = −(ω/α′)·l1(E)/c₀(E)² with c₀ > 0 the ratio
of the two amplitudes, α′ = dRe λ/dκ > 0. Hence:

**Proposition M (PROVED).** (i) h″(0; E) = 2K_s(0; E) for every width of
the chart. (ii) At the Bautin width E_B one has h″(0) = 0 and
h(δ) − κ_H = (K_ss(0; E_B)/2)δ⁴ + O(δ⁵); hence no box containing E_B admits
the label CONCAVE0 (sup h″ < 0 on a cell [0, d₁]), and the label word of the
width boxes fails on every such box. (iii) As E_z ↑ E_B the inflection point
δ_c of h and the curvature at the fold satisfy

    δ_c²/(E_B − E_z) → C_amp/3,   h″(δ_F)/(E_B − E_z) → 4K_sE(0; E_B),

with C_amp = K_sE/K_ss (Theorem L): both tend to 0 at the rates shown.

*Proof.* (i) is the expansion above, valid since δ₊ is analytic in ρ with
δ₊′(0) = 1, so s(δ) is analytic and h(δ) = K(s(δ); E). (ii) follows from
K_s(0; E_B) = 0 (Section 6) and K_ss(0; E_B) > 0 (Section 9). (iii) From the
expansion, h″(δ) = 2K_s(0)(1 + O(δ)) + 6K_ss(0)δ² + O(δ³) uniformly near
(0, E_B); with K_s(0; E) = −K_sE(0; E_B)(E_B − E_z)(1 + o(1)) the zero δ_c
and the critical point δ_F (δ_F² = −K_s(0)/K_ss(0)·(1 + o(1))) give the
limits. ∎

So every δ-chart certificate of the label word needs enclosure widths that
tend to 0 as E_z → E_B. In B25 (E_B − E_z ∈ [6.5·10⁻⁵, 7.6·10⁻⁵]) the
certified margins, sup h″ ≤ −3.81·10⁻⁵ on the concave cells and
inf h″ ≥ 4.95·10⁻⁶ on the fold block (`../widths/WIDTHS.md` §7zp), were
already of the order of the enclosure widths; approaching E_B by further
boxes cannot terminate (`FAILED.md` B1).

In the variable s the same branch is non-degenerate uniformly across E_B:
K(0; E) = κ_H, K_s(0; E) changes sign transversally (K_sE(0; E_B) ≠ 0, the
s-chart form of dl1/dE_z ≠ 0), and K_ss(0; E_B) > 0 (the s-chart form of
l2 < 0). The Bautin point is an ordinary quadratic fold of s ↦ K(s; E) that
moves to s = 0 as E_z ↑ E_B. Sections 3–8 make this exact and certify it.

## 3. Location of the Bautin surface (COMPUTER-ASSISTED CERTIFIED)

`bautin_locate.py` (Arb, 512 bits) evaluates the closed-form normal-form
recursion of `../bautin.py` on the Hopf surface κ = κ_H(E_y), with E_y as one
ball over [2/5, 23/50] and E_z as a first-order jet, and certifies
(`bautin_locate.json`, BAUTIN_LOCATE_PASS):

* p_y ∈ [8, 8 + 10⁻¹³];
* on N, in 159 pieces: dl1/dE_z ≤ −3.32227785512, l2 ≤ −1.00828579068,
  dRe λ/dκ ≥ 0.0758187528039, third eigenvalue ≤ −3.25;
* l1(E_lo) > 0 > l1(E_hi) uniformly over the E_y ball, with

      E_lo = 431106009243583679/10¹⁸,  E_hi = 107776502311038971/(25·10¹⁶),  E_hi − E_lo = 5.72·10⁻¹³.

**Proposition L (COMPUTER-ASSISTED CERTIFIED).** For every E_y ∈ [2/5, 23/50]
the first Lyapunov coefficient l1(E_y, ·) has exactly one zero E_B(E_y) in N;
E_B(E_y) ∈ [E_lo, E_hi]; l1 > 0 below it and l1 < 0 above it; the zero is
transversal (dl1/dE_z ≤ −3.322); l2 < 0 on N; and the map
(κ, E_z) ↦ (Re λ, l1) is regular at the Bautin point (Jacobian determinant
(dRe λ/dκ)(dl1/dE_z) ≠ 0, since Re λ does not depend on E_z at fixed κ). The
dependence of E_B on E_y is below 5.72·10⁻¹³ over the whole E_y range.

At E_B: dl1/dE_z = −3.322514148 ± 3.4·10⁻¹⁰, l2 = −1.00967494 ± 5.4·10⁻⁹,
dRe λ/dκ = 0.075818752803948 ± 3.6·10⁻¹⁶, ω = 0.39223227027637 ± 2.2·10⁻¹⁵.
*Relation to the earlier audit.* On the equal-width path E_y = E_z = E,
`../orbit-stability.md` and `../bautin.md` located one zero of l1 in
(0.431106008887, 0.431106009484), with −4 < dl1/dE < −3 and −2 < l2 < −1
along that path (gain e). Proposition L holds for every E_y in the box with
E_z free; on the equal-width path every zero of l1 with E ∈ N lies in
[E_lo, E_hi], inside the earlier bracket. The crossing rates agree:
dRe λ/de = t·dRe λ/dκ with t = tanh(1/E_B) ≈ 0.980855, giving
≈ 0.0743672, the corrected value of `../bautin.md`.

These are exactly the hypotheses of the Bautin theorem (Kuznetsov 2004,
Theorem 8.2, with a center-manifold reduction), whose conclusion is local and
non-quantitative. Nothing below uses that theorem; Theorem BA (Section 9)
gives an explicit parameter box and a global count in phase space.

## 3a. Proposition G: the Bautin condition in closed form and its mechanism

On the Hopf surface the linear part does not see the gate width E_z, and
E_z enters the nonlinear terms at p only through the first two derivatives
of the z-gate. This makes l1 an explicit polynomial in two numbers and
explains why its sign changes exactly once.

**Reduction (PROVED).** Write g(z) = tanh(z/E_z), u = 1/E_z and
T(y) = tanh(y/E_y). At p, f₂(p) = 0, so Df₃(p) = e·g(1)·Df₂(p) − e_z =
κ·Df₂(p) − e_z: at fixed κ the equilibrium, A = Df(p), ω and the
eigenvectors depend on E_y only (Lemma H-κ). The second and third
derivatives of f₃ at p are

    D²f₃ = κ D²f₂ + a·(e_z ⊗ Df₂ + Df₂ ⊗ e_z),
    D³f₃ = κ D³f₂ + a·3 Sym(e_z ⊗ D²f₂) + b·3 Sym(e_z ⊗ e_z ⊗ Df₂),

with the gate derivatives

    a = e·g′(1) = κ_H·2u/sinh(2u),    b = e·g″(1) = −2κ_H·u²sech²(u)

(the terms with g‴ and g″·f₂ vanish since f₂(p) = 0). So the bilinear form
is B₀ + aB₁ and the trilinear form C₀ + aC_a + bC_b, with B₀, B₁, C₀, C_a,
C_b independent of E_z. The invariant formula for the first Lyapunov
coefficient (Kuznetsov 2004, §3.5, (3.20)),

    l1 = Re[⟨p, C(q, q, q̄)⟩ − 2⟨p, B(q, A⁻¹B(q, q̄))⟩ + ⟨p, B(q̄, (2iω − A)⁻¹B(q, q))⟩]/(2ω),

Aq = iωq, Aᵀp = −iωp, ⟨q, q⟩ = ⟨p, q⟩ = 1, is affine in C and quadratic in
B. Hence, for every E_y > 0 and E_z > 0,

    l1(E_y, E_z) = c₀(E_y) + c₁(E_y)·a + c₂(E_y)·a² + c₃(E_y)·b.

This l1 is the coefficient of `../bautin.py` and of Proposition L (same
normalization): at E = 43/100 the formula gives
l1 = 0.00367466184 ± 3.3·10⁻¹², the historical value 0.0036746618373835176.

**Proposition G.** (i) *Exact coefficients (PROVED by symbolic
computation, `l1_structure_sym.py`).* At the idealized data p_y = 8,
T′(p_y) = T″(p_y) = T‴(p_y) = 0 (then κ_H = 135/26, ω = √(2/13), and the
characteristic polynomial is (λ + 13/4)(λ² + 2/13)),

    l1 = (78√26/1498181485)·(1957236 − 958723·a + 80652·a² + 721215·b),

i.e. (c₀, c₁, c₂, c₃) ≈ (0.51958911735, −0.25451301598, 0.02141075552,
0.19146156379).

(ii) *Perturbation (COMPUTER-ASSISTED CERTIFIED, `l1_structure.py`).* E_y
enters only through p_y and T′, T″, T‴ at p_y. For every E_y ∈ (0, 23/50]:
p_y ∈ [8, 8 + 3.2·10⁻¹⁵], |T′| ≤ 6.9·10⁻¹⁵, |T″| ≤ 3.0·10⁻¹⁴, |T‴| ≤ 1.3·10⁻¹³
(sech²(8/E)·E⁻ᵏ is increasing in E on (0, 23/50]), and each c_i(E_y)
differs from its idealized value by less than 4.9·10⁻¹³.

(iii) *Global sign (COMPUTER-ASSISTED CERTIFIED).* For every
E_y ∈ (0, 23/50]: l1(E_y, E_z) > 0 for 0 < E_z < E_B(E_y) and
l1(E_y, E_z) < 0 for E_z > E_B(E_y), where E_B(E_y) ∈ (E_lo, E_hi) is the
only zero of l1(E_y, ·) on (0, ∞). The Hopf bifurcation of p is subcritical
for every gate width below the Bautin width and supercritical for every
gate width above it.

(iv) *Mechanism.* With a = b = 0 (a gate without slope and curvature at
the operating point) l1 = c₀ > 0: the bilinear couplings x·z of f₁ and x·y
of f₂, fed back through the gain, make the Hopf bifurcation subcritical.
The gate terms are stabilizing: c₁a + c₂a² < 0 for 0 < a < κ_H, and
c₃b < 0. At E_B the three contributions are

    c₀ = 0.519589117351 ± 7.0·10⁻¹³,   c₁a + c₂a² = −0.113877841917 ± 8.7·10⁻¹³,   c₃b = −0.40571127543 ± 6.2·10⁻¹²,

so the curvature of the z-gate at z = 1 carries about 78 % of the
cancellation. As E_z decreases the operating point moves into the
saturated part of the gate: a = κ_H·2u/sinh(2u) and |b| = 2κ_H u²sech²(u)
decrease (for u ≥ 6/5, i.e. E_z ≤ 5/6), l1 increases towards c₀ > 0.
The Bautin width is the unique width at which the saturation of the gate
at the equilibrium is weak enough for its slope and curvature to balance
the bilinear couplings.

(v) *The Bautin width of the limit E_y → 0⁺ and the E_y-dependence
(COMPUTER-ASSISTED CERTIFIED).* Let u* be the root near 2.3196 of

    1957236 − 958723·a + 80652·a² + 721215·b = 0,   a = (135/26)·2u/sinh(2u),   b = −(135/13)·u²sech²(u),

(the interval Newton operator encloses it; by (iii), which covers the
idealized data, it is the only positive root), and E_B* = 1/u*:

    E_B* = 0.43110600924392969877958459124938234377 ± 10⁻³⁸.

E_B* is the Bautin width of the idealized data, i.e. of the limit E_y → 0⁺
(a hard switch in y). For every E_y ∈ (0, 23/50],

    |E_B(E_y) − E_B*| ≤ sech²(8/E_y)·(A₀ + A₁/E_y + A₂/E_y² + A₃/E_y³),
    A₀ ≤ 7.7·10⁻¹²,  A₁ ≤ 0.1307,  A₂ ≤ 0.1651,  A₃ ≤ 0.05883,

so |E_B(E_y) − E_B*| ≤ 5.4·10⁻¹⁶ at E_y = 43/100 and ≤ 5.3·10⁻¹⁵ on the
whole range, about fifty times narrower than the bracket (E_lo, E_hi),
which contains [E_B* − 5.3·10⁻¹⁵, E_B* + 5.3·10⁻¹⁵]. The y-gate is saturated at
the equilibrium (p_y/E_y > 17), so its width enters the Bautin condition
only through terms of order e^(−16/E_y).

*Proof.* (i) `l1_structure_sym.py` evaluates the formula exactly in SymPy
with a, b as symbols; `l1_structure.py` checks that its Arb enclosures at
the idealized data (radius below 10⁻²⁰) contain the four algebraic numbers.
(ii) One Arb evaluation with balls for (p_y, T′, T″, T‴) covering all
E_y ∈ (0, 23/50]. (iii) Let u = 1/E_z. G1: c₃ > 0, c₂ > 0 and
c₁ + 2c₂κ_H ≤ −0.0321 < 0, so ∂l1/∂a = c₁ + 2c₂a < 0 for 0 < a < κ_H (and
a < κ_H since x/sinh(x) < 1). G2: (6/5)·tanh(6/5) > 1, hence u·tanh(u) > 1
and d(u²sech²u)/du = 2u·sech²u·(1 − u·tanh u) < 0 for u ≥ 6/5; with
da/du < 0 (x/sinh x is decreasing) this gives dl1/du =
(c₁ + 2c₂a)·a′(u) + c₃·b′(u) > 0: l1 is strictly decreasing in E_z on
(0, 5/6]. G3: l1 > 0 at E_lo and l1 < 0 at E_hi (enclosures
[1.04·10⁻¹², 1.16·10⁻¹²] and [−8.6·10⁻¹³, −7.4·10⁻¹³], by the mean value form
in the data around the idealized point, the derivatives by dual numbers);
both lie in (0, 5/6]. G4: l1 < 0 on u ∈ (0, 6/5] (E_z ≥ 5/6), with
sup l1 ≤ −0.2245, by 120 interval pieces (a, b bounded by monotonicity of
x/sinh(x) and of u²sech²(u) below 119/100, where u·tanh(u) < 1, directly on
[119/100, 6/5], and by u²sech²(u) ≤ u² near u = 0). (iv) Enclosures at
u ∈ [1/E_hi, 1/E_lo]. (v) Let U* = [u* − 10⁻¹¹, u* + 10⁻¹¹]. The idealized
l1 increases in u on U* with slope at least m = 0.6174971. With
d = (p_y, T′, T″, T‴) and d₀ = (8, 0, 0, 0), the mean value form gives
|l1(d, u) − l1(d₀, u)| ≤ Σ_j D_j|d_j − d₀_j|, D_j the suprema of |∂l1/∂d_j|
over the data box and U* (dual numbers), and |p_y − 8| ≤ 2 sech²(8/E_y)
(p_y ≥ 8 and 1 − tanh v ≤ sech² v), |T′| ≤ sech²(8/E_y)/E_y,
|T″| ≤ 2 sech²(8/E_y)/E_y², |T‴| ≤ 4 sech²(8/E_y)/E_y³. So l1(d, ·) has
the sign of u − u* outside [u* − M/m, u* + M/m], M = Σ_j D_j|d_j − d₀_j|,
and M/m < 10⁻¹¹ on the whole range; A_k = c_k D_k/(m·u*(u* − 10⁻¹¹)) with
c = (2, 1, 2, 4). ∎

*Remark (PROVED; why A₀ is so small).* In the coordinate Y = y/a₂₁,
a₂₁ = (10 − p_y)/2, the field becomes (f₁, f₂/a₂₁, f₃) of (x, a₂₁Y, z), and
its 3-jet at p on the Hopf surface depends on (a₂₂, a₂₁T″, a₂₁²T‴, a/κ_H,
b/κ_H) only: each y-slot produces a factor a₂₁, which cancels against the
factor 1/a₂₁ of the Y-equation or against κ_H, a and b, which are
proportional to 1/a₂₁ at fixed a₂₂ (κ_H·a₂₁ is a function of a₂₂, and a/κ_H,
b/κ_H depend on u only). Under a linear change of coordinates the
invariant formula with renormalized eigenvectors changes l1 by a positive
factor, so the zero set of l1 does not depend on p_y when T″ = T‴ = 0: at
the idealized data ∂l1/∂p_y = ρ·l1 with ρ ∈ 0.20785610 ± 3.8·10⁻¹⁰ at both
E_z = 43/100 and E_z = 1/2 (dual numbers), which vanishes at the Bautin
width.

![l1 against E_z and its three contributions](fig_bautin_mechanism.png)

*Figure (illustration of the certified closed form; `figures_b.py`).* Left:
l1 on the Hopf surface against E_z (logarithmic) and its contributions
c₀, c₁a + c₂a² and c₃b at the idealized y-gate data. As E_z → 0 the gate
saturates (a, b → 0) and l1 → c₀ > 0; as E_z → ∞ the gate is linear
(a → κ_H, b → 0) and l1 → c₀ + c₁κ_H + c₂κ_H² < 0. The single sign change
at E_B* is produced mainly by the negative curvature term c₃b. Right: l1
near the Bautin width, with E_z = 43/100 and the range N of the Bautin box.
For every E_y ∈ (0, 23/50] the system's l1 differs from the plotted closed
form by less than 2.7·10⁻¹² (sum of the coefficient perturbations of (ii)
times the suprema |a| ≤ κ_H and |b| ≤ 8κ_H/e²).

**Corollary G (the Hopf surface over E_y ∈ (0, 23/50]; hypotheses
COMPUTER-ASSISTED CERTIFIED, conclusion by the local theorems).** The Hopf
surface κ = κ_H(E_y) does not depend on E_z. For every E_y ∈ (0, 23/50]
and E_z > 0 the Hopf point has ω > 0, crossing rate > 0 and third
eigenvalue < 0 (G0), and:

* for E_z ≠ E_B(E_y) it is a nondegenerate Hopf point, subcritical for
  E_z < E_B(E_y) and supercritical for E_z > E_B(E_y) (G (iii));
* for E_z = E_B(E_y) it is a nondegenerate Bautin point: l1 = 0,
  dl1/dE_z ≤ −3.3225141, l2 ≤ −1.0096749 (`bautin_curve.py`: the recursion
  of `bautin_locate.py`, unchanged, with the y-gate entered through its
  Taylor coefficients at p_y to order 5 as balls valid for every
  E_y ∈ (0, 23/50], |T⁽ⁿ⁾(p_y)|/n! ≤ 2.4·10⁻¹⁴, evaluated on
  E_z ∈ [E_lo, E_hi]; on [2/5, 23/50] every enclosure overlaps that of
  `bautin_locate.json`).

So the local bifurcation diagram near every point of the Hopf surface over
(0, 23/50] × (0, ∞) is that of the Hopf theorem or of the Bautin theorem
(Kuznetsov 2004, §3.4 with the center manifold reduction of Chapter 5, and
Theorem 8.2): a unique small cycle,
unstable below E_B and stable above, and near the Bautin curve a fold of
cycles on the subcritical side, tangent to the Hopf surface. These
theorems are local and give no sizes; Theorem BA is the quantitative
statement on BA.

So the location in Proposition L is confirmed by a second method that
shares the equations but not the computation (the normal-form recursion of
`../bautin.py` against the invariant formula; the enclosures overlap at the
three check points of `bautin_locate.json`), and the sign statement extends
from N to all E_z > 0 and from [2/5, 23/50] to (0, 23/50] in E_y. At E_B, dl1/dE_z ∈
−3.3225141482 ± 3.5·10⁻¹¹ (Proposition L: −3.322514148 ± 3.4·10⁻¹⁰).

## 4. The symmetric half-period chart (PROVED)

**Construction.** For ρ > 0, s = ρ², write a pair of points on the plane
x = 1/2 as

    W₊ = p + ρ(0, −1, γ) + s(0, β_y, β_z)  (on R),
    W₋ = p − ρ(0, −1, γ) + s(0, β_y, β_z)  (on R′ = {x = 1/2, y > p_y, z < 1}).

Every pair of points of the plane with y(W₊) < y(W₋) has exactly one such
representation (ρ = (y(W₋) − y(W₊))/2, then γ, β_y, β_z are read off). Ask
for flight times T₁ = T̄ + ρΔT from W₊ to W₋ and T₂ = T̄ − ρΔT from W₋ back
to W₊. With the two orbit pieces u₁, u₂ written as u₁,₂ = p ± ρa + sb and
time rescaled to τ ∈ [0, 1],

    a′ = T̄·f_a + s·ΔT·f_b,   b′ = T̄·f_b + ΔT·f_a,
    f_a = (f(u₁) − f(u₂))/(2ρ),   f_b = (f(u₁) + f(u₂))/(2s).

The gate functions tanh(z/E_z), tanh(y/E_y) are carried as states V, W with
polynomial equations (`capd/schart.cpp`), so f is polynomial in the extended
state, and f_a, f_b are computed by the exact product rule

    (PQ)_a = P₀Q_a + Q₀P_a + s(P_aQ_b + P_bQ_a),
    (PQ)_b = P₀Q_b + Q₀P_b + P_aQ_a + sP_bQ_b,

in which only s = ρ² appears. The initial values are a(0) = (0, −1, γ),
b(0) = (0, β_y, β_z) (the gate states enter through a first phase along the
straight segments from p, with no special function), and the six closing
conditions u₁(1) = W₋, u₂(1) = W₊ read

    R(y; s, E) = (a(1) + a(0), b(1) − b(0)) = 0,   y = (γ, β_y, β_z, T̄, ΔT, κ).

**Lemma S.** (i) R is real-analytic in (y, s, E_y, E_z), including s = 0 and
s < 0. (ii) For s = ρ² > 0, R(y; s, E) = 0 with T₁, T₂ > 0 holds if and only
if W₊ lies on a periodic orbit of gain κ through W₋ with these flight times.
(iii) At s = 0 every zero has κ = κ_H(E_y) and T̄ = π/ω (mod 2π/ω).

*Proof.* (i) The vector field is polynomial in the extended state, f_a and
f_b are polynomials in (a, b, s) by the product rule, and the flow of an
analytic field is analytic in initial data, parameters and time. (ii) The
substitution u₁,₂ = p ± ρa + sb is invertible for ρ ≠ 0 and turns the two
rescaled flows into the displayed system; the closing conditions are
equivalent to u₁(1) = W₋, u₂(1) = W₊. (iii) At s = 0, a′ = T̄·Df(p)a, so
e^{T̄A}a(0) = −a(0) with A = Df(p). The eigenvalues of A are α ± iω and
λ₃ < 0; e^{T̄λ₃} > 0 ≠ −1, so a(0) lies in the real plane of the complex pair,
on which e^{T̄A} acts as e^{T̄α} times a rotation by ωT̄; the eigenvalue −1
forces α = 0 and ωT̄ ≡ π. By Lemma H-κ, Re λ = 0 only at κ = κ_H(E_y). (The
gate states stay on the invariant graph V = tanh(z/E_z), W = tanh(y/E_y), to
which the initial data are tangent, so A is the linearization of the
original field.) ∎

Under ρ ↦ −ρ the roles of W₊ and W₋ and of T₁, T₂ are exchanged and the
orbit is the same: the parametrization by s is single-valued, and every
unknown, the gain K(s; E) := κ(s) in particular, is an analytic function of
the squared amplitude. This evenness, which the δ-chart does not have, is
what makes the Bautin point an ordinary fold (Section 2). For the Hopf
problem the corresponding statement is the classical form g(x, λ) = r(x², λ)x
of the reduced function (Golubitsky–Schaeffer 1985, Ch. VIII).

## 5. Certificates of the symmetric chart (method)

`schart.py` with the CAPD C² Lohner integrator (`capd/schart.cpp`, CAPD at a
pinned commit, order 20). A cell is S × E = [s₀, s₁] × [E₀, E₁] with E_y as a
ball over [2/5, 23/50].

1. *Parametric Krawczyk.* With centre y_c (float Newton), C ≈ R_y(y_c)⁻¹ and
   a box Y = y_c + [−r, r],

       K(Y) = y_c − [C·R(y_c; s_c, E_c) + (C·R_s)·[±h_s] + (C·R_E)·[±h_E]] + (I − C·R_y(Y × S × E))(Y − y_c),

   the bracket being the mean-value form of C·R over the cell intersected
   with its direct enclosure (the plain form loses the correlation of the
   six components and widened the gain enclosure from ±1.4·10⁻⁸ to
   ±5.7·10⁻⁶, `FAILED.md` B2). K(Y) ⊂ int Y gives, for every (s, E_y, E_z)
   in the cell, exactly one zero y(s, E) in Y, lying in K(Y), and regularity
   of R_y on Y.
2. *Implicit derivatives.* Over K(Y) × S × E: y_s = −R_y⁻¹R_s,
   y_E = −R_y⁻¹R_E, and

       K″ = −(R_y⁻¹(R_yy[y_s, y_s] + 2R_ys y_s + R_ss))_κ,
       K_sE = −(R_y⁻¹(R_yy[y_s, y_E] + R_ys y_E + R_yE y_s + R_sE))_κ.

3. *Crossing data.* δ₊ = ρ − sβ_y, c₊ = (γ + ρβ_z)/(1 − ρβ_y) (the δ-chart
   slope), return time 2T̄, and dδ₊/dρ = 1 − 2ρβ_y − 2ρ³(β_y)_s, over the cell
   (ρ = [0, √s₁] when s₀ = 0).
4. *Labels.* CONVEX: inf K″ > 0. INC: inf K′ > 0, with
   K′ = (K′(s_c) + K″·[±h_s] + K_sE·[±h_E]) ∩ (y_s)_κ. OPEN cells are halved.
5. *Joins.* At a common end s* of two cells of a column, a point Krawczyk box
   at s = s*, E over the column, must lie in both cell boxes Y; then the two
   cells carry the same zero curve.

Records are exact: uniqueness boxes Y are stored as the exact rational ends
of the boxes actually used (`bexact.exact`), result enclosures outward on a
dyadic grid (`bexact.outward`), so the assembly re-checks every inclusion in
rational arithmetic.

## 6. Lemma B: the count in s (PROVED)

**Lemma B.** Fix (E_y, E_z) and let the s-chart column over E_z tile
[0, S_TOP] with joined cells whose labels read CONVEX^b INC^c (b, c ≥ 1),
K(0) = κ_H. Let s_C be the right end of the CONVEX block.
(a) If K_s(0) < 0, K has exactly one critical point s_F ∈ (0, s_C), a
nondegenerate minimum (K″(s_F) > 0); K strictly decreases on [0, s_F] and
strictly increases on [s_F, S_TOP].
(b) If K_s(0) ≥ 0, K strictly increases on [0, S_TOP].

*Proof.* The joined cells carry one analytic curve. On [0, s_C] K″ > 0, so
K′ is strictly increasing there; K′ > 0 on [s_C, S_TOP] (INC). In case (a)
K′(0) < 0 < K′(s_C) gives exactly one zero in (0, s_C); in case (b) K′ > 0
on (0, s_C]. ∎

**One function K_s(0; ·) on N.** In each column the first s-cell carries one
zero curve y(s; E) for (s, E) in the cell. At every interior face E* of the
columns an E-join (`schart_run.py ejoins`) certifies a point Krawczyk box at
(s, E_z) = (0, E*) whose image lies in the first-cell boxes Y of both
columns; by uniqueness in each Y the two columns carry the same zero at
(0, E*). Since R_y is regular on every Y, the zeros at s = 0 form one
real-analytic curve E ↦ y(0; E) on N, and K_s(0; E) = (y_s)_κ(0; E) is one
real-analytic function on N. The same holds for s > 0: at a face E* the two
columns carry zero curves s ↦ y(s; E*) on [0, S_TOP] that agree at s = 0;
the set of s where they agree is closed, and open by the implicit function
theorem (R_y is regular on every cell box), so they agree on [0, S_TOP].
Hence the zeros of all columns form one real-analytic function y(s; E_y, E_z)
on [0, S_TOP] × BA.

**Sign of K_s(0).** K_sE(0; E) > 0 on {0} × N (first cell of every column,
which contains s = 0), so K_s(0; E_y, ·) is strictly increasing on N. The
point certificates of `bpoint.py` at s = 0 give K_s(0; a) < 0 < K_s(0; b) for
every E_y, with [a, b] = [E_lo − 10⁻⁹, E_hi + 10⁻⁹], and their point boxes
lie in the first-cell box of the column containing a, b (so they are the
zeros of the branch). Hence K_s(0; E_y, ·) has exactly one zero E_B^K(E_y) ∈
(a, b) in N, negative below and positive above.

**Identification E_B^K = E_B.** For s > 0 small the s-chart orbits are
periodic orbits near p with period near 2π/ω; by the uniqueness part of the
Hopf theorem they form the Hopf branch, on which κ − κ_H = −(ωl1/α′)ε² +
O(ε⁴) in the amplitude ε of the normal form, and s = c₀²ε²(1 + O(ε²)) with
c₀ > 0 (both are squared amplitudes of the same orbit). So
K_s(0; E) = −(ω/α′)·l1(E)/c₀(E)², and K_s(0; E) = 0 if and only if
l1(E) = 0: E_B^K = E_B (Proposition L). The two brackets come from unrelated
computations (closed-form normal form; validated shooting of the full
system) and are consistent: [E_lo, E_hi] ⊂ (a, b). The count below uses only
the sign of K_s(0), so it holds with E_B^K as stated, and the identification
names that surface as the zero set of l1.

## 7. Completeness: the δ-chart, the anchor and the identification (PROVED, with certified inclusions)

The s-chart shows that the branch has the shape of Lemma B; it does not
show that every cycle lies on it. Completeness comes from the δ-chart of the
width boxes, used without second-order labels (`bchart.py`): for each cell
[d₀, d₁] of [0, D_TOP], D_TOP = 0.0821411248721 (chart extension 3/100,
`FAILED.md` B18), steps 1–3 of
`../widths/wchart.py` (c-range from the zone P− cone or the order fences,
validated first-return window, parametric Krawczyk in U = (c, T, κ)), with
statuses EXCLUDED (no return), OUTSIDE (gain enclosure misses the slab),
UNIQUE. U₀ contains the c-window, the return-time window and the slab, so
every cycle with gain in the slab crossing R at a δ in the cell has its data
in U₀. Along the Krawczyk iteration every zero in U₀ stays in the current box
(`../widths/wchart.py`, `krawczyk_cell`), and the final box U satisfies
K(U) ⊂ int U: for every δ in the cell exactly one zero z_D(δ) lies in U.

Let δ_link be the left end of the first cell from which every cell is
OUTSIDE or EXCLUDED. The assembly checks, on the exact records:

* (I1) every cell left of δ_link is UNIQUE or OUTSIDE, with K(U) ⊂ int U and
  both end enclosures in U;
* (I2) at the common end of two consecutive such cells, the end enclosure
  of one cell lies in U₀ or in the final box U of the other (a zero in U₀
  stays in U, and the zero in U is unique, so the two zero curves agree
  there; of the 67 joins, 46 hold in U₀ of the right cell, 19 in U of the
  right cell and 2 in U of the left cell);
* (I3) anchor: the first s-cell's enclosures of (c₊, 2T̄, κ) lie in U₀ of the
  first δ-cell [0, 10⁻⁵], in every column;
* (I4) δ₊(S_TOP) ≥ √S_TOP − S_TOP·sup β_y ≥ δ_link in every column;
* (I5) dδ₊/dρ > 0, c₊ > 0 and T̄ > ρ|ΔT| on every s-cell.

**Lemma I.** Fix (E_y, E_z) ∈ BA. Under (I1)–(I5), δ₊ maps [0, s_L] increasingly
onto [0, δ_link], and for every s ∈ (0, s_L] the s-chart zero at s and the
δ-chart zero at δ₊(s) coincide; in particular K(s) = h(δ₊(s)). The map
s ↦ (orbit through W₊(s)) is a bijection from {s ∈ (0, S_TOP] : K(s) = κ} onto
the set of nonconstant periodic orbits of gain κ, for every κ in the slab.

*Proof.* By (I5), δ₊ is continuous and strictly increasing with δ₊(0) = 0;
with (I4) there is a unique s_L ≤ S_TOP with δ₊(s_L) = δ_link. By (I1)–(I2) the
δ-zeros form one continuous curve z(δ) on [0, δ_link], with z(δ) ∈ int U of
each cell containing δ. For s > 0 the s-zero gives a periodic orbit through
W₊(s) ∈ R (Lemma S(ii), (I5)), hence a zero of the δ-chart residual at
δ₊(s) with data ζ(s) = (c₊, 2T̄, κ)(s). Let A = {s ∈ (0, s_L] : ζ(s) = z(δ₊(s))}.
A is closed (both sides continuous). A is open: if s₀ ∈ A, then
ζ(s₀) ∈ int U of the cell(s) containing δ₊(s₀); for s near s₀, ζ(s) stays
in that interior, so by uniqueness in U it equals z(δ₊(s)). A contains
(0, s*] for some s* > 0 by (I3): there ζ(s) ∈ U₀ of the first δ-cell, hence
in its U, hence equals z(δ₊(s)). So A = (0, s_L].
Bijection: injective because distinct s give distinct crossings δ₊(s) on R
and an orbit crosses R once. Surjective: a cycle of gain κ in the slab
crosses R at some δ; δ ∉ (−∞, 0] and the global pieces (Section 8) put δ in
[0, D_TOP]; cells from δ_link on exclude it; so δ ∈ (0, δ_link), δ = δ₊(s)
with s ∈ (0, s_L), and its data lie in U₀ of the cell, hence equal
z(δ) = ζ(s); so K(s) = κ. Conversely, for s ∈ [s_L, S_TOP] the crossing is at
δ₊(s) ≥ δ_link, where no cycle of gain in the slab exists, so K(s) ∉ slab. ∎

The primitive period of the orbit through W₊(s) is 2T̄(s): it equals the
δ-chart return time, which lies in the first-return window.

## 8. Global pieces and stability

Ray coverage as in `../widths/WIDTHS.md` §4, recomputed over BA with the slab
above: y < Y_L outside K; exterior strips on [Y_L, Y_B] all EXCLUDED;
physical cells on [Y_B, Y_STAR_W], Y_STAR_W = 7.917858875128, holding no
cycle with gain in the slab; the zone P− cone on two κ sub-slabs for the
c-ranges; the δ-chart on [0, D_TOP]. The exact assembly (`bassemble.py`,
section G) repeats the checks of `../widths/wassemble.py` sections 0–2.

**Stability.** By Lemma I, h′(δ₊(s))·δ₊′(s) = K′(s) with δ₊′ > 0, so
sign h′ = sign K′ along the branch. On every UNIQUE δ-cell det B̃ > 0, and
`bfloquet.py` certifies tr DP > 0 and det DP < 1 in the blow-up chart of the
δ-chart. For δ > 0 the map q = p + δξ is an affine change of coordinates;
it carries the section {x = 1/2} to {ξ₁ = 0} and the flow at fixed
(κ, δ, E) to the flow of the blown-up field, so the first return to
{ξ₁ = 0} is conjugate to the physical first return, and the transverse
2 × 2 block of its derivative has the same trace and determinant. The
variational equation is integrated (`../widths/rr4.py`, `first_return4`,
order 12) from the set {(0, −1, c) : c ∈ K_out[0]} × slab × [d₀, d₁] × BA,
where K_out[0] is the Krawczyk image of the crossing slope over the leaf,
which holds the crossing of every cycle of the leaf with gain in the slab;
for the leaf [0, 10⁻⁵] the chart with the δ-ball [0, 10⁻⁵] is used (it is
analytic at δ = 0). On all 67 UNIQUE leaves one piece suffices:
tr DP ≥ 0.6315 and det DP ≤ 0.2806 (exact outward ends in
`box_BA/floquet_b.json`). The physical-box routine of
`../widths/wfloquet.py` fails for δ < 0.0103 (`FAILED.md` B22). As in
`../hopf/CHAIN.md` §6:
K′ < 0 gives det(DP − I) < 0, a hyperbolic saddle (0 < μ_s < 1 < μ_u);
K′ > 0 gives det(DP − I) > 0 and, with det DP < 1, both multipliers in (0, 1),
a hyperbolic attracting cycle; K′ = 0 (the fold) gives one multiplier 1 and
the other in (0, 1).

## 9. Jets at the Bautin point and the scaling laws

`bpoint.py` certifies, with point Krawczyk boxes at s = 0 and C² data
(`box_BA/bpoint.json`):

    K_s(0; a) ∈ [−3.2937·10⁻⁸, −2.5226·10⁻⁸],   K_s(0; b) ∈ [2.5412·10⁻⁸, 3.2745·10⁻⁸],

and, over s = 0, E_z ∈ [a, b] ∋ E_B, E_y ∈ [2/5, 23/50]:

    K_ss(0; E_B) ∈ [29.8840050995, 29.8866193295],
    K_sE(0; E_B) ∈ [29.0718313157, 29.0719524622].

**Theorem L (PROVED; constants COMPUTER-ASSISTED CERTIFIED).** For each
E_y ∈ [2/5, 23/50], as E_z ↑ E_B(E_y):

    (κ_H − κ_F)/(E_B − E_z)² → C_sep = K_sE²/(2K_ss) ∈ [14.1396282315, 14.1409831048],
    s_F/(E_B − E_z) → C_amp = K_sE/K_ss ∈ [0.972737361676, 0.972826515325],
    δ_F/(E_B − E_z)^{1/2} → C_amp^{1/2} ∈ [0.986274, 0.986320],

and e_H − e_F = (κ_H − κ_F)/tanh(1/E_z).

*Proof.* K is analytic near (0, E_B) (Lemma S, Krawczyk regularity),
K(0; E) ≡ κ_H, K_s(0; E_B) = 0, K_ss(0; E_B) > 0. The implicit function
theorem for K_s = 0 gives s_F(E) of class C¹ with s_F(E_B) = 0 and
s_F′(E_B) = −K_sE/K_ss. With g(E) = K(s_F(E); E) − κ_H: g(E_B) = 0,
g′(E) = K_E(s_F(E); E) (K_s = 0 at s_F), g′(E_B) = K_E(0; E_B) = 0, and
g″(E_B) = K_sE·s_F′(E_B) + K_EE(0; E_B) = −K_sE²/K_ss, since K_EE(0; ·) ≡ 0.
δ_F = δ₊(s_F) = s_F^{1/2}(1 + O(s_F^{1/2})). The enclosures are those of the
jets above over the interval [a, b] that contains E_B. ∎

**Uniform bounds (PROVED from the cell data).** Let m ≤ K″ ≤ M on the CONVEX
blocks and q₁ ≤ K_sE(0; ·) ≤ q₂ on N (Section 10). Then for every
(E_y, E_z) ∈ BA:

    q₁|E_z − E_B| ≤ |K_s(0; E)| ≤ q₂|E_z − E_B|,
    K(s; E) − κ_H − K_s(0; E)s ∈ [m, M]·s²/2   for s ∈ [0, s_C(E)],

and below the Bautin surface

    s_F ∈ [|K_s(0)|/M, |K_s(0)|/m],   κ_H − κ_F ∈ [K_s(0)²/(2M), K_s(0)²/(2m)]
        ⊂ [q₁²/(2M), q₂²/(2m)]·(E_B − E_z)².

*Proof.* Mean value theorem in E for K_s(0; ·) (zero at E_B); Taylor's
formula with integral remainder in s; K_s(s_F) = 0 = K_s(0) + ∫₀^{s_F}K″ gives
the bounds on s_F, and κ_H − κ_F = −∫₀^{s_F}K_s with −K_s(s) between
max(0, |K_s(0)| − Ms) and |K_s(0)| − ms gives the separation. ∎

The middle line is the certified quadratic normal form of the unfolding in
the original system, with an explicit remainder and validity domain: it
replaces the truncated normal form ṙ = r(μ + ωl1r² + ωl2r⁴).

**Proposition N (PROVED; consistency COMPUTER-ASSISTED CERTIFIED).** With
c = K_sE(0; E_B)/(−dl1/dE_z),

    K_ss(0; E_B) = −2·l2·c²·(dRe λ/dκ)/ω,   K_sE²/(2K_ss) = (ω/α′)(dl1/dE_z)²/(4|l2|).

*Proof.* Along the Hopf branch, with the amplitude ε of the normal form,
κ − κ_H = −(ωl1/α′)ε² − (ωl2/α′)ε⁴ + O(ε⁶) when l1 = 0 (Kuznetsov 2004,
§§3.5 and 8.3; Hassard–Kazarinoff–Wan 1981, Ch. 1), and s = c₀²ε² + O(ε⁴)
with c₀ > 0 (both are squared amplitudes of the same orbit, even in the
phase). Hence K_s(0; E) = −(ω/α′)l1(E)/c₀², K_sE(0; E_B) = −(ω/α′)(dl1/dE)/c₀²,
K_ss(0; E_B) = −2(ω/α′)l2/c₀⁴; eliminating c₀ gives the identity. Both sides
are invariant under rescaling of the eigenvectors. ∎

With the closed-form l1′, l2, α′, ω of `bautin_locate.py` over E_z ∈ [a, b]:
the right side is [29.8851053714, 29.8855191172], the left side (s-chart)
[29.8840050995, 29.8866193295]; they overlap, with relative difference
below 5.1·10⁻⁵, and (ω/α′)l1′²/(4|l2|) ∈ [14.1402667909, 14.1403445155]
⊂ C_sep. The identity distinguishes the convention l = Re c/ω from l = Re c
(a factor ω ≈ 0.392) and fixes the sign of l2: it is an independent
validation of the normalization of both Lyapunov coefficients by validated
shooting of the full nonlinear system. The normal-form fold prediction is not
used anywhere in the proofs.

## 10. Theorem BA (COMPUTER-ASSISTED CERTIFIED)

Constants (exact rational ends in `box_BA/assembly.json`, quoted outward):

    m ≤ K″ ≤ M on the CONVEX blocks of all columns:   [m, M]   = [19.73077678, 40.02743722],
    q₁ ≤ K_sE(0; E) ≤ q₂ on {0} × BA:                 [q₁, q₂] = [28.46524494, 29.67801202],
    k₁ ≤ K_sE ≤ k₂ on the CONVEX blocks:               [k₁, k₂] = [28.44039493, 29.67801202].

**Theorem BA.** Let (E_y, E_z) ∈ BA = [2/5, 23/50] × [431041/10⁶, 4312/10⁴],
κ = e·tanh(1/E_z) ∈ [K_LO, K_TOP] = [51923059/10⁷, 1622597/312500], and let
E_B = E_B(E_y) ∈ [E_lo, E_hi] be the zero of l1 (Proposition L). In the
closed nonnegative octant:

1. *Equilibrium.* p is the only equilibrium. It is a hyperbolic sink for
   κ < κ_H(E_y); at κ = κ_H its linearization has the eigenvalues ±iω and
   λ₃ ≤ −13/4; for κ > κ_H it has a two-dimensional unstable manifold.
2. *Below the Bautin surface* (E_z < E_B). There is a fold gain
   κ_F(E_y, E_z) ∈ (K_LO, κ_H) such that the nonconstant periodic orbits
   are: none for K_LO ≤ κ < κ_F; exactly one for κ = κ_F, with Floquet
   multipliers 1 and μ ∈ (0, 1); exactly two for κ_F < κ < κ_H, a hyperbolic
   saddle cycle (0 < μ_s < 1 < μ_u) and a hyperbolic attracting cycle (both
   multipliers in (0, 1)); exactly one for κ_H ≤ κ ≤ K_TOP, hyperbolic and
   attracting.
3. *At and above the Bautin surface* (E_z ≥ E_B). The nonconstant periodic
   orbits are: none for K_LO ≤ κ ≤ κ_H; exactly one for κ_H < κ ≤ K_TOP,
   hyperbolic and attracting. There is no fold and no saddle cycle.
4. *One branch and its unfolding.* All these orbits lie on one branch
   Γ(s; E), s ∈ (0, S_TOP], S_TOP = 7/10⁴: Γ(s; E) passes through
   W₊(s) ∈ R and W₋(s) ∈ R′ (Section 4), y(W₋) − y(W₊) = 2√s, crosses R
   once and has primitive period 2T̄(s; E). Its gain K(s; E) is real-analytic on
   [0, S_TOP] × BA, K(0; E) = κ_H(E_y), and for s ∈ [0, s_C(E)]

       K(s; E) − κ_H(E_y) − K_s(0; E)·s ∈ [m, M]·s²/2,
       K_s(0; E) = q·(E_z − E_B) for some q ∈ [q₁, q₂],

   while K′ > 0 on [s_C(E), S_TOP]; s_C(E) ≥ 8.000·10⁻⁶ is the end of the
   CONVEX block of the column of E_z.
5. *Fold surface and scaling laws.* For E_z < E_B the fold amplitude s_F
   and κ_F = K(s_F; E) are real-analytic in (E_y, E_z), and

       s_F           ∈ [0.7111433289, 1.504148181]·(E_B − E_z),
       κ_H − κ_F     ∈ [10.12143452, 22.32006390]·(E_B − E_z)²,
       ∂κ_F/∂E_z     ∈ [20.22519713, 44.64012779]·(E_B − E_z),
       e_H − e_F = (κ_H − κ_F)/tanh(1/E_z) ∈ [10.3188544064, 22.7561727316]·(E_B − E_z)².

   As E_z ↑ E_B the ratios tend to the limits of Theorem L
   (C_amp ∈ [0.972737361676, 0.972826515325], C_sep ∈ [14.1396282315,
   14.1409831048]). The fold surface meets the Hopf surface κ = κ_H exactly
   along the Bautin curve E_z = E_B(E_y), with quadratic contact.
6. *The degenerate Hopf point.* At E_z = E_B(E_y), for
   κ_H < κ ≤ κ_H + m·s_C²/2 (s_C the CONVEX end of the column containing
   [E_lo, E_hi], s_C ≥ 1.400·10⁻⁵), the attracting cycle has

       s ∈ [(2(κ − κ_H)/M)^{1/2}, (2(κ − κ_H)/m)^{1/2}]:

   its amplitude √s grows like (κ − κ_H)^{1/4}, while on either side of the
   Bautin curve the cycle born at κ_H has s ∼ (κ − κ_H)/|K_s(0; E)|.
7. *Columns.* For the s-chart columns below the Bautin bracket, uniformly
   over E_y ∈ [2/5, 23/50] and E_z in the column (outward):

    | E_z column | κ_F | κ_H − κ_F | e_F | e_H − e_F |
    |---|---|---|---|---|
    | [431041/10⁶, 431050/10⁶] | [5.192307600363, 5.192307648433] | [4.387·10⁻⁸, 9.195·10⁻⁸] | [5.29358426481, 5.29359425605] | [4.473·10⁻⁸, 9.374·10⁻⁸] |
    | [431050/10⁶, 431060/10⁶] | [5.192307622366, 5.192307662906] | [2.940·10⁻⁸, 6.995·10⁻⁸] | [5.29359418898, 5.29360527546] | [2.997·10⁻⁸, 7.131·10⁻⁸] |
    | [431060/10⁶, 431070/10⁶] | [5.192307645161, 5.192307674501] | [1.780·10⁻⁸, 4.715·10⁻⁸] | [5.29360523074, 5.29361629487] | [1.815·10⁻⁸, 4.807·10⁻⁸] |
    | [431070/10⁶, 431080/10⁶] | [5.192307663423, 5.192307683271] | [9.036·10⁻⁹, 2.889·10⁻⁸] | [5.29361625015, 5.29362731427] | [9.213·10⁻⁹, 2.945·10⁻⁸] |
    | [431080/10⁶, 431090/10⁶] | [5.192307677236, 5.192307689216] | [3.092·10⁻⁹, 1.508·10⁻⁸] | [5.29362727701, 5.29363833368] | [3.152·10⁻⁹, 1.537·10⁻⁸] |
    | [431090/10⁶, 431100/10⁶] | [5.192307686596, 5.192307691943] | [3.656·10⁻¹⁰, 5.711·10⁻⁹] | [5.29363829642, 5.29364935309] | [3.727·10⁻¹⁰, 5.823·10⁻⁹] |

*Proof.* (1) is Lemma H-κ. By Lemma I the nonconstant periodic orbits with
gain κ in the slab correspond bijectively to the zeros of K(·; E) − κ on
(0, s_L); K is one real-analytic function of s on [0, S_TOP] in each column
(joins). By Lemma B and the sign of K_s(0; ·) (Section 6), K decreases on
[0, s_F] and increases on [s_F, S_TOP] if E_z < E_B, and increases on
[0, S_TOP] if E_z ≥ E_B (K′(0) = 0 < K′(s) for s > 0 at E_z = E_B). Gain
floor: on [0, s_C(E)], K(s; E) ≥ κ_H + K_s(0; E)s + m s²/2 ≥
κ_H − K_s(0; E)²/(2m) (Section 9), K increases on [s_C, S_TOP], and
|K_s(0; E)| ≤ q₂(E_B − E_z) when E_z < E_B, so

    K ≥ 135/26 − q₂²(E_hi − 431041/10⁶)²/(2m) ≥ 5.1923075979 > K_LO

on [0, S_TOP] × BA (exact check in `bassemble.py`; the cell enclosures of K,
about 6·10⁻⁶ wide, are not used). Hence κ_F > K_LO; K(s_L) is not in the
slab and K(s_L) > κ_F, hence K(s_L) > K_TOP. Counting the zeros on
(0, s_L) gives (2) and (3) (s = 0 is the equilibrium). Stability and
hyperbolicity: Section 8, with sign h′ = sign K′ and K′ ≠ 0 except at s_F.
(4): Lemma S and the joins; the bounds are those of Section 9, and
K_s(0; E) = K_sE(0; ξ)(E_z − E_B) by the mean value theorem. (5): s_F is a
nondegenerate critical point of an analytic function (K″ ≥ m > 0), so s_F
and κ_F are analytic by the implicit function theorem; the bounds on s_F and
κ_H − κ_F are those of Section 9; by the envelope theorem
∂κ_F/∂E_z = K_E(s_F; E) = ∫₀^{s_F} K_sE(s; E) ds, since K_E(0; E) = 0
(κ_H does not depend on E_z), and K_sE ∈ [k₁, k₂] on [0, s_F] ⊂ [0, s_C];
the bound in e uses tanh(1/E_z) over N (`union_U21_BA.json`); the limits are
Theorem L. (6): at E_B, K_s(0) = 0; if κ − κ_H ≤ m·s_C²/2 ≤ K(s_C) − κ_H the
zero s of K − κ lies in (0, s_C] (K increasing), and m·s²/2 ≤ κ − κ_H ≤
M·s²/2. (7): `bassemble.py` (per column, the bounds of Section 9 with
E_B − E_z ∈ [E_lo − E₁, E_hi − E₀] and the column's own m, M, intersected
with the cell bounds: κ_F above the minimum of the cell lower bounds of K and
below an upper bound of K(s_c; E) at a cell centre s_c, valid for every E of
the column) and `bunion.py` (in e). ∎

## 11. Corollary BA-U: the union with W-U21 (COMPUTER-ASSISTED CERTIFIED)

**Corollary BA-U.** Let U = U₂₁ ∪ BA = [2/5, 23/50] × [429/1000, 4312/10⁴].
For every (E_y, E_z) ∈ U, with the gain slab of its box (Corollary W-U21
for E_z ≤ 431041/10⁶, Theorem BA for E_z ≥ 431041/10⁶; on the common face
both apply and agree):

1. below the Bautin curve, E_z < E_B(E_y), the classification of Theorem
   BA (2) holds: bistability between the fold surface κ_F and the Hopf
   surface κ_H, with a saddle and an attracting cycle;
2. at and above the Bautin curve (only in BA) the classification of Theorem
   BA (3) holds: no fold and no saddle cycle;
3. the fold surface is one real-analytic function on
   {(E_y, E_z) ∈ U : E_z < E_B(E_y)}; on the face, for every E_y,
   κ_F(E_y, 431041/10⁶) ∈ [5.192307606099, 5.192307632572], the intersection of the
   face enclosures of B25 and of the first column of BA;
4. κ_H − κ_F ≥ 5.973·10⁻⁸ on U₂₁, κ_H − κ_F ∈ [10.12143452, 22.32006390]·(E_B − E_z)²
   on BA below the Bautin curve, and κ_F reaches κ_H exactly on the Bautin
   curve E_z = E_B(E_y), E_B ∈ [E_lo, E_hi].

*Proof.* `bunion.py` checks on the exact records that the union file of
W-U21 ends with B25 at the face E_z = 431041/10⁶ where BA begins, that the
E_y ranges and the gain slabs of B25 and BA coincide, and that the fold
enclosures of B25 and of the first BA column intersect on the face. Items
1, 2 and 4 are Corollary W-U21 and Theorem BA. Analyticity across the face:
R_y is regular at the s-chart zeros, so the zero curve of the first column
extends analytically to a neighbourhood of the face (implicit function
theorem), and the fold stays a nondegenerate minimum there; for E_z just
below the face the continued orbit at the fold is a periodic orbit with gain
in the slab of B25, hence lies on the branch of the δ-chart of B25, on which
K(s) = h(δ₊(s)) near it (local uniqueness, as in Lemma I) and h has exactly
one critical point, the fold of B25. So the continued fold gain is κ_F on
both sides. ∎

## 11a. Theorem BA-G: global attractor and basins across the Bautin surface (COMPUTER-ASSISTED CERTIFIED)

The counts of Theorem BA determine the global dynamics. The standing facts
(F1) and (F2) of `../global-closure/THEORY.md` hold for **every** positive
choice of the parameters: (F1) is proved in `../global-dynamics.md` for the
general system with two independent widths ("all parameters are constant
and strictly positive"), and (F2) (`../section-count.md`) uses only (F1). They
give: the closed nonnegative octant Ω is forward invariant with a compact
absorbing box inside the open strip D = {0 < x < 1, 0 < y < 10, z > 0}, on
which the system is competitive (after conjugation by diag(1, −1, −1) all
off-diagonal Jacobian entries are ≤ 0); the global attractor 𝒜 (the union of
the bounded complete orbits) projects injectively under π(x, y, z) = (x, y);
every nonconstant periodic orbit meets each of the two rays of {x = 1/2}
from p exactly once, transversally, its projection is a Jordan curve around
π(p), distinct cycles are nested, and the transverse Floquet multipliers of
every cycle are distinct positive reals. Since each projected cycle meets the
vertical line through π(p) exactly twice and the open segment between the
crossings of the outer curve lies inside it, the inner of two nested cycles
has the smaller y-extent on x = 1/2; on the branch of Theorem BA (4) that
extent is 2√s, so the cycle with the larger s encloses the other.

**Theorem BA-G.** Let (E_y, E_z) ∈ BA, κ ∈ [K_LO, K_TOP], and write
C_s, C_a for the saddle and attracting cycles of Theorem BA, C_F for the
cycle at the fold and J_• = π(C_•).

1. *No cycle* (κ < κ_F if E_z < E_B; κ ≤ κ_H if E_z ≥ E_B). 𝒜 = {p}, and
   every orbit in Ω converges to p.
2. *Bistability* (E_z < E_B, κ_F < κ < κ_H). C_a encloses C_s, and the
   conclusions of Theorem G of `../global-closure/EXTERIOR.md` hold: 𝒜 is the
   closed disk of 𝒜 bounded by C_a, the union of p, C_s, C_a and the two
   branches of W^u(C_s) (orbits from C_s to p filling the open disk bounded by
   C_s minus p, orbits from C_s to C_a filling the open annulus); every
   forward orbit in Ω has ω-limit {p}, C_s or C_a; the basins B(p) and
   B(C_a) are open and disjoint, and in the open octant their complement is
   W^s(C_s), a two-dimensional injectively immersed C¹ manifold, which is
   their common boundary there. Within the attractor, B(p) ∩ 𝒜 is the open
   disk bounded by C_s; its extent along the section line x = 1/2 is
   2√s(C_s) < 2√s_F, and s_F lies in the interval of Theorem BA (5)
   proportional to E_B − E_z.
3. *One cycle on and above the Hopf surface* (κ_H < κ ≤ K_TOP for every
   E_z, and κ = κ_H for E_z < E_B). 𝒜 is the closed disk of 𝒜 bounded by
   C_a, the union of C_a and the two-dimensional unstable set W^u(p) of p
   (orbits from p to C_a filling the open disk); every forward orbit in Ω
   converges to C_a except those on the one-dimensional stable set W^s(p)
   (the stable manifold for κ > κ_H, the strong stable manifold for
   κ = κ_H), which converge to p; the basin B(C_a) = Ω ∖ W^s(p) is open and
   dense.
4. *At the fold* (E_z < E_B, κ = κ_F). Every forward orbit in Ω has
   ω-limit {p} or C_F.

At κ = κ_F only the limit sets are classified.

**Lemma P (local structure at p; PROVED from classical theorems).** In
item 3 there are a compact neighbourhood Q of p and a homeomorphism h of Q
onto {(u, v) ∈ R² × R : |u| ≤ 1, |v| ≤ 1}, h(p) = 0, that maps the orbit
segments in Q onto those of a flow u̇ = f(u), v̇ = −cv (c > 0), preserving
the direction of time, in which |u| is strictly increasing along every orbit
with u ≠ 0.

*Proof.* The eigenvalues of p are λ₃ < 0 and a pair μ ± iω′. For κ > κ_H,
μ > 0 (Theorem BA (1)): by the Hartman–Grobman theorem the flow is locally
topologically conjugate to its linearization (c = −λ₃), and in a basis in
which the planar part is [[μ, −ω′], [ω′, μ]], d|u|²/dt = 2μ|u|² > 0. For κ = κ_H
and E_z < E_B, μ = 0 and l1 > 0 (Propositions L and G): by the reduction
principle (Shoshitaishvili; Kuznetsov 2004, §5.1) the flow is locally
topologically equivalent to the product of its restriction to a center
manifold with v̇ = −v (c = 1), and on the center manifold, in Poincaré normal-form
coordinates, ṙ = ωl1r³ + O(r⁴) > 0 for 0 < r small (Kuznetsov 2004, §§3.5
and 5.4); take |u| = r and rescale. ∎

*Proof of Theorem BA-G.* (i) *Limit sets.* Orbits of Ω enter the absorbing box, hence D, in
finite time, and ω(q) ⊂ 𝒜 for q ∈ Ω. By the Poincaré–Bendixson theorem for
three-dimensional competitive systems (Hirsch 1988, 1990; Smith 1995, Thm.
3.4.1) a compact ω- or α-limit set in D without equilibria is a periodic
orbit. p is the only equilibrium (Theorem BA (1)). If p is asymptotically
stable, an ω-limit set containing p is {p}, and an α-limit set containing p
forces the orbit to be p (it visits arbitrarily small positively invariant
neighbourhoods of p at arbitrarily early times). p is asymptotically stable in
items 1, 2 and 4: it is a hyperbolic sink for κ < κ_H (Theorem BA (1)); at
κ = κ_H with E_z ≥ E_B it has the eigenvalues ±iω and λ₃ < 0, and on its
center manifold the normal form is ṙ = ωl1r³ + O(r⁴) with l1 < 0 for
E_z > E_B, and ṙ = ωl2r⁵ + O(r⁶) with l2 < 0 at E_z = E_B (Proposition L,
Corollary G; Kuznetsov 2004, §§3.4–3.5 and 8.3), so p is asymptotically
stable on the center manifold and, λ₃ being negative, in R³ (center manifold
reduction, Kuznetsov 2004, §5.1).

(ii) *Item 1.* There is no cycle (Theorem BA (2), (3)), so every ω-limit set
contains p and equals {p}; for q ∈ 𝒜 the compact set α(q) ⊂ 𝒜 contains no
cycle, hence contains p, hence q = p.

(iii) *Item 4.* By (i) an ω-limit set is {p} or a cycle, and C_F is the only
cycle (Theorem BA (2)).

(iv) *Item 2.* The proof of Theorem G (`../global-closure/EXTERIOR.md` §5,
steps (i)–(v)) uses exactly: (F1), (F2), the competitive Poincaré–Bendixson
theorem, the uniqueness of the equilibrium and its being a hyperbolic sink,
exactly two nonconstant periodic orbits C_s and C_a with C_s inside C_a,
multipliers 0 < μ_str < 1 < μ_weak for C_s and both transverse multipliers
of C_a in (0, 1). All of these hold here: Theorem BA (1), (2) and the
nesting remark above (C_a has s > s_F > s(C_s)). The extent of the inner
disk is that of J_s on x = 1/2, 2√s(C_s), and s(C_s) < s_F.

(v) *Item 3.* C_a, the only cycle (Theorem BA (2), (3)), has both
transverse multipliers in (0, 1), so the only points with α-limit C_a are
those of C_a. Let Q, h be as in Lemma P and write Q_ε = h⁻¹{|u| ≤ ε,
|v| ≤ ε}, D_ε = h⁻¹{v = 0, |u| ≤ ε}, S_ε = h⁻¹{u = 0, |v| ≤ ε}. W^s(p) and
W^u(p) denote the sets of points whose forward, resp. backward, orbit tends
to p; an orbit that stays in Q_ε for all t ≥ 0 lies in S_ε (if u ≠ 0, |u|
grows and the orbit leaves), and one that stays in Q_ε for all t ≤ 0 lies in
D_ε; so W^s(p) = ⋃_{t≥0} Φ_{−t}(S_1) is a curve through p and
W^u(p) = ⋃_{t≥0} Φ_t(D_1).
(a) *Near p the attractor is the disk D_1.* Points of D_1 have backward orbits
in D_1 tending to p (|u| decreases to 0 in reversed time) and bounded
forward orbits, so D_1 ⊂ 𝒜. π is injective on 𝒜, so by invariance of domain
π maps the open disk h⁻¹{v = 0, |u| < 1} onto an open neighbourhood V of
π(p); with U′ = π⁻¹(V) ∩ Q, injectivity gives 𝒜 ∩ U′ ⊂ D_1. Fix ε > 0 with
Q_ε ⊂ U′; then 𝒜 ∩ S_ε = {p}.
(b) *Limit sets that touch p.* Let L be ω(q) for some q ∈ Ω, or α(q) for
some q ∈ 𝒜, with p ∈ L ≠ {p}; L ⊂ 𝒜 is compact, connected and invariant.
L is not contained in Q_ε (an invariant set in Q_ε lies in
S_ε ∩ D_ε = {p}), so the orbit of q lies outside the compact set Q_ε at
times arbitrarily late (for ω), resp. early (for α), and it comes
arbitrarily close to p. Choose times t_k with Φ_{t_k}(q) → p, tending to +∞
(resp. −∞), such that the orbit is outside Q_ε at some time in
(t_{k−1}, t_k) (resp. before t_k), and let r_k < t_k be the last time
before t_k at which it is outside Q_ε; then r_k → +∞ (resp. −∞). On
[r_k, t_k] the orbit is in Q_ε and |u| increases, so |u(r_k)| ≤ |u(t_k)| → 0,
and a point of ∂Q_ε with |u| < ε has |v| = ε. A limit point of Φ_{r_k}(q)
is therefore a point of S_ε ∖ {p} in L ⊂ 𝒜, contradicting (a). So no such L
exists.
(c) Let q ∈ Ω. By (b) and (i), ω(q) = {p} (q ∈ W^s(p)) or ω(q) is a cycle,
i.e. C_a. Let q ∈ 𝒜. By (b) and (i), α(q) = {p} (q ∈ W^u(p)) or α(q) = C_a
and q ∈ C_a. Hence 𝒜 = W^u(p) ∪ C_a.
(d) For w ∈ W^u(p) the projected orbit is connected, disjoint from J_a
(injectivity) and has π(p), which lies inside J_a, in its closure, so
π(W^u(p)) ⊂ int J_a. It is open (invariance of domain on each of the
increasing topological disks Φ_t(D_1), whose union is W^u(p)) and relatively
closed in int J_a: a limit point of it in int J_a is π(w) with w ∈ 𝒜 ∖ C_a
(compactness of 𝒜), so w ∈ W^u(p) by (c). int J_a is connected, so
π(W^u(p)) = int J_a, π(𝒜) is the closed Jordan disk of J_a and 𝒜 is the
closed disk of 𝒜 bounded by C_a.
(e) By (c), B(C_a) = Ω ∖ W^s(p); it is open because C_a is hyperbolic and
attracting, and dense in Ω because W^s(p), a countable union of compact
arcs, has empty interior (Baire). ∎

Step (b) is the argument of the Butler–McGehee lemma (Freedman and Waltman
1984; Smith and Waltman 1995, Appendix A), carried out in the coordinates
of Lemma P so that it applies equally to the non-hyperbolic focus at
κ = κ_H.

So the Bautin surface is the boundary of bistability in the strongest sense
available here: on one side (E_z ≥ E_B) the system has, for every gain of
the slab, a single attracting invariant set that attracts every orbit of Ω
off a curve (p for κ ≤ κ_H, C_a for κ > κ_H); on the other side the window
κ_F < κ < κ_H of width ∈ [10.12143452, 22.32006390]·(E_B − E_z)² carries two
attractors, separated by the stable manifold of the saddle cycle, and inside
the attractor the basin of the equilibrium has extent below
2√s_F ≤ 2(1.504148181·(E_B − E_z))^{1/2} along the section line, so it shrinks
onto p at least as fast as (E_B − E_z)^{1/2}.

## 12. What is not proved

* **Gains outside the slab.** Over BA nothing is certified for
  κ < K_LO or κ > K_TOP; in particular the count for gains well above the
  Hopf surface (where the attracting cycle grows beyond the s-chart) is OPEN.
* **Widths outside U.** The cycle counts are certified on U only:
  E_z > 4312/10⁴, E_z < 429/1000 and E_y outside [2/5, 23/50] are not
  covered by Theorem BA or Corollary BA-U. The local, qualitative picture
  of the Hopf surface extends further: by Proposition G and Corollary G
  every Hopf point with E_y ∈ (0, 23/50], E_z > 0 is nondegenerate except
  on the Bautin curve, whose points are nondegenerate Bautin points; the
  sizes of the neighbourhoods in which the Hopf and Bautin theorems apply
  are not certified outside BA.
* **Basins at the fold.** Theorem BA-G classifies the attractor and the
  basins on BA × [K_LO, K_TOP] except on the fold surface κ = κ_F, where it
  gives only the limit sets (the attracting set of the semi-stable cycle
  C_F is not described). The geometry of W^s(C_s) outside the attractor
  (how far the separatrix extends in Ω) is not quantified.
* **Truncated normal form.** No remainder bound for the truncated normal form
  ṙ = r(μ + ωl1r² + ωl2r⁴) is derived (NOT EXECUTED). It is not needed: the
  certified quadratic model of K in s (Section 9) is the unfolding of the
  full system with an explicit remainder on an explicit domain, and Theorem L
  with Proposition N shows that the leading-order normal-form predictions of
  the fold separation and amplitude are asymptotically exact.
* **Sharpness of the uniform constants.** The enclosures of K″ on the s-cells
  are wide (Section 10), so the uniform bounds of Theorem BA (4) bracket the
  sharp limits of Theorem L only within a factor of 1.6; sharper
  uniform bounds would need third-derivative enclosures in s.
* **Formal verification.** The Lean development (`formal/`) checks the
  coverage, ordering and tag words of the ledgers, the rational bracket
  facts and the exact algebra of the idealized Hopf data
  (`HopfIdeal.lean`: characteristic polynomial, Hopf gain 135/26, crossing
  rate 169/2229) (KERNEL-VERIFIED, exact propositions only). The invariant
  formula and the sign certificates of Proposition G are not formalized. The validated
  integration, the Krawczyk tests, the sign tests and the analytical lemmas
  (Lemmas S, B, I, Theorem L, Proposition N) are not formalized.
* **Reproducibility.** The s-chart records depend on the C library's exp and
  log only through CAPD's step-size control: a different libm can change a
  record and make a replay reject it, but cannot produce a false
  acceptance, since every enclosure uses directed rounding and the field is
  polynomial in the extended state.

## 13. References

* M. Golubitsky, D. G. Schaeffer, *Singularities and Groups in Bifurcation
  Theory*, Vol. I, Springer, 1985, Ch. VIII (the reduced function of the Hopf
  problem as r(x², λ)x).
* B. D. Hassard, N. D. Kazarinoff, Y.-H. Wan, *Theory and Applications of Hopf
  Bifurcation*, London Math. Soc. Lecture Note Series 41, Cambridge University
  Press, 1981 (branching formula μ₂ = −Re c₁(0)/α′(0)).
* Yu. A. Kuznetsov, *Elements of Applied Bifurcation Theory*, 3rd ed.,
  Springer, 2004, §3.5 (first Lyapunov coefficient; invariant formula (3.20),
  used in Proposition G), §5.1 (center manifold reduction), §8.3 and
  Theorem 8.2 (Bautin bifurcation).
* R. Krawczyk, Newton-Algorithmen zur Bestimmung von Nullstellen mit
  Fehlerschranken, *Computing* 4 (1969), 187–201; R. E. Moore, A test for
  existence of solutions to nonlinear systems, *SIAM J. Numer. Anal.* 14
  (1977), 611–615.
* D. Wilczak, P. Zgliczyński, C^r-Lohner algorithm, *Schedae Informaticae* 20
  (2011), 9–46; T. Kapela, M. Mrozek, D. Wilczak, P. Zgliczyński, CAPD::DynSys:
  a flexible C++ toolbox for rigorous numerical analysis of dynamical systems,
  *Commun. Nonlinear Sci. Numer. Simul.* 101 (2021), 105578.
* H. I. Freedman, P. Waltman, Persistence in models of three interacting
  predator–prey populations, *Math. Biosci.* 68 (1984), 213–231 (the
  Butler–McGehee lemma); H. L. Smith, P. Waltman, *The Theory of the
  Chemostat*, Cambridge University Press, 1995, Appendix A.
* M. W. Hirsch, Systems of differential equations which are competitive or
  cooperative. III: Competing species, *Nonlinearity* 1 (1988), 51–71; IV:
  Structural stability in three-dimensional systems, *SIAM J. Math. Anal.* 21
  (1990), 1225–1234.
* H. L. Smith, *Monotone Dynamical Systems*, AMS Math. Surveys Monogr. 41,
  1995, Thm. 3.4.1 (Poincaré–Bendixson theorem for three-dimensional
  competitive systems).
* F. Johansson, Arb: efficient arbitrary-precision midpoint-radius interval
  arithmetic, *IEEE Trans. Comput.* 66 (2017), 1281–1292.
* J. B. van den Berg, J.-P. Lessard, E. Queirolo, Rigorous verification of
  Hopf bifurcations via desingularization and continuation,
  *SIAM J. Appl. Dyn. Syst.*, doi:10.1137/20M1343464 (arXiv:2006.13373):
  amplitude blow-up of the Hopf point for validated continuation, the
  approach behind the δ-chart.
* K. E. M. Church, E. Queirolo, Computer-assisted proofs of Hopf bubbles and
  degenerate Hopf bifurcations, *J. Dyn. Differ. Equ.* (2023),
  doi:10.1007/s10884-023-10279-x: two-parameter validated continuation and
  desingularization for degenerate Hopf bifurcations (abstract consulted).
  The present construction is specific to this system and is not claimed to
  be new in general.
