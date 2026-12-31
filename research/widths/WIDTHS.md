# Cycle count, fold surface and Hopf surface over a box of gate widths

## 0. Scope and provenance

Baseline: `research/fold-hopf-global-classification` at
`8396f6935ff1882d2ef7d2861d5114543492d724` (Theorem S2, Corollary FH,
Proposition W). Nothing under `research/slab`, `research/global-closure` or
`research/hopf` is modified; this directory contains width-parameterised
copies of the validated integrators and new drivers. The Floquet closure of
a different configuration (coefficient 20, `research/floquet-final-assurance-7bb6f13`)
is neither used nor transferred.

System (state (x, y, z) in the closed nonnegative octant, gain e > 0, gate
widths E_y, E_z > 0):

    x' = z(1 − x) − x,
    y' = H,     H = (x(10 − y) − tanh(y/E_y))/2,
    z' = e·tanh(z/E_z)·H + 1 − z.

The earlier theorems take E_y = E_z = 43/100. Here (E_y, E_z) ranges over a
closed box W_b, and every certificate is uniform over W_b.

Box B1 (`wconfig.BOXES['B1']`):

    E_y ∈ [2/5, 23/50],   E_z ∈ [42999/100000, 43001/100000].

## 1. The gain coordinate κ (PROVED)

Put t = tanh(1/E_z), ρ(z) = tanh(z/E_z)/t and κ = e·t. Then
e·tanh(z/E_z) = κ·ρ(z), with ρ(1) = 1, ρ(0) = 0, ρ increasing. For each
fixed E_z the map e ↦ κ is an increasing linear bijection of (0, ∞), so
counting periodic orbits at fixed widths is the same in e and in κ. All
ledgers use κ; the slab is

    κ ∈ [K_LO, K_TOP] = [51922898/10⁷, 51923104/10⁷]     (`wslab.py`).

The E_z-dependence is carried by ρ alone. With s = 2/sinh(2/E_z) = (1 − t²)/t,
τ_w = tanh((z − 1)/E_z) and w = z − 1,

    ρ = 1 + s·τ_w/(1 + t·τ_w),
    ∂ρ/∂E_z = (s(ρ − 1) − s·w + z·t(2(ρ − 1) + (ρ − 1)²))/E_z²,

the second form free of cancellation at z = 1 (`rr4.chart_series`,
`c2eps.base_series`). The z-width is adjoined as a constant state E_z′ = 0,
so its interval enters through a column of the variational matrix (a
mean-value term) instead of an untracked ball (`FAILED.md` W2). In the
physical chart the y-width is adjoined in the same way, with
∂H/∂E_y = (y/(2E_y²))·sech²(y/E_y) (`FAILED.md` W3).

## 2. Equilibrium and Hopf surface in κ (PROVED; values COMPUTER-ASSISTED CERTIFIED)

**Lemma H-κ.** For all E_y, E_z > 0 and κ > 0 the equilibrium is unique,
p = (1/2, p_y, 1), (10 − p_y)/2 = tanh(p_y/E_y). With CP = sech²(p_y/E_y),
TP = tanh(p_y/E_y), m = 1/4 + CP/(2E_y) and a_H = 2 + 3m − 2m/(3 + m), p is a
hyperbolic sink for κ < κ_H(E_y) := 2a_H/TP and has a two-dimensional
unstable manifold for κ > κ_H(E_y). κ_H does not depend on E_z, and the
third eigenvalue at κ = κ_H is −(3 + m) ≤ −13/4.

*Proof.* Lemma W of `../hopf/NORMAL_FORM.md` §6 with e·t = κ: the
characteristic polynomial is λ³ + (3+m)λ² + (2+3m−a)λ + 2m,
a = κ·TP/2, and the Routh–Hurwitz quantity is strictly decreasing in κ. ∎

**Bounds over B1** (`hopf_surface.py`, `box_B1/hopf_surface.json`, Arb at 200
bits). p_y ≥ 8 (certified bracket), so 0 < CP ≤ 4e^{−2p_y/E_y} ≤ 4e^{−16/E_y}
≤ 3.1345·10⁻¹⁵ and TP = (1 − CP)^{1/2} ≥ 1 − CP. a_H is increasing in m
(da_H/dm = 3 − 6/(3+m)² > 0) and 2a_H(1/4) = 135/26 exactly. Hence

    135/26 ≤ κ_H(E_y) ≤ 2a_H(m⁺)/(1 − CP⁺) ≤ 135/26 + 3.6·10⁻¹⁴,
    e_H(E_y, E_z) = κ_H/t ∈ [5.2924312353, 5.2924531475],
    ∂e_H/∂E_z = κ_H·sech²(1/E_z)/(E_z² t²) ∈ [1.09339, 1.09374].

Nondegeneracy: Proposition W (`../hopf/nf_box.json`) covers
[2/5, 23/50] × [429/1000, 431/1000] ⊃ B1 and gives l1 ≥ 2.32·10⁻⁵ > 0,
l2 < 0 and Re λ′(e_H) ≥ 0.0744 there. Every Hopf point over B1 is
nondegenerate and subcritical.

## 3. Lemma K-mono-W (PROVED, with certified signs)

**Lemma.** Let K be the box produced by `kbox.iterate()` (this directory) at
κ = K_TOP with both widths given as balls over W_b. For every κ ∈ (0, K_TOP]
and every (E_y, E_z) ∈ W_b the global attractor A lies in K.

*Proof.* Repository fact F1 (A is a nonempty compact invariant subset of
0 ≤ x ≤ 1, 0 ≤ y ≤ 10, z ≥ 0) uses only the face signs x′|_{x=0} = z ≥ 0,
x′|_{x=1} = −1, y′|_{y=0} = 5x ≥ 0, y′|_{y=10} = −tanh(10/E_y)/2 < 0,
z′|_{z=0} = 1 and z′ ≤ 11κ/2 + 1 − z, valid for every positive width and gain.
The step of `kbox` is the argument of Lemma K′-mono (`../slab/SLAB.md` §2) with
e·tanh(z/E) replaced by κρ(z): every sign is certified with Arb balls over
W_b, so it holds for every width in the box, and the monotonicity in κ
(φ_κ(z_l) = φ_{K_TOP}(z_l) + (K_TOP − κ)ρ(z_l)H_l ≤ φ_{K_TOP}(z_l) < 0 since
ρ ≥ 0, H_l < 0; similarly for ψ) is unchanged. The x and y bounds do not
involve κ. ∎

For B1: y_l = 379101569/125000000 ≈ 3.03281 (`wconfig.KBOX`), the lower end
Y_L of the exterior ray ledger. The `kbox.push` routine moves each bracket end
outward until its sign is certified over the width balls; it only changes
which rational is used, not the argument.

## 4. Ray coverage over the box

Section lemma (`../section-count.md`): every nonconstant periodic orbit lies
in A ⊂ K and meets R = {x = 1/2, y < p_y, z > 1} exactly once; the lemma uses
only the competitive sign structure, valid for all positive widths. Pieces
(exact rationals, s = p_y − y):

| ordinates | method | ledger |
|---|---|---|
| y < Y_L | outside K (Lemma K-mono-W) | `wconfig.KBOX` |
| [Y_L, Y_B] | order fences + gain-augmented ribbons, E_z and E_y tracked (`wexterior.py`, `wext.install`) | `box_B1/exterior_ledger.json` |
| [Y_B, Y_STAR_W] | fences, thinning, stage-1 section Krawczyk with E_z and E_y tracked (`wcells.py`, `wext.install_cells`) | `box_B1/cells_ledger.json` |
| 0 ≤ s ≤ D_EXT | blow-up chart cells (`wchart.py`) | `box_B1/chart_ledger.json` |

Y_STAR_W = Y_STAR − 2/100 = 7.927858875128 and D_EXT = 8 + 10⁻¹³ − Y_STAR_W, so
the chart reaches Y_STAR_W because p_y ≤ 8 + 6.3·10⁻¹⁵ over B1. The c-ranges
of the chart cells come from the zone P− cone recomputed over B1 on four κ
sub-slabs (`wcone.py`, `box_B1/cone_part{0..3}of4.jsonl`, 596 pieces each,
all PASS; `FAILED.md` W1) for s ≤ 447/50000, and from the order fences
(Lemma F with the κ slab and the width balls) beyond.

## 5. Chart cells over the box (method)

Chart q = p + δ(0, −1, c) on the section x = 1/2; unknowns u = (c, T, κ);
residual R(δ; u; E_z) = (φ_T(q) − q)/δ, analytic in δ through δ = 0. For a
cell [d0, d1]:

1. validated first return of {(0, −1, c)} over the c-range, the κ slab and
   the E_z box (E_z a state): EXCLUDED if the return misses the ray;
2. parametric Krawczyk operator on a box U containing every possible
   crossing (c-range, return-time window, κ slab):
   K = u_c − C·R(u_c) + (I − C·B)(U − u_c) − C·R_δ·[−r_d, r_d] − C·R_{E_z}·[−r_z, r_z],
   with B, R_δ, R_{E_z} enclosed over U × cell × box; K ⊂ int U gives, for
   every δ in the cell and every width in the box, exactly one zero in U
   (UNIQUE);
3. labels from the certified data, uniformly over the box: OUTSIDE (K_κ
   misses the slab); CONCAVE0 (d0 = 0, sup h″ < 0); DEC/INC
   (h′(δ_c) + h″·[−r, r] has a sign); CONVEX (inf h″ > 0), with
   ∂h/∂E_z enclosed over K × cell × box (`hz_box`); CONCAVE (no sign,
   sup h″ < 0; admissible only in the initial concave block, Lemma U; added
   for box B2, where the cells next to δ = 0 are too wide in E_z for the
   slope test, `FAILED.md` W8);
4. endpoint enclosures for the joins (`wjoins.py`).

h′ at the centre and h″ over the cell come from first-order directional
ε-jets of the residual (`c2eps.py`, E_z fixed along the direction), as in
`../hopf/CHAIN.md` §4. The chart is a rescaling, valid for every δ > 0; the
Cauchy bounds of `c2blow.py` hold for |δ| ≤ 0.12.

## 6. Counting lemma (PROVED)

**Lemma U.** Fix (E_y, E_z) ∈ W_b. Suppose the chart ledger contains a run
of joined UNIQUE cells [0, δ_end] with labels
CONCAVE0 CONCAVE* DEC* CONVEX+ INC+, h(0) = κ_H(E_y), h′(0) = 0, and
h(δ_end) > K_TOP. Then h is C² on
[0, δ_end], has exactly one critical point δ_F ∈ (0, δ_end), which lies in
the CONVEX block, strictly decreases on [0, δ_F], strictly increases on
[δ_F, δ_end], and h″(δ_F) > 0.

*Proof.* Joined cells carry one analytic curve (common end boxes lie in one
Krawczyk box). Every label is a statement about the closed cell. On the
CONCAVE0 cell and on the CONCAVE cells that follow it h″ < 0, and these
cells are contiguous from δ = 0; with h′(0) = 0 this gives h′ < 0 on
(0, d1] for d1 the right end of the last of them. On DEC cells
h′ < 0, on INC cells h′ > 0. On the CONVEX block h″ > 0, so h′ is strictly
increasing there; h′ is negative at its left end (common end with the
preceding DEC, CONCAVE or CONCAVE0 cell) and positive at its right end (common end
with the following INC cell), so it has exactly one zero δ_F there. (A DEC
cell next to an INC cell would give h′ < 0 and h′ > 0 at the common end; the
assembly requires a nonempty CONVEX block.) ∎

h(0) = κ_H(E_y) because the δ = 0 chart zero is the Hopf point (the end
enclosure contains the interval of §2); h′(0) = 0 by Proposition H
(`../hopf/NORMAL_FORM.md` §4), which applies for each fixed width in B1
because Proposition W gives a nondegenerate Hopf point with negative third
eigenvalue there.

## 7. Theorem W1 (COMPUTER-ASSISTED CERTIFIED)

Conditional only on the B1 ledgers passing `wassemble.py` and the complete
replays of `verify_w.py` (`REPORT.md` §8). Notation: B1 = [2/5, 23/50] × [42999/10⁵,
43001/10⁵], t = tanh(1/E_z), κ = e·t, K_LO = 51922898/10⁷,
K_TOP = 51923104/10⁷ (`wslab.py`).

**Theorem W1.** There is a function κ_F : B1 → ℝ with

    5.192290103558 ≤ κ_F(E_y, E_z) ≤ 5.192290739010     (exact rationals in box_B1/assembly.json)

such that for every (E_y, E_z) ∈ B1 and every κ ∈ [K_LO, K_TOP] the
following hold in the closed nonnegative octant.

1. *Equilibrium.* p = (1/2, p_y, 1) is the only equilibrium. It is a
   hyperbolic sink for κ < κ_H(E_y) and a hyperbolic saddle-focus with a
   two-dimensional unstable manifold for κ > κ_H(E_y), where
   135/26 ≤ κ_H(E_y) ≤ 135/26 + 10⁻¹³; at κ = κ_H its spectrum is
   {±iω, −(3 + m)} with −(3 + m) ≤ −13/4 and first Lyapunov coefficient
   l1 > 0.
2. *Cycle count.* The number of nonconstant periodic orbits is
   * 0 for K_LO ≤ κ < κ_F(E_y, E_z);
   * 1 for κ = κ_F (a non-hyperbolic cycle with one Floquet multiplier equal
     to 1 and the other in (0, 1));
   * 2 for κ_F < κ < κ_H(E_y): a hyperbolic saddle cycle (multipliers
     0 < μ_s < 1 < μ_u) and a hyperbolic attracting cycle (both multipliers
     in (0, 1));
   * 1 for κ_H(E_y) ≤ κ ≤ K_TOP: the attracting cycle (both multipliers in
     (0, 1)).
   Every such orbit is primitive and crosses the lower ray R once.
3. *One branch.* All these cycles lie on one continuous curve of zeros
   δ ↦ (c(δ), T(δ), h(δ)) of the blow-up chart, δ ∈ (0, 257/5000], issuing
   from the Hopf point (δ = 0, h(0) = κ_H). h is C², strictly decreasing on
   (0, δ_F] and strictly increasing on [δ_F, 257/5000] with h(257/5000) >
   K_TOP, where δ_F = δ_F(E_y, E_z) ∈ [34/1000, 703/20000] and
   h″(δ_F) > 0 (quadratic fold), κ_F = h(δ_F). The saddle cycles are
   the zeros with δ ∈ (0, δ_F) and shrink to p as κ ↑ κ_H(E_y) (subcritical
   Hopf branch); the attracting cycles are the zeros with δ ∈ (δ_F, 257/5000]
   and continue through κ_H without a secondary bifurcation. There is no
   other component of periodic orbits for κ in the slab.
4. *Fold surface.* κ_F is C¹ in E_z, with
   dκ_F/dE_z ∈ [0.029760948986, 0.032571277034], and
   κ_H(E_y) − κ_F(E_y, E_z) ∈ [1.69532978896·10⁻⁵, 1.75887494067·10⁻⁵].
5. *Gain e.* With e_F = κ_F/t and e_H = κ_H/t:
   e_H − e_F ∈ [1.72802086100·10⁻⁵, 1.79279890702·10⁻⁵],
   de_F/dE_z ∈ [1.12372206470, 1.12693439454],
   de_H/dE_z ∈ [1.09339093975, 1.09373847583],
   d(e_H − e_F)/dE_z ∈ [−0.0335434547782, −0.0299835888979]
   (`derived_w.py`, `box_B1/derived.json`).

*Proof.* Fix (E_y, E_z) ∈ B1 and κ in the slab. Every nonconstant periodic
orbit lies in the absorbing box K (Lemma K-mono-W) and crosses R exactly once
(section lemma; competitive structure, `AUDIT.md` A2). Its crossing ordinate
lies in one of the pieces of §4. Below Y_L there is none (outside K). The
exterior strips (379, all EXCLUDED) and the physical cells (230, all
EXCLUDED) contain none, uniformly over the slab and the box. In the chart,
a crossing at distance δ in a cell is a zero of the residual in the cell's
box U (U contains the certified c-range, the validated first-return window
and the slab), hence on the unique zero curve of the cell. EXCLUDED cells
contain no zero; UNIQUE cells whose gain enclosure misses the slab contain
none with κ in the slab. The remaining cells form one joined run from
δ = 0 with labels CONCAVE0 DEC⁸⁶ CONVEX⁷ INC³³ (`run_word` in
`box_B1/assembly.json`), the δ = 0 end enclosure contains κ_H(E_y) (§2), and
h′(0) = 0 by Proposition H at each fixed width. Lemma U gives the shape of h
in item 3; the fold value bounds are those of `wassemble.py` (DEC right-end,
INC left-end, CONVEX Taylor bounds, centre upper bounds). Counting the
solutions of h(δ) = κ with δ > 0 (δ = 0 is p) gives item 2. Stability: the
bridge identity det(DP − I) = M h′(δ)/x′ with det B̃ > 0 on every unique
cell (min 0.2624) and x′ > 0 on R, reverse positivity (both transverse
multipliers real and positive) and, on the CONVEX and INC cells,
det DP < 1 (`box_B1/floquet.json`: det ≤ 0.2871, tr ≥ 0.6973), as in
`../hopf/CHAIN.md` §6. Item 4: h is analytic in (δ, E_z) and the fold is
nondegenerate, so δ_F(E) is C¹ (implicit function theorem for h′ = 0) and
dκ_F/dE_z = ∂h/∂E_z(δ_F(E), E) (envelope theorem); δ_F lies in a CONVEX
cell whose slope enclosure contains 0, and those cells enclose ∂h/∂E_z
over the cell and the box (`hz_box`). The separation uses
κ_H ≥ 135/26. Item 1 is Lemma H-κ with Proposition W. ∎

## 7a. Theorem W2: the wider box B2 (COMPUTER-ASSISTED CERTIFIED)

B2 = [2/5, 23/50] × [4299/10⁴, 4301/10⁴] contains B1 and is ten times
wider in E_z; its κ-slab [K_LO, K_TOP] = [2596143/500000, 1622597/312500]
= [5.192286, 5.1923104] contains that of B1. Conditional only on the B2
ledgers passing `wassemble.py` (`box_B2/assembly.json`) and the complete
replays listed in `REPORT.md` §8.

**Theorem W2.** There is a function κ_F : B2 → ℝ with

    5.192287120352 ≤ κ_F(E_y, E_z) ≤ 5.192293409695     (exact rationals in box_B2/assembly.json)

such that items 1–3 of Theorem W1 hold verbatim for every (E_y, E_z) ∈ B2
and every κ ∈ [K_LO, K_TOP] of B2, with these changes: the chart run is
[0, 536411248721/10¹³] with label word CONCAVE0 CONCAVE¹⁶ DEC⁷⁰ CONVEX⁶¹
INC³⁶, h(536411248721/10¹³) > K_TOP, and δ_F(E_y, E_z) ∈ [49/1600, 153/4000].
Moreover

4. κ_F is C¹ in E_z with dκ_F/dE_z ∈ [0.024567031085, 0.038037101595], and
   κ_H(E_y) − κ_F(E_y, E_z) ∈ [1.42826135964·10⁻⁵, 2.05719557075·10⁻⁵];
5. e_F ∈ [5.29230979080, 5.29253914213], e_H ∈ [5.29233075673, 5.29255370056],
   e_H − e_F ∈ [1.45577496695·10⁻⁵, 2.09691309367·10⁻⁵],
   de_F/dE_z ∈ [1.11686444204, 1.13407190059],
   de_H/dE_z ∈ [1.09182848408, 1.09530344234],
   d(e_H − e_F)/dE_z ∈ [−0.0422434165088, −0.0215609997101]
   (`box_B2/derived.json`).

*Proof.* As for Theorem W1, with the B2 ledgers: 399 exterior strips and 238
physical cells, all EXCLUDED; zone P− cone on five κ sub-slabs; chart of
221 leaves; 213 joins between consecutive unique cells; trace and
determinant bounds on the 97 CONVEX and INC run cells (98 entries). The 16
CONCAVE cells follow the CONCAVE0 cell without gap, so Lemma U (as restated
in §6) applies: h′(0) = 0 and h″ < 0 on [0, 7.266·10⁻⁴] give h′ < 0 there.
Stability as in W1 (det B̃ ≥ 0.2626; tr DP ≥ 0.7138, det DP ≤ 0.2742). ∎

The derivative bound d(e_H − e_F)/dE_z < 0 on B2 is consistent with the
separation closing toward the Bautin width (§9). Theorem W1 is not
superseded: its bounds over the smaller box B1 are sharper.

## 7b. Theorem W3: the adjacent box B3 (COMPUTER-ASSISTED CERTIFIED)

B3 = [2/5, 23/50] × [4301/10⁴, 4303/10⁴] lies next to B2 toward the
Bautin width; its κ-slab is [K_LO, K_TOP] = [1298073/250000, 1622597/312500]
= [5.192292, 5.1923104]. Conditional only on the B3 ledgers passing
`wassemble.py` (`box_B3/assembly.json`) and the complete replays listed in
`REPORT.md` §8.

**Theorem W3.** There is a function κ_F : B3 → ℝ with

    5.192293360214 ≤ κ_F(E_y, E_z) ≤ 5.192298524904     (exact rationals in box_B3/assembly.json)

such that items 1–3 of Theorem W1 hold verbatim for every (E_y, E_z) ∈ B3
and every κ ∈ [K_LO, K_TOP] of B3, with these changes: the chart run is
[0, 49/1000] with label word CONCAVE0 CONCAVE¹⁸ DEC⁶³ CONVEX⁶⁷ INC³³,
h(49/1000) > K_TOP, and δ_F(E_y, E_z) ∈ [0.02675 + 5·10⁻¹⁴, 281/8000].
Moreover

4. κ_F is C¹ in E_z with dκ_F/dE_z ∈ [0.018938681561, 0.032402529648], and
   κ_H(E_y) − κ_F(E_y, E_z) ∈ [9.16740432105·10⁻⁶, 1.43320937197·10⁻⁵];
5. e_F ∈ [5.29253485794, 5.29276334500], e_H ∈ [5.29254946852, 5.29277269548],
   e_H − e_F ∈ [9.34438864443·10⁻⁶, 1.46094027074·10⁻⁵],
   de_F/dE_z ∈ [1.11252297953, 1.12972607315],
   de_H/dE_z ∈ [1.09322169049, 1.09669852817],
   d(e_H − e_F)/dE_z ∈ [−0.0365043826463, −0.0158244513730]
   (`box_B3/derived.json`).

*Proof.* As for Theorem W1, with the B3 ledgers: 418 exterior strips and 251
physical cells, all EXCLUDED; zone P− cone on four κ sub-slabs; chart of
229 leaves; 215 joins between consecutive unique cells; trace and
determinant bounds on the 100 CONVEX and INC run cells (101 entries). The 18
CONCAVE cells follow the CONCAVE0 cell without gap and end at
δ = 4541/5·10⁶ ≈ 9.08·10⁻⁴, so Lemma U (§6) applies. Stability as in W1
(det B̃ ≥ 0.2626; tr DP ≥ 0.6889, det DP ≤ 0.2955). ∎

The smallest margins of B3 (`box_B3/margins.json`) are those that shrink
toward the Bautin width: sup h″ ≤ −0.0017 on the CONCAVE cells (B2:
−0.0130) and h″ ≥ 0.0103 on the fold block (B2: 0.0279).

## 7c. Corollary W-U: the union B2 ∪ B3 (COMPUTER-ASSISTED CERTIFIED)

**Corollary W-U.** Let U = B2 ∪ B3 = [2/5, 23/50] × [4299/10⁴, 4303/10⁴].

1. For every (E_y, E_z) ∈ U the classification of Theorem W1, items 1–3,
   holds for every κ ∈ [K_LO(E_z), 1622597/312500], where K_LO = 5.192286
   for E_z ≤ 4301/10⁴ and K_LO = 5.192292 for E_z ≥ 4301/10⁴ (on the face
   E_z = 4301/10⁴ both theorems apply, so the classification holds on
   [5.192286, 5.1923104] there).
2. The fold surfaces of B2 and B3 are one function κ_F on U, C¹ in E_z
   across the face, with κ_F(E_y, 4301/10⁴) ∈ [5.192293360214,
   5.192293409695] for every E_y ∈ [2/5, 23/50];
3. on U: κ_F ∈ [5.192287120352, 5.192298524904], dκ_F/dE_z ∈ [0.018938681561,
   0.038037101595], κ_H − κ_F ∈ [9.16740432·10⁻⁶, 2.05719557·10⁻⁵] and
   e_H − e_F ∈ [9.34438864443·10⁻⁶, 2.09691309367·10⁻⁵], strictly positive
   (`union/union_B2_B3.json`, from `wunion.py`).

*Proof.* Item 1 and the bounds in item 3 are Theorems W2 and W3 and the hulls
of their enclosures; `wunion.py` checks in exact arithmetic that the E_y
ranges agree, that the E_z ranges meet in exactly the face 4301/10⁴, that the
two fold enclosures intersect, and that each box's slab contains its fold and
Hopf surfaces. Item 2: on the face both theorems hold; the fold value is the
minimum of the gain over the unique joined branch from the Hopf point, so
both boxes describe the same number κ_F(E_y, 4301/10⁴), which lies in the
intersection of the two enclosures. Near any face width the gain h(δ, E) of
the chart is C² jointly in (δ, E) (the vector field is analytic in the widths
and the cycle is a nondegenerate zero of the shooting map, certified by the
parametric Krawczyk test in both boxes), h_δ(δ_F, E) = 0 and
h_δδ(δ_F, E) > 0 (CONVEX label in either box). The implicit function theorem
gives a C¹ function δ_F(E) near the face that agrees with the fold location
on both sides, so κ_F(E) = h(δ_F(E), E) is C¹ across the face, with
derivative h_E(δ_F(E), E) (envelope theorem) enclosed by both boxes. ∎

The union uses no common lower slab end: across U the fold surface rises by
more (≈ 1.1·10⁻⁵) than the gap between the two slab bottoms, so a single
K_LO above the B3 bottom would cut through the B2 fold surface (`FAILED.md`
W11).

## 7d. Theorem W4: the box B4 (COMPUTER-ASSISTED CERTIFIED)

B4 = [2/5, 23/50] × [4303/10⁴, 21523/50000] lies next to B3 toward the
Bautin width, with relative width ρ = 1.6·10⁻⁴/(E_B − 4303/10⁴) ≈ 0.2. Its
κ-slab is [K_LO, K_TOP] = [649037/125000, 1622597/312500] = [5.192296,
5.1923104]; K_LO is justified a priori by the face bound of Corollary W-U and
the B3 slope bound (κ_F(4303/10⁴) ≥ 5.192293360214 + 0.018938·2·10⁻⁴ ≥
5.19229715) and a posteriori by the B4 chart. Conditional only on the B4
ledgers passing `wassemble.py` (`box_B4/assembly.json`) and the complete
replays listed in `REPORT.md` §8.

**Theorem W4.** There is a function κ_F : B4 → ℝ with

    5.192298483803 ≤ κ_F(E_y, E_z) ≤ 5.192301801454     (exact rationals in box_B4/assembly.json)

such that items 1–3 of Theorem W1 hold verbatim for every (E_y, E_z) ∈ B4
and every κ ∈ [K_LO, K_TOP] of B4, with these changes: the chart run is
[0, 11/250] with label word CONCAVE0 CONCAVE¹⁷ DEC⁵⁹ CONVEX⁵⁷ INC³⁷,
h(11/250) > K_TOP, and δ_F(E_y, E_z) ∈ [240159/10⁷, 0.031125 + 10⁻¹³].
Moreover

4. κ_F is C¹ in E_z with dκ_F/dE_z ∈ [0.015391878862, 0.025758750354], and
   κ_H(E_y) − κ_F(E_y, E_z) ∈ [5.89085369602·10⁻⁶, 9.20850433098·10⁻⁶];
5. e_F ∈ [5.29275949294, 5.29294167464], e_H ∈ [5.29276887322, 5.29294767981],
   e_H − e_F ∈ [6.00483041781·10⁻⁶, 9.38698827890·10⁻⁶],
   de_F/dE_z ∈ [1.11051082973, 1.12386264654],
   de_H/dE_z ∈ [1.09482308849, 1.09760587291],
   d(e_H − e_F)/dE_z ∈ [−0.0290395580381, −0.0129049568348]
   (`box_B4/derived.json`).

*Proof.* As for Theorem W1, with the B4 ledgers: 435 exterior strips and 292
physical cells, all EXCLUDED; zone P− cone on four κ sub-slabs (596 pieces
each); chart of 228 leaves; 205 joins between consecutive unique cells;
trace and determinant bounds on the 94 CONVEX and INC run cells (95
entries). The 17 CONCAVE cells follow the CONCAVE0 cell without gap and end
at δ = 3633/(5·10⁶) ≈ 7.27·10⁻⁴, so Lemma U (§6) applies. Stability as in W1
(det B̃ ≥ 0.2626; tr DP ≥ 0.6618, det DP ≤ 0.3181). ∎

The thinnest B4 margins (`box_B4/margins.json`) are the gains above the slab
top: the run ends with h(11/250) − K_TOP ≥ 4.02·10⁻⁷ and the OUTSIDE cells
have gains ≥ K_TOP + 1.58·10⁻⁷; the fold-block curvature is h″ ≥ 0.0066
(B3: 0.0103), sup h″ ≤ −0.0059 on the CONCAVE cells, and the fold lies
2.48·10⁻⁶ above K_LO.

## 7e. Corollary W-U3: the union B2 ∪ B3 ∪ B4 (COMPUTER-ASSISTED CERTIFIED)

**Corollary W-U3.** Let U₃ = B2 ∪ B3 ∪ B4 = [2/5, 23/50] × [4299/10⁴,
21523/50000].

1. For every (E_y, E_z) ∈ U₃ the classification of Theorem W1, items 1–3,
   holds for every κ ∈ [K_LO(E_z), 1622597/312500], where K_LO = 5.192286
   for E_z ≤ 4301/10⁴, 5.192292 for 4301/10⁴ ≤ E_z ≤ 4303/10⁴ and 5.192296
   for E_z ≥ 4303/10⁴ (on a face both adjacent theorems apply and the smaller
   K_LO may be used).
2. The fold surfaces of B2, B3 and B4 are one function κ_F on U₃, C¹ in E_z
   across both faces, with κ_F(E_y, 4301/10⁴) ∈ [5.192293360214,
   5.192293409695] and κ_F(E_y, 4303/10⁴) ∈ [5.192298483803, 5.192298524904]
   for every E_y ∈ [2/5, 23/50];
3. on U₃: κ_F ∈ [5.192287120352, 5.192301801454], dκ_F/dE_z ∈
   [0.015391878862, 0.038037101595], κ_H − κ_F ∈ [5.89085369·10⁻⁶,
   2.05719557·10⁻⁵] and e_H − e_F ∈ [6.00483041781·10⁻⁶,
   2.09691309367·10⁻⁵], strictly positive (`union/union_B2_B3_B4.json`).

*Proof.* As for Corollary W-U, face by face: `wunion.py B2 B3 B4` checks in
exact arithmetic that the E_y ranges agree, that consecutive E_z ranges meet
in exactly the faces 4301/10⁴ and 4303/10⁴, that the fold enclosures of the
two boxes at each face intersect, and that each box's slab contains its fold
and Hopf surfaces; the C¹ property across each face is the implicit-function
argument of Corollary W-U. ∎

The face enclosure at 4303/10⁴ has width 4.1·10⁻⁸; its upper end is the
upper bound of Theorem W3 and its lower end that of Theorem W4. The 18
corruptions of `negative_tests_union.py B2 B3 B4` (per face: gap, overlap,
different E_y, disjoint face enclosures, fold below its slab, fold above
the Hopf surface; and an interior box left out) are rejected.

## 7f. Theorem W8: the box B8 (COMPUTER-ASSISTED CERTIFIED)

B8 = [2/5, 23/50] × [4297/10⁴, 4299/10⁴] lies next to B2 away from the
Bautin width, with relative width ρ = 2·10⁻⁴/(E_B − 4297/10⁴) ≈ 0.14. (The
numbers W5–W7 are not used: the box B5 of E_z range 4·10⁻⁴ did not certify,
`FAILED.md` W12 and W13, and the boxes B6 and B7 planned below it were
replaced by B8–B12 before they ran.) Its κ-slab is [K_LO, K_TOP] =
[5192277/10⁶, 1622597/312500] = [5.192277, 5.1923104]; K_LO was taken from
the floating-point fold survey (κ_F(4297/10⁴) ≈ 5.1922798, no proof weight)
and the B8 chart certifies that the fold lies at least 2.75·10⁻⁶ above it.
The fold block of the chart is [315/10⁴, 430/10⁴]. Conditional only on the
B8 ledgers passing `wassemble.py` (`box_B8/assembly.json`) and the complete
replays listed in `REPORT.md` §8.

**Theorem W8.** There is a function κ_F : B8 → ℝ with

    5.192279753705 ≤ κ_F(E_y, E_z) ≤ 5.192287174908     (exact rationals in box_B8/assembly.json)

such that items 1–3 of Theorem W1 hold verbatim for every (E_y, E_z) ∈ B8
and every κ ∈ [K_LO, K_TOP] of B8, with these changes: the chart run is
[0, D_TOP + 6/1000] = [0, 0.0581411248721] with label word CONCAVE0
CONCAVE¹⁶ DEC⁸⁶ CONVEX⁵⁷ INC⁴⁵, h(0.0581411248721) > K_TOP, and
δ_F(E_y, E_z) ∈ [273/8000, 33/800] = [0.034125, 0.04125]. Moreover

4. κ_F is C¹ in E_z with dκ_F/dE_z ∈ [0.030208824016, 0.043815980231], and
   κ_H(E_y) − κ_F(E_y, E_z) ∈ [2.05173999·10⁻⁵, 2.79386026·10⁻⁵];
5. e_F ∈ [5.29208385939, 5.29231406754], e_H ∈ [5.29211233551, 5.29233498132],
   e_H − e_F ∈ [2.09117779614·10⁻⁵, 2.84768260809·10⁻⁵],
   de_F/dE_z ∈ [1.12121899781, 1.13856420590],
   de_H/dE_z ∈ [1.09043538011, 1.09390845523],
   d(e_H − e_F)/dE_z ∈ [−0.0481288257875, −0.0273105425874]
   (`box_B8/derived.json`).

*Proof.* As for Theorem W1, with the B8 ledgers: 419 exterior strips and 285
physical cells, all EXCLUDED; zone P− cone on seven κ sub-slabs (299 knots
on each side); chart of 233 leaves; 231 joins between consecutive unique
cells; trace and determinant bounds on the 102 CONVEX and INC run cells. The
16 CONCAVE cells follow the CONCAVE0 cell without gap and end at
δ = 3633/(5·10⁶) ≈ 7.27·10⁻⁴, so Lemma U (§6) applies. Stability as in W1
(det B̃ ≥ 0.2623; tr DP ≥ 0.7288, det DP ≤ 0.2612). ∎

The thinnest B8 margins (`box_B8/margins.json`) are the OUTSIDE gains,
≥ K_TOP + 2.31·10⁻⁷; the run ends with h − K_TOP ≥ 1.69·10⁻⁶, the fold lies
2.75·10⁻⁶ above K_LO, the fold-block curvature is h″ ≥ 0.0450 and
sup h″ ≤ −0.0242 on the CONCAVE cells. At ρ ≈ 0.14 the fold enclosure fills
0.27–0.36 of the separation (B2, ρ ≈ 0.2: 0.31–0.44).

## 7g. Corollary W-U4: the union B8 ∪ B2 ∪ B3 ∪ B4 (COMPUTER-ASSISTED CERTIFIED)

**Corollary W-U4.** Let U₄ = B8 ∪ B2 ∪ B3 ∪ B4 = [2/5, 23/50] ×
[4297/10⁴, 21523/50000].

1. For every (E_y, E_z) ∈ U₄ the classification of Theorem W1, items 1–3,
   holds for every κ ∈ [K_LO(E_z), 1622597/312500], where K_LO = 5.192277
   for E_z ≤ 4299/10⁴ and as in Corollary W-U3 for E_z ≥ 4299/10⁴.
2. The fold surfaces of B8, B2, B3 and B4 are one function κ_F on U₄, C¹ in
   E_z across the three faces, with κ_F(E_y, 4299/10⁴) ∈ [5.192287120352,
   5.192287174908] and the face enclosures of Corollary W-U3 at 4301/10⁴ and
   4303/10⁴;
3. on U₄: κ_F ∈ [5.192279753705, 5.192301801454], dκ_F/dE_z ∈
   [0.015391878862, 0.043815980231], κ_H − κ_F ∈ [5.89085369·10⁻⁶,
   2.79386026·10⁻⁵] and e_H − e_F ∈ [6.00483041781·10⁻⁶,
   2.84768260809·10⁻⁵], strictly positive (`union/union_B8_B2_B3_B4.json`).

*Proof.* As for Corollary W-U3, with `wunion.py B8 B2 B3 B4`. ∎

The face enclosure at 4299/10⁴ has width 5.5·10⁻⁸: its lower end is the
lower bound of Theorem W2 and its upper end the upper bound of Theorem W8.
The 24 corruptions of `negative_tests_union.py B8 B2 B3 B4` (six per face,
a single box, an interior box left out) are rejected.

## 7h. Theorem W9: the box B9 (COMPUTER-ASSISTED CERTIFIED)

B9 = [2/5, 23/50] × [859/2000, 4297/10⁴] lies next to B8 away from the
Bautin width (ρ = 2·10⁻⁴/(E_B − 859/2000) ≈ 0.12). Its κ-slab is
[K_LO, K_TOP] = [1298067/250000, 1622597/312500] = [5.192268, 5.1923104];
K_LO is taken from the floating-point fold survey (κ_F(0.4295) ≈ 5.1922713)
and the B9 chart certifies that the fold lies at least 3.26·10⁻⁶ above it.
Fold block [365/10⁴, 460/10⁴]. The exterior uses the pad rule of
`FAILED.md` W14. Conditional only on the B9 ledgers passing `wassemble.py`
(`box_B9/assembly.json`) and the complete replays listed in `REPORT.md` §8.

**Theorem W9.** There is a function κ_F : B9 → ℝ with

    5.192271265807 ≤ κ_F(E_y, E_z) ≤ 5.192279812855     (exact rationals in box_B9/assembly.json)

such that items 1–3 of Theorem W1 hold verbatim for every (E_y, E_z) ∈ B9
and every κ ∈ [K_LO, K_TOP] of B9, with these changes: the chart run is
[0, D_TOP + 1/100] = [0, 0.0621411248721] with label word CONCAVE0
CONCAVE¹⁵ DEC⁸² CONVEX⁵⁴ INC⁴⁹, h(0.0621411248721) > K_TOP, and
δ_F(E_y, E_z) ∈ [149/4000, 11/250] = [0.03725, 0.044]. Moreover

4. κ_F is C¹ in E_z with dκ_F/dE_z ∈ [0.035678262814, 0.049422134849], and
   κ_H(E_y) − κ_F(E_y, E_z) ∈ [2.78794528·10⁻⁵, 3.64265007·10⁻⁵];
5. e_F ∈ [5.29185707117, 5.29208812123], e_H ∈ [5.29189418251, 5.29211653774],
   e_H − e_F ∈ [2.84141703060·10⁻⁵, 3.71267068625·10⁻⁵],
   de_F/dE_z ∈ [1.12539729258, 1.14287987092],
   de_H/dE_z ∈ [1.08904237672, 1.09251358920],
   d(e_H − e_F)/dE_z ∈ [−0.0538374941976, −0.0328837033882]
   (`box_B9/derived.json`).

*Proof.* As for Theorem W1, with the B9 ledgers: 449 exterior strips and 396
physical cells, all EXCLUDED; zone P− cone on nine κ sub-slabs (299 knots
on each side); chart of 221 leaves; 220 joins between consecutive unique
cells; trace and determinant bounds on the 104 CONVEX and INC chart cells.
The 15 CONCAVE cells follow the CONCAVE0 cell without gap and end at
δ = 5813/10⁷ ≈ 5.81·10⁻⁴, so Lemma U (§6) applies. Stability as in W1
(det B̃ ≥ 0.2623; tr DP ≥ 0.7350, det DP ≤ 0.2558). ∎

Margins (`box_B9/margins.json`): the run ends with h − K_TOP ≥ 1.29·10⁻⁶,
OUTSIDE gains ≥ K_TOP + 2.21·10⁻⁶, the fold lies 3.26·10⁻⁶ above K_LO, the
fold-block curvature is h″ ≥ 0.0609, sup h″ ≤ −0.0459 on the CONCAVE cells,
INC slope ≥ 5.91·10⁻⁶. At ρ ≈ 0.12 the fold enclosure fills 0.23–0.31 of
the separation.

## 7i. Corollary W-U5: the union B9 ∪ B8 ∪ B2 ∪ B3 ∪ B4 (COMPUTER-ASSISTED CERTIFIED)

**Corollary W-U5.** Let U₅ = B9 ∪ B8 ∪ B2 ∪ B3 ∪ B4 = [2/5, 23/50] ×
[859/2000, 21523/50000].

1. For every (E_y, E_z) ∈ U₅ the classification of Theorem W1, items 1–3,
   holds for every κ ∈ [K_LO(E_z), 1622597/312500], where K_LO = 5.192268
   for E_z ≤ 4297/10⁴ and as in Corollary W-U4 for E_z ≥ 4297/10⁴.
2. The fold surfaces of the five boxes are one function κ_F on U₅, C¹ in E_z
   across the four faces, with κ_F(E_y, 4297/10⁴) ∈ [5.192279753705,
   5.192279812855] and the face enclosures of Corollary W-U4 at 4299/10⁴,
   4301/10⁴ and 4303/10⁴;
3. on U₅: κ_F ∈ [5.192271265807, 5.192301801454], dκ_F/dE_z ∈
   [0.015391878862, 0.049422134849], κ_H − κ_F ∈ [5.89085369·10⁻⁶,
   3.64265007·10⁻⁵] and e_H − e_F ∈ [6.00483041781·10⁻⁶,
   3.71267068625·10⁻⁵], strictly positive (`union/union_B9_B8_B2_B3_B4.json`).

*Proof.* As for Corollary W-U3, with `wunion.py B9 B8 B2 B3 B4`. ∎

The face enclosure at 4297/10⁴ has width 5.9·10⁻⁸. The 30 corruptions of
`negative_tests_union.py B9 B8 B2 B3 B4` (six per face, a single box, an
interior box left out) are rejected.

## 7j. Theorem W10: the box B10 (COMPUTER-ASSISTED CERTIFIED)

B10 = [2/5, 23/50] × [4293/10⁴, 859/2000] lies next to B9 away from the
Bautin width (ρ = 2·10⁻⁴/(E_B − 4293/10⁴) ≈ 0.11). Its κ-slab is
[K_LO, K_TOP] = [2596129/500000, 1622597/312500] = [5.192258, 5.1923104];
K_LO is taken from the floating-point fold survey (κ_F(4293/10⁴) ≈
5.1922617) and the B10 chart certifies that the fold lies at least
3.65·10⁻⁶ above it. The chart is extended to D_EXT = D_TOP + 27/1000 =
0.0791411248721 (`FAILED.md` W15), so the physical cells end at
y = 7.920858875128; fold block [395/10⁴, 485/10⁴]; exterior pad rule of W14.
Conditional only on the B10 ledgers passing `wassemble.py`
(`box_B10/assembly.json`) and the complete replays listed in `REPORT.md` §8.

**Theorem W10.** There is a function κ_F : B10 → ℝ with

    5.192261657092 ≤ κ_F(E_y, E_z) ≤ 5.192271325813     (exact rationals in box_B10/assembly.json)

such that items 1–3 of Theorem W1 hold verbatim for every (E_y, E_z) ∈ B10
and every κ ∈ [K_LO, K_TOP] of B10, with these changes: the chart covers
[0, 0.0791411248721], the chart run is [0, D_TOP + 14/1000] =
[0, 0.0661411248721] with label word CONCAVE0 CONCAVE¹⁴ DEC⁸⁷ CONVEX⁵³
INC⁵⁰, h(0.0661411248721) > K_TOP, and δ_F(E_y, E_z) ∈ [321/8000, 187/4000]
= [0.040125, 0.04675]. Moreover

4. κ_F is C¹ in E_z with dκ_F/dE_z ∈ [0.041058902974, 0.055315840437], and
   κ_H(E_y) − κ_F(E_y, E_z) ∈ [3.63664947·10⁻⁵, 4.60352153·10⁻⁵];
5. e_F ∈ [5.29162940378, 5.29186129575], e_H ∈ [5.29167632008, 5.29189836984],
   e_H − e_F ∈ [3.70624644953·10⁻⁵, 4.69181902358·10⁻⁵],
   de_F/dE_z ∈ [1.12948452586, 1.14748799943],
   de_H/dE_z ∈ [1.08764949626, 1.09111882002],
   d(e_H − e_F)/dE_z ∈ [−0.0598385031632, −0.0383657058406]
   (`box_B10/derived.json`).

*Proof.* As for Theorem W1, with the B10 ledgers: 480 exterior strips and
410 physical cells on [Y_B, 7.920858875128], all EXCLUDED; zone P− cone on
eleven κ sub-slabs (299 knots on each side); chart of 231 leaves on
[0, 0.0791411248721]; 227 joins between consecutive unique cells; trace and
determinant bounds on the 103 CONVEX and INC chart cells. The 14 CONCAVE
cells follow the CONCAVE0 cell without gap and end at δ = 4651/10⁷ ≈
4.65·10⁻⁴, so Lemma U (§6) applies. Stability as in W1 (det B̃ ≥ 0.2623;
tr DP ≥ 0.7375, det DP ≤ 0.2536). ∎

Margins (`box_B10/margins.json`): the OUTSIDE gains are ≥ K_TOP + 1.59·10⁻⁷
(the thinnest margin, as for B4), the run ends with h − K_TOP ≥ 1.58·10⁻⁶,
the fold lies 3.65·10⁻⁶ above K_LO, the fold-block curvature is
h″ ≥ 0.0759, sup h″ ≤ −0.0642 on the CONCAVE cells, INC slope
≥ 2.01·10⁻⁵. At ρ ≈ 0.11 the fold enclosure fills 0.21–0.27 of the
separation.

## 7k. Corollary W-U6: the union of B10, B9, B8, B2, B3, B4 (COMPUTER-ASSISTED CERTIFIED)

**Corollary W-U6.** Let U₆ = B10 ∪ B9 ∪ B8 ∪ B2 ∪ B3 ∪ B4 = [2/5, 23/50] ×
[4293/10⁴, 21523/50000].

1. For every (E_y, E_z) ∈ U₆ the classification of Theorem W1, items 1–3,
   holds for every κ ∈ [K_LO(E_z), 1622597/312500], where K_LO = 5.192258
   for E_z ≤ 859/2000 and as in Corollary W-U5 for E_z ≥ 859/2000.
2. The fold surfaces of the six boxes are one function κ_F on U₆, C¹ in E_z
   across the five faces, with κ_F(E_y, 859/2000) ∈ [5.192271265807,
   5.192271325813] and the face enclosures of Corollary W-U5 at the other
   faces;
3. on U₆: κ_F ∈ [5.192261657092, 5.192301801454], dκ_F/dE_z ∈
   [0.015391878862, 0.055315840437], κ_H − κ_F ∈ [5.89085369·10⁻⁶,
   4.60352153·10⁻⁵] and e_H − e_F ∈ [6.00483041781·10⁻⁶,
   4.69181902358·10⁻⁵], strictly positive
   (`union/union_B10_B9_B8_B2_B3_B4.json`).

*Proof.* As for Corollary W-U3, with `wunion.py B10 B9 B8 B2 B3 B4`. ∎

The face enclosure at 859/2000 has width 6.0·10⁻⁸. The 36 corruptions of
`negative_tests_union.py B10 B9 B8 B2 B3 B4` are rejected.

## 7l. Theorem W11: the box B11 (COMPUTER-ASSISTED CERTIFIED)

B11 = [2/5, 23/50] × [4291/10⁴, 4293/10⁴] lies next to B10 away from the
Bautin width (ρ = 2·10⁻⁴/(E_B − 4291/10⁴) ≈ 0.10). Its κ-slab is
[K_LO, K_TOP] = [5192247/10⁶, 1622597/312500] = [5.192247, 5.1923104]. The
chart is extended to D_EXT = D_TOP + 58/1000 = 0.1101411248721 (`FAILED.md`
W16; the Cauchy bounds W1X, W2X of c2eps hold for |δ| ≤ 0.12), so the
physical cells end at y = 7.889858875128; fold block [420/10⁴, 505/10⁴];
exterior pad rule of W14. Conditional only on the B11 ledgers passing
`wassemble.py` (`box_B11/assembly.json`) and the complete replays listed in
`REPORT.md` §8.

**Theorem W11.** There is a function κ_F : B11 → ℝ with

    5.192250927612 ≤ κ_F(E_y, E_z) ≤ 5.192261721322     (exact rationals in box_B11/assembly.json)

such that items 1–3 of Theorem W1 hold verbatim for every (E_y, E_z) ∈ B11
and every κ ∈ [K_LO, K_TOP] of B11, with these changes: the chart covers
[0, 0.1101411248721], the chart run is [0, D_TOP + 18/1000] =
[0, 0.0701411248721] with label word CONCAVE0 CONCAVE¹³ DEC⁹⁵ CONVEX⁵⁰
INC⁵⁰, h(0.0701411248721) > K_TOP, and δ_F(E_y, E_z) ∈ [43/1000, 197/4000]
= [0.043, 0.04925]. Moreover

4. κ_F is C¹ in E_z with dκ_F/dE_z ∈ [0.046764168537, 0.060916379063], and
   κ_H(E_y) − κ_F(E_y, E_z) ∈ [4.59709866·10⁻⁵, 5.67646951·10⁻⁵];
5. e_F ∈ [5.29140088702, 5.29163364326], e_H ∈ [5.29145872588, 5.29168049251],
   e_H − e_F ∈ [4.68488375112·10⁻⁵, 5.78510839798·10⁻⁵],
   de_F/dE_z ∈ [1.13390200949, 1.15179674656],
   de_H/dE_z ∈ [1.08625672384, 1.08972417005],
   d(e_H − e_F)/dE_z ∈ [−0.0655400227122, −0.0441778394447]
   (`box_B11/derived.json`).

*Proof.* As for Theorem W1, with the B11 ledgers: 515 exterior strips and
25 physical cells on [Y_B, 7.889858875128], all EXCLUDED; zone P− cone on
thirteen κ sub-slabs (299 knots on each side); chart of 289 cells on
[0, 0.1101411248721]; 227 joins between consecutive unique cells; trace and
determinant bounds on the 100 CONVEX and INC chart cells. The 13 CONCAVE
cells follow the CONCAVE0 cell without gap, so Lemma U (§6) applies.
Stability as in W1 (det B̃ ≥ 0.2622; tr DP ≥ 0.7372, det DP ≤ 0.2538). ∎

Margins (`box_B11/margins.json`): the OUTSIDE gains are ≥ K_TOP + 1.54·10⁻⁶,
the run ends with h − K_TOP ≥ 3.03·10⁻⁶, the fold lies 3.92·10⁻⁶ above
K_LO, the fold-block curvature is h″ ≥ 0.0920, sup h″ ≤ −0.0805 on the
CONCAVE cells, DEC slope ≤ −1.00·10⁻⁶ (the thinnest margin), INC slope
≥ 1.24·10⁻⁵. Above the run the chart has 19 OUTSIDE and 61 EXCLUDED cells
up to δ = 0.1101.

## 7m. Corollary W-U7: the union of B11, B10, B9, B8, B2, B3, B4 (COMPUTER-ASSISTED CERTIFIED)

**Corollary W-U7.** Let U₇ = B11 ∪ B10 ∪ B9 ∪ B8 ∪ B2 ∪ B3 ∪ B4 =
[2/5, 23/50] × [4291/10⁴, 21523/50000].

1. For every (E_y, E_z) ∈ U₇ the classification of Theorem W1, items 1–3,
   holds for every κ ∈ [K_LO(E_z), 1622597/312500], where K_LO = 5.192247
   for E_z ≤ 4293/10⁴ and as in Corollary W-U6 for E_z ≥ 4293/10⁴.
2. The fold surfaces of the seven boxes are one function κ_F on U₇, C¹ in
   E_z across the six faces, with κ_F(E_y, 4293/10⁴) ∈ [5.192261657092,
   5.192261721322] and the face enclosures of Corollary W-U6 at the other
   faces;
3. on U₇: κ_F ∈ [5.192250927612, 5.192301801454], dκ_F/dE_z ∈
   [0.015391878862, 0.060916379063], κ_H − κ_F ∈ [5.89085369·10⁻⁶,
   5.67646951·10⁻⁵] and e_H − e_F ∈ [6.00483041781·10⁻⁶,
   5.78510839798·10⁻⁵], strictly positive
   (`union/union_B11_B10_B9_B8_B2_B3_B4.json`).

*Proof.* As for Corollary W-U3, with `wunion.py B11 B10 B9 B8 B2 B3 B4`. ∎

The face enclosure at 4293/10⁴ has width 6.4·10⁻⁸. The 42 corruptions of
`negative_tests_union.py B11 B10 B9 B8 B2 B3 B4` are rejected.

## 7n. Theorem W12: the box B12 (COMPUTER-ASSISTED CERTIFIED)

B12 = [2/5, 23/50] × [429/1000, 4291/10⁴] is the last box toward the lower
end of W (E_z range 10⁻⁴, ρ = 10⁻⁴/(E_B − 429/1000) ≈ 0.05). Its κ-slab is
[K_LO, K_TOP] = [5192241/10⁶, 1622597/312500] = [5.192241, 5.1923104]; the
chart is extended to D_EXT = 0.1101411248721 as for B11 (`FAILED.md` W16),
fold block [445/10⁴, 510/10⁴], exterior pad rule of W14. Conditional only on
the B12 ledgers passing `wassemble.py` (`box_B12/assembly.json`) and the
complete replays listed in `REPORT.md` §8.

**Theorem W12.** There is a function κ_F : B12 → ℝ with

    5.192245168379 ≤ κ_F(E_y, E_z) ≤ 5.192250989129     (exact rationals in box_B12/assembly.json)

such that items 1–3 of Theorem W1 hold verbatim for every (E_y, E_z) ∈ B12
and every κ ∈ [K_LO, K_TOP] of B12, with these changes: the chart covers
[0, 0.1101411248721], the chart run is [0, D_TOP + 39/2000] =
[0, 0.0716411248721] with label word CONCAVE0 CONCAVE⁶ DEC¹¹⁵ CONVEX²⁴
INC⁵⁴, h(0.0716411248721) > K_TOP, and δ_F(E_y, E_z) ∈ [93/2000, 99/2000]
= [0.0465, 0.0495]. Moreover

4. κ_F is C¹ in E_z with dκ_F/dE_z ∈ [0.054212730068, 0.061404848795], and
   κ_H(E_y) − κ_F(E_y, E_z) ∈ [5.67031788·10⁻⁵, 6.25239279·10⁻⁵];
5. e_F ∈ [5.29128735507, 5.29140406852], e_H ∈ [5.29135106499, 5.29146185523],
   e_H − e_F ∈ [5.77847933101·10⁻⁵, 6.37179069250·10⁻⁵],
   de_F/dE_z ∈ [1.14131153536, 1.15037636426],
   de_H/dE_z ∈ [1.08607777580, 1.08781078645],
   d(e_H − e_F)/dE_z ∈ [−0.0642985884485, −0.0535007489229]
   (`box_B12/derived.json`).

*Proof.* As for Theorem W1, with the B12 ledgers: 530 exterior strips and
25 physical cells on [Y_B, 7.889858875128], all EXCLUDED; zone P− cone on
fourteen κ sub-slabs (299 knots on each side); chart of 277 cells on
[0, 0.1101411248721]; 215 joins between consecutive unique cells; trace and
determinant bounds on the 79 CONVEX and INC chart cells. The 6 CONCAVE
cells follow the CONCAVE0 cell without gap, so Lemma U (§6) applies.
Stability as in W1 (det B̃ ≥ 0.2623; tr DP ≥ 0.7386, det DP ≤ 0.2516). ∎

Margins (`box_B12/margins.json`): DEC slope ≤ −3.09·10⁻⁸ (the thinnest
margin, at the DEC cell next to the fold block), the run ends with
h − K_TOP ≥ 9.63·10⁻⁷, the OUTSIDE gains are ≥ K_TOP + 3.16·10⁻⁶, the fold
lies 4.16·10⁻⁶ above K_LO, the fold-block curvature is h″ ≥ 0.1315,
sup h″ ≤ −0.1078 on the CONCAVE cells, INC slope ≥ 1.08·10⁻⁵. Above the
run the chart has 16 cells whose gains lie above K_TOP (one INC cell and 15
OUTSIDE cells) and 61 EXCLUDED cells up to δ = 0.1101.

## 7o. Corollary W-U8: W below E_z = 21523/50000 (COMPUTER-ASSISTED CERTIFIED)

**Corollary W-U8.** Let U₈ = B12 ∪ B11 ∪ B10 ∪ B9 ∪ B8 ∪ B2 ∪ B3 ∪ B4 =
[2/5, 23/50] × [429/1000, 21523/50000].

1. For every (E_y, E_z) ∈ U₈ the classification of Theorem W1, items 1–3,
   holds for every κ ∈ [K_LO(E_z), 1622597/312500], where K_LO = 5.192241
   for E_z ≤ 4291/10⁴ and as in Corollary W-U7 for E_z ≥ 4291/10⁴.
2. The fold surfaces of the eight boxes are one function κ_F on U₈, C¹ in
   E_z across the seven faces, with κ_F(E_y, 4291/10⁴) ∈ [5.192250927612,
   5.192250989129] and the face enclosures of Corollary W-U7 at the other
   faces;
3. on U₈: κ_F ∈ [5.192245168379, 5.192301801454], dκ_F/dE_z ∈
   [0.015391878862, 0.061404848795], κ_H − κ_F ∈ [5.89085369·10⁻⁶,
   6.25239279·10⁻⁵] and e_H − e_F ∈ [6.00483041781·10⁻⁶,
   6.37179069250·10⁻⁵], strictly positive
   (`union/union_B12_B11_B10_B9_B8_B2_B3_B4.json`).

*Proof.* As for Corollary W-U3, with `wunion.py B12 B11 B10 B9 B8 B2 B3 B4`. ∎

U₈ reaches the lower end E_z = 429/1000 of the Proposition W box, so the
classification is certified on [2/5, 23/50] × [429/1000, 21523/50000], 73 %
of the E_z range of W; the remaining part (21523/50000, 431/1000] lies
toward the Bautin width. The face enclosure at 4291/10⁴ has width
≈ 6.2·10⁻⁸. The 48 corruptions of `negative_tests_union.py B12 B11 B10 B9 B8
B2 B3 B4` are rejected.

## 7p. Theorem W13: the box B13 above B4 (COMPUTER-ASSISTED CERTIFIED)

B13 = [2/5, 23/50] × [21523/50000, 21529/50000] = [2/5, 23/50] ×
[0.43046, 0.43058] continues toward the Bautin width with the relative width
of B3 and B4 (E_z range 1.2·10⁻⁴, ρ = 1.2·10⁻⁴/(E_B − 0.43046) ≈ 0.19). Its
κ-slab is [K_LO, K_TOP] = [51923/10⁴, 1622597/312500] = [5.1923, 5.1923104];
K_LO was chosen below κ_F(E_y, 21523/50000) ≥ 5.192298483803 +
0.015391·1.6·10⁻⁴ ≥ 5.19230093 (B4 face and slope bounds), the fold surface
increasing in E_z; the B13 chart itself certifies κ_F > K_LO. Default chart top
D_EXT = 0.0721411248721, fold block [205/10⁴, 290/10⁴], three cone parts.
Conditional only on the B13 ledgers passing `wassemble.py`
(`box_B13/assembly.json`) and the complete replays listed in `REPORT.md` §8.

**Theorem W13.** There is a function κ_F : B13 → ℝ with

    5.192301774124 ≤ κ_F(E_y, E_z) ≤ 5.192303784328     (exact rationals in box_B13/assembly.json)

such that items 1–3 of Theorem W1 hold verbatim for every (E_y, E_z) ∈ B13
and every κ ∈ [K_LO, K_TOP] of B13, with these changes: the chart run is
[0, 1/25] with label word CONCAVE0 CONCAVE¹⁵ DEC⁵³ CONVEX⁴⁵ INC³⁴,
h(1/25) > K_TOP, and δ_F(E_y, E_z) ∈ [218909/10⁷, 0.0275000000001] =
[0.0218909, 0.0275]. Moreover

4. κ_F is C¹ in E_z with dκ_F/dE_z ∈ [0.012873808273, 0.020336343179], and
   κ_H(E_y) − κ_F(E_y, E_z) ∈ [3.90798047·10⁻⁶, 5.91818304·10⁻⁶];
5. e_F ∈ [5.29293866450, 5.29307493573], e_H ∈ [5.29294468457, 5.29307892179],
   e_H − e_F ∈ [3.98372472935·10⁻⁶, 6.03304188511·10⁻⁶],
   de_F/dE_z ∈ [1.10926829811, 1.11896430370],
   de_H/dE_z ∈ [1.09614622219, 1.09823410400],
   d(e_H − e_F)/dE_z ∈ [−0.0228180814886, −0.0110341941180]
   (`box_B13/derived.json`).

*Proof.* As for Theorem W1, with the B13 ledgers: 448 exterior strips and
335 physical cells on [Y_B, 7.927858875128], all EXCLUDED; zone P− cone on
three κ sub-slabs (299 knots on each side); chart of 213 cells on
[0, 0.0721411248721]; 185 joins between consecutive unique cells; trace and
determinant bounds on the 80 CONVEX and INC chart cells. The 15 CONCAVE
cells follow the CONCAVE0 cell without gap, so Lemma U (§6) applies.
Stability as in W1 (det B̃ ≥ 0.2626; tr DP ≥ 0.6181, det DP ≤ 0.3542). ∎

Margins (`box_B13/margins.json`): DEC slope ≤ −3.42·10⁻⁷, the run ends with
h − K_TOP ≥ 6.14·10⁻⁷, the OUTSIDE gains are ≥ K_TOP + 2.57·10⁻⁷, the fold
lies 1.77·10⁻⁶ above K_LO, the fold-block curvature is h″ ≥ 0.00545,
sup h″ ≤ −0.00186 on the CONCAVE cells, INC slope ≥ 4.64·10⁻⁶, and
h″ ∈ [−0.0472, −0.0209] on the Hopf cell. The chart needed two halvings
of its initial cells just past the CONCAVE cells (δ ∈ [0.0018, 0.0043],
where the slope and the curvature are both small) and three just below the
fold (δ ∈ [0.0203, 0.025], down to width 1.25·10⁻⁴): there the curvature
enclosure of a cell of width 5·10⁻⁴ is about 0.49 wide against a curvature
of about 0.04. Above the run the chart has 39 cells whose gains lie above
K_TOP (one INC cell and 38 OUTSIDE cells) and 26 EXCLUDED cells.

## 7q. Corollary W-U9: W below E_z = 21529/50000 (COMPUTER-ASSISTED CERTIFIED)

**Corollary W-U9.** Let U₉ = B12 ∪ B11 ∪ B10 ∪ B9 ∪ B8 ∪ B2 ∪ B3 ∪ B4 ∪
B13 = [2/5, 23/50] × [429/1000, 21529/50000].

1. For every (E_y, E_z) ∈ U₉ the classification of Theorem W1, items 1–3,
   holds for every κ ∈ [K_LO(E_z), 1622597/312500], where K_LO = 5.1923 for
   E_z ≥ 21523/50000 and as in Corollary W-U8 for E_z ≤ 21523/50000.
2. The fold surfaces of the nine boxes are one function κ_F on U₉, C¹ in
   E_z across the eight faces, with κ_F(E_y, 21523/50000) ∈
   [5.192301774124, 5.192301801454] and the face enclosures of Corollary
   W-U8 at the other faces;
3. on U₉: κ_F ∈ [5.192245168379, 5.192303784328], dκ_F/dE_z ∈
   [0.012873808273, 0.061404848795], κ_H − κ_F ∈ [3.90798047·10⁻⁶,
   6.25239279·10⁻⁵] and e_H − e_F ∈ [3.98372472935·10⁻⁶,
   6.37179069250·10⁻⁵], strictly positive
   (`union/union_B12_B11_B10_B9_B8_B2_B3_B4_B13.json`).

*Proof.* As for Corollary W-U3, with `wunion.py B12 B11 B10 B9 B8 B2 B3 B4
B13`. ∎

U₉ covers 79 % of the E_z range of W; the remaining part
(21529/50000, 431/1000] lies toward the Bautin width. The 54 corruptions
of `negative_tests_union.py B12 B11 B10 B9 B8 B2 B3 B4 B13` are rejected.

## 7r. Theorem W14: the box B14 above B13 (COMPUTER-ASSISTED CERTIFIED)

B14 = [2/5, 23/50] × [21529/50000, 10767/25000] = [2/5, 23/50] ×
[0.43058, 0.43068] continues with the relative width of B13 (E_z range
10⁻⁴, ρ = 10⁻⁴/(E_B − 0.43058) ≈ 0.19). Its κ-slab is [K_LO, K_TOP] =
[2596151/500000, 1622597/312500] = [5.192302, 5.1923104]; K_LO was chosen
below the B13 face enclosure κ_F(E_y, 21529/50000) ≥ 5.192303770595, the
fold surface increasing in E_z; the B14 chart itself certifies κ_F > K_LO.
Default chart top D_EXT = 0.0721411248721, fold block [185/10⁴, 265/10⁴],
two cone parts. Conditional only on the B14 ledgers passing `wassemble.py`
(`box_B14/assembly.json`) and the complete replays listed in `REPORT.md` §8.

**Theorem W14.** There is a function κ_F : B14 → ℝ with

    5.192303770595 ≤ κ_F(E_y, E_z) ≤ 5.192305128408     (exact rationals in box_B14/assembly.json)

such that items 1–3 of Theorem W1 hold verbatim for every (E_y, E_z) ∈ B14
and every κ ∈ [K_LO, K_TOP] of B14, with these changes: the chart run is
[0, 73/2000] with label word CONCAVE0 CONCAVE¹⁴ DEC⁵² CONVEX⁴⁰ INC³⁵,
h(73/2000) > K_TOP, and δ_F(E_y, E_z) ∈ [196409/10⁷, 246409/10⁷] =
[0.0196409, 0.0246409]. Moreover

4. κ_F is C¹ in E_z with dκ_F/dE_z ∈ [0.010427611979, 0.016480835553], and
   κ_H(E_y) − κ_F(E_y, E_z) ∈ [2.56390051·10⁻⁶, 3.92171195·10⁻⁶];
5. e_F ∈ [5.29307255889, 5.29318588977], e_H ∈ [5.29307655240, 5.29318850493],
   e_H − e_F ∈ [2.61365900462·10⁻⁶, 3.99790647445·10⁻⁶],
   de_F/dE_z ∈ [1.10771588662, 1.11562764585],
   de_H/dE_z ∈ [1.09708673320, 1.09882714787],
   d(e_H − e_F)/dE_z ∈ [−0.0185409126427, −0.00888873876820]
   (`box_B14/derived.json`).

*Proof.* As for Theorem W1, with the B14 ledgers: 459 exterior strips and
347 physical cells on [Y_B, 7.927858875128], all EXCLUDED; zone P− cone on
two κ sub-slabs (299 knots on each side); chart of 214 cells on
[0, 0.0721411248721]; 182 joins between consecutive unique cells; trace and
determinant bounds on the 77 CONVEX and INC chart cells. The 14 CONCAVE
cells follow the CONCAVE0 cell without gap, so Lemma U (§6) applies.
Stability as in W1 (det B̃ ≥ 0.2626; tr DP ≥ 0.5814, det DP ≤ 0.3844). ∎

Margins (`box_B14/margins.json`; bounds as the exact assembly re-derives
them from the rounded records, §7t): DEC slope ≤ −8.85·10⁻⁷, the run ends
with h − K_TOP ≥ 2.38·10⁻⁷, the OUTSIDE gains are ≥ K_TOP + 4.47·10⁻⁷, the
fold lies 1.77·10⁻⁶ above K_LO, the fold-block curvature is h″ ≥ 4.03·10⁻⁴,
sup h″ ≤ −0.00373 on the CONCAVE cells, INC slope ≥ 5.09·10⁻⁸, and
h″ ∈ [−0.0395, −0.0158] on the Hopf cell. The chart needed one or two
halvings of its initial cells just past the CONCAVE cells (δ ∈ [0.0004,
0.0043]) and three just below the fold (δ ∈ [0.0177, 0.0248], down to width
1.25·10⁻⁴), as for B13; one cell, [0.0247659, 0.025], was first labelled INC
by the cell procedure on a bound the assembly could not re-derive from the
rounded record and was halved afterwards (`FAILED.md` W20). Above the run
the chart has 42 cells whose gains lie above K_TOP (two INC cells and 40
OUTSIDE cells) and 30 EXCLUDED cells.

## 7s. Corollary W-U10: W below E_z = 10767/25000 (COMPUTER-ASSISTED CERTIFIED)

**Corollary W-U10.** Let U₁₀ = B12 ∪ B11 ∪ B10 ∪ B9 ∪ B8 ∪ B2 ∪ B3 ∪ B4 ∪
B13 ∪ B14 = [2/5, 23/50] × [429/1000, 10767/25000].

1. For every (E_y, E_z) ∈ U₁₀ the classification of Theorem W1, items 1–3,
   holds for every κ ∈ [K_LO(E_z), 1622597/312500], where K_LO = 5.192302
   for E_z ≥ 21529/50000 and as in Corollary W-U9 for E_z ≤ 21529/50000.
2. The fold surfaces of the ten boxes are one function κ_F on U₁₀, C¹ in
   E_z across the nine faces, with κ_F(E_y, 21529/50000) ∈
   [5.192303770595, 5.192303784328] and the face enclosures of Corollary
   W-U9 at the other faces;
3. on U₁₀: κ_F ∈ [5.192245168379, 5.192305128408], dκ_F/dE_z ∈
   [0.010427611979, 0.061404848795], κ_H − κ_F ∈ [2.56390051·10⁻⁶,
   6.25239279·10⁻⁵] and e_H − e_F ∈ [2.61365900462·10⁻⁶,
   6.37179069250·10⁻⁵], strictly positive
   (`union/union_B12_B11_B10_B9_B8_B2_B3_B4_B13_B14.json`).

*Proof.* As for Corollary W-U3, with `wunion.py B12 B11 B10 B9 B8 B2 B3 B4
B13 B14`. ∎

U₁₀ covers 84 % of the E_z range of W; the remaining part
(10767/25000, 431/1000] lies toward the Bautin width. The 60 corruptions
of `negative_tests_union.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14` are
rejected.

## 7t. Two kinds of margin

Every strict inequality of a chart label (DEC: h′ < 0; INC: h′ > 0;
CONVEX: h″ > 0; CONCAVE: h″ < 0 on a cell) is decided twice. The cell
procedure (`wchart.py`) decides it on Arb enclosures over the cell and
records them (`h1_cell_bounds`, `h2_cell_bounds`); the exact assembly
(`wassemble.py`) re-derives it in rational arithmetic from the
outward-rounded centre-slope and curvature balls of the record, whose radii
are printed with three digits, and is the acceptance test. The second bound
is weaker, and since `FAILED.md` W20 the cell procedure labels a cell whose
gains meet the slab only if the assembly bound has the required sign.
`margins.json` gives both (`assembly_*` keys). The margins quoted for B1–B4
and B8–B13 in §§7–7q are the cell-procedure bounds; those for B14 are the
assembly bounds, as are those for B15–B25 (§7u, §7w, §7y, §7za, §7zc, §7ze,
§7zg, §7zi, §7zl, §7zn, §7zp). Both kinds are rigorous; the assembly bounds are:

| box | DEC h′ ≤ | INC h′ ≥ | CONVEX h″ ≥ | CONCAVE h″ ≤ |
|---|---|---|---|---|
| B1 | −1.98·10⁻⁷ | 8.91·10⁻⁶ | 0.00524 | – |
| B2 | −2.84·10⁻⁶ | 7.20·10⁻⁶ | 0.0279 | −0.0129 |
| B3 | −1.15·10⁻⁶ | 1.15·10⁻⁵ | 0.0102 | −0.00168 |
| B4 | −9.36·10⁻⁷ | 8.03·10⁻⁶ | 0.00659 | −0.00585 |
| B8 | −1.25·10⁻⁷ | 1.22·10⁻⁵ | 0.0449 | −0.0241 |
| B9 | −4.93·10⁻⁶ | 5.11·10⁻⁶ | 0.0608 | −0.0458 |
| B10 | −3.91·10⁻⁶ | 1.99·10⁻⁵ | 0.0759 | −0.0642 |
| B11 | −9.38·10⁻⁷ | 1.24·10⁻⁵ | 0.0919 | −0.0805 |
| B12 | −2.49·10⁻⁸ | 9.87·10⁻⁶ | 0.131 | −0.107 |
| B13 | −3.26·10⁻⁷ | 3.79·10⁻⁶ | 0.00540 | −0.00185 |
| B14 | −8.85·10⁻⁷ | 5.09·10⁻⁸ | 4.03·10⁻⁴ | −0.00373 |
| B15 | −4.61·10⁻⁸ | 2.50·10⁻⁶ | 3.85·10⁻⁴ | −0.00445 |
| B16 | −3.07·10⁻⁷ | 2.65·10⁻⁶ | 2.88·10⁻⁴ | −0.00682 |
| B17 | −3.39·10⁻⁷ | 1.05·10⁻⁶ | 4.16·10⁻⁴ | −0.00433 |
| B18 | −2.41·10⁻⁷ | 1.82·10⁻⁶ | 1.98·10⁻⁴ | −0.00377 |
| B19 | −1.23·10⁻⁷ | 6.05·10⁻⁷ | 0.00305 | −0.00404 |
| B20 | −5.83·10⁻⁸ | 6.46·10⁻⁷ | 1.19·10⁻⁴ | −0.00160 |
| B21 | −3.46·10⁻⁸ | 8.08·10⁻⁷ | 3.62·10⁻⁵ | −0.00232 |
| B22 | −3.88·10⁻⁸ | 4.93·10⁻⁸ | 1.24·10⁻⁴ | −0.00249 |
| B23 | −3.21·10⁻⁸ | 3.45·10⁻⁸ | 1.88·10⁻⁴ | −0.00128 |
| B24 | −4.30·10⁻⁸ | 4.17·10⁻⁷ | 1.66·10⁻⁴ | −5.81·10⁻⁴ |
| B25 | −7.20·10⁻⁹ | 8.33·10⁻⁸ | 4.95·10⁻⁶ | −3.81·10⁻⁵ |

(the table entries are rounded toward zero, i.e. they are weaker than the
exact assembly bounds). The largest relative differences are in the DEC
slope of B8 (cell procedure −1.02·10⁻⁶) and the INC slope of B14 (cell
procedure 5.46·10⁻⁷).

## 7u. Theorem W15: the box B15 above B14 (COMPUTER-ASSISTED CERTIFIED)

B15 = [2/5, 23/50] × [10767/25000, 10769/25000] = [2/5, 23/50] ×
[0.43068, 0.43076] continues with the relative width of B13 and B14 (E_z
range 8·10⁻⁵, ρ = 8·10⁻⁵/(E_B − 0.43068) ≈ 0.19). Its κ-slab is
[K_LO, K_TOP] = [25961517/5000000, 1622597/312500] = [5.1923034,
5.1923104]; K_LO was chosen below the B14 face enclosure
κ_F(E_y, 10767/25000) ≥ 5.192305118828, the fold surface increasing in E_z;
the B15 chart itself certifies κ_F > K_LO. Default chart top
D_EXT = 0.0721411248721, fold block [165/10⁴, 240/10⁴], two cone parts.
(This block, like the fold blocks of B16–B22, lies below 25/1000 and did
not refine the initial chart grid; the fine fold cells of these boxes came
from the halvings of OPEN cells, `FAILED.md` W24. For B4, B13 and B14 the
part of the block below 25/1000 was not refined either.)
Conditional only on the B15 ledgers passing `wassemble.py`
(`box_B15/assembly.json`) and the complete replays listed in `REPORT.md` §8.

**Theorem W15.** There is a function κ_F : B15 → ℝ with

    5.192305118828 ≤ κ_F(E_y, E_z) ≤ 5.192306000835     (exact rationals in box_B15/assembly.json)

such that items 1–3 of Theorem W1 hold verbatim for every (E_y, E_z) ∈ B15
and every κ ∈ [K_LO, K_TOP] of B15, with these changes: the chart run is
[0, 0.0340000000001] with label word CONCAVE0 CONCAVE¹³ DEC⁵² CONVEX⁴⁰
INC²⁷, h(0.0340000000001) > K_TOP, and δ_F(E_y, E_z) ∈ [177659/10⁷,
221409/10⁷] = [0.0177659, 0.0221409]. Moreover

4. κ_F is C¹ in E_z with dκ_F/dE_z ∈ [0.008633833146, 0.013416888953], and
   κ_H(E_y) − κ_F(E_y, E_z) ∈ [1.69147271·10⁻⁶, 2.57347963·10⁻⁶];
5. e_F ∈ [5.29318394507, 5.29327446228], e_H ∈ [5.29318656767, 5.29327618336],
   e_H − e_F ∈ [1.72433553177·10⁻⁶, 2.62352294549·10⁻⁶],
   de_F/dE_z ∈ [1.10668902101, 1.11295809236],
   de_H/dE_z ∈ [1.09788799099, 1.09928065912],
   d(e_H − e_F)/dE_z ∈ [−0.0150701013555, −0.00740836190373]
   (`box_B15/derived.json`).

*Proof.* As for Theorem W1, with the B15 ledgers: 472 exterior strips and
371 physical cells on [Y_B, 7.927858875128], all EXCLUDED; zone P− cone on
two κ sub-slabs (299 knots on each side); chart of 210 cells on
[0, 0.0721411248721]; 175 joins between consecutive unique cells; trace and
determinant bounds on the 68 CONVEX and INC chart cells. The 13 CONCAVE
cells follow the CONCAVE0 cell without gap, so Lemma U (§6) applies.
Stability as in W1 (det B̃ ≥ 0.2626; tr DP ≥ 0.5200, det DP ≤ 0.4345). ∎

Margins (`box_B15/margins.json`; label inequalities as the exact assembly
re-derives them, §7t): DEC slope ≤ −4.61·10⁻⁸, the run ends with
h − K_TOP ≥ 5.56·10⁻⁷, the OUTSIDE gains are ≥ K_TOP + 3.11·10⁻⁸, the fold
lies 1.71·10⁻⁶ above K_LO, the fold-block curvature is h″ ≥ 3.85·10⁻⁴,
sup h″ ≤ −0.00445 on the CONCAVE cells, INC slope ≥ 2.50·10⁻⁶, and
h″ ∈ [−0.0330, −0.0119] on the Hopf cell. The chart needed one halving of
its initial cells just past the CONCAVE cells (δ ∈ [0.0011, 0.0043]) and
three just below the fold (δ ∈ [0.0152, 0.0233], down to width
1.25·10⁻⁴), as for B13 and B14; no label had to be withdrawn by the check
of `FAILED.md` W20. Above the run the chart has 44 cells whose gains lie
above K_TOP (one INC cell and 43 OUTSIDE cells) and 33 EXCLUDED cells. The
OUTSIDE margin, 3.11·10⁻⁸, is that of the first OUTSIDE cell,
[0.0345, 0.035], whose gain enclosure happens to begin just above K_TOP; the
next cell has margin 6.27·10⁻⁷. It reflects where the fixed cell grid
crosses the slab top rather than a trend: in B13 and B14 the thinnest
OUTSIDE cell is in the same position (2.57·10⁻⁷, 4.47·10⁻⁷).

## 7v. Corollary W-U11: W below E_z = 10769/25000 (COMPUTER-ASSISTED CERTIFIED)

**Corollary W-U11.** Let U₁₁ = B12 ∪ B11 ∪ B10 ∪ B9 ∪ B8 ∪ B2 ∪ B3 ∪ B4 ∪
B13 ∪ B14 ∪ B15 = [2/5, 23/50] × [429/1000, 10769/25000].

1. For every (E_y, E_z) ∈ U₁₁ the classification of Theorem W1, items 1–3,
   holds for every κ ∈ [K_LO(E_z), 1622597/312500], where K_LO = 5.1923034
   for E_z ≥ 10767/25000 and as in Corollary W-U10 for E_z ≤ 10767/25000.
2. The fold surfaces of the eleven boxes are one function κ_F on U₁₁, C¹ in
   E_z across the ten faces, with κ_F(E_y, 10767/25000) ∈
   [5.192305118828, 5.192305128408] and the face enclosures of Corollary
   W-U10 at the other faces;
3. on U₁₁: κ_F ∈ [5.192245168379, 5.192306000835], dκ_F/dE_z ∈
   [0.008633833146, 0.061404848795], κ_H − κ_F ∈ [1.69147271·10⁻⁶,
   6.25239279·10⁻⁵] and e_H − e_F ∈ [1.72433553177·10⁻⁶,
   6.37179069250·10⁻⁵], strictly positive
   (`union/union_B12_B11_B10_B9_B8_B2_B3_B4_B13_B14_B15.json`).

*Proof.* As for Corollary W-U3, with `wunion.py B12 B11 B10 B9 B8 B2 B3 B4
B13 B14 B15`. ∎

U₁₁ covers 88 % of the E_z range of W; the remaining part
(10769/25000, 431/1000] lies toward the Bautin width. The 66 corruptions
of `negative_tests_union.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15` are
rejected.

## 7w. Theorem W16: the box B16 above B15 (COMPUTER-ASSISTED CERTIFIED)

B16 = [2/5, 23/50] × [10769/25000, 21541/50000] = [2/5, 23/50] ×
[0.43076, 0.43082] continues toward the Bautin width with a slightly
smaller relative width (E_z range 6·10⁻⁵, ρ = 6·10⁻⁵/(E_B − 0.43076) ≈
0.17). Its κ-slab is [K_LO, K_TOP] = [25961521/5000000, 1622597/312500] =
[5.1923042, 5.1923104]; K_LO was chosen below κ_F(E_y, 10769/25000) ≥
5.192305118828 + 0.008633·8·10⁻⁵ ≥ 5.1923058 (B15 face and slope bounds);
the B16 chart itself certifies κ_F > K_LO. Default chart top
D_EXT = 0.0721411248721, fold block [150/10⁴, 220/10⁴], two cone parts.
Conditional only on the B16 ledgers passing `wassemble.py`
(`box_B16/assembly.json`) and the complete replays listed in `REPORT.md` §8.

**Theorem W16.** There is a function κ_F : B16 → ℝ with

    5.192305993806 ≤ κ_F(E_y, E_z) ≤ 5.192306536519     (exact rationals in box_B16/assembly.json)

such that items 1–3 of Theorem W1 hold verbatim for every (E_y, E_z) ∈ B16
and every κ ∈ [K_LO, K_TOP] of B16, with these changes: the chart run is
[0, 0.0315000000001] with label word CONCAVE0 CONCAVE¹¹ DEC⁵³ CONVEX³⁷
INC²⁸, h(0.0315000000001) > K_TOP, and δ_F(E_y, E_z) ∈ [81017/5000000,
197659/10⁷] = [0.0162034, 0.0197659]. Moreover

4. κ_F is C¹ in E_z with dκ_F/dE_z ∈ [0.007216271290, 0.010778912422], and
   κ_H(E_y) − κ_F(E_y, E_z) ∈ [1.15578885·10⁻⁶, 1.69850106·10⁻⁶];
5. e_F ∈ [5.29327292735, 5.29334072774], e_H ∈ [5.29327465589, 5.29334191238],
   e_H − e_F ∈ [1.17826373681·10⁻⁶, 1.73155124067·10⁻⁶],
   de_F/dE_z ∈ [1.10590619403, 1.11058307125],
   de_H/dE_z ∈ [1.09854995831, 1.09959466384],
   d(e_H − e_F)/dE_z ∈ [−0.0120331129220, −0.00631153021089]
   (`box_B16/derived.json`).

*Proof.* As for Theorem W1, with the B16 ledgers: 481 exterior strips and
430 physical cells on [Y_B, 7.927858875128], all EXCLUDED; zone P− cone on
two κ sub-slabs (299 knots on each side); chart of 212 cells on
[0, 0.0721411248721]; 174 joins between consecutive unique cells; trace and
determinant bounds on the 67 CONVEX and INC chart cells. The 11 CONCAVE
cells follow the CONCAVE0 cell without gap, so Lemma U (§6) applies.
Stability as in W1 (det B̃ ≥ 0.2626; tr DP ≥ 0.4688, det DP ≤ 0.4762). ∎

Margins (`box_B16/margins.json`; label inequalities as the exact assembly
re-derives them, §7t): DEC slope ≤ −3.07·10⁻⁷, the run ends with
h − K_TOP ≥ 3.20·10⁻⁷, the OUTSIDE gains are ≥ K_TOP + 2.39·10⁻⁷, the fold
lies 1.79·10⁻⁶ above K_LO, the fold-block curvature is h″ ≥ 2.88·10⁻⁴,
sup h″ ≤ −0.00682 on the CONCAVE cells, INC slope ≥ 2.65·10⁻⁶, and
h″ ∈ [−0.0277, −0.00912] on the Hopf cell. The chart needed halvings just
past the CONCAVE cells (δ ∈ [0.0002, 0.0048], down to width 5.95·10⁻⁵,
finer than in B13–B15) and three rounds just below the fold
(δ ∈ [0.0132, 0.0213], down to width 1.25·10⁻⁴). The label check of
`FAILED.md` W20 withdrew one label: the cell [0.0002382, 0.0002977] had a
cell-procedure slope bound ≤ −1.9·10⁻⁹, but the bound re-derived from its
rounded record is +6.2·10⁻¹⁰; the cell was halved into two certified DEC
cells. Above the run the chart has 46 cells whose gains lie above K_TOP
(two INC cells and 44 OUTSIDE cells) and 36 EXCLUDED cells.

## 7x. Corollary W-U12: W below E_z = 21541/50000 (COMPUTER-ASSISTED CERTIFIED)

**Corollary W-U12.** Let U₁₂ = B12 ∪ B11 ∪ B10 ∪ B9 ∪ B8 ∪ B2 ∪ B3 ∪ B4 ∪
B13 ∪ B14 ∪ B15 ∪ B16 = [2/5, 23/50] × [429/1000, 21541/50000].

1. For every (E_y, E_z) ∈ U₁₂ the classification of Theorem W1, items 1–3,
   holds for every κ ∈ [K_LO(E_z), 1622597/312500], where K_LO = 5.1923042
   for E_z ≥ 10769/25000 and as in Corollary W-U11 for E_z ≤ 10769/25000.
2. The fold surfaces of the twelve boxes are one function κ_F on U₁₂, C¹ in
   E_z across the eleven faces, with κ_F(E_y, 10769/25000) ∈
   [5.192305993806, 5.192306000835] and the face enclosures of Corollary
   W-U11 at the other faces;
3. on U₁₂: κ_F ∈ [5.192245168379, 5.192306536519], dκ_F/dE_z ∈
   [0.007216271290, 0.061404848795], κ_H − κ_F ∈ [1.15578885·10⁻⁶,
   6.25239279·10⁻⁵] and e_H − e_F ∈ [1.17826373681·10⁻⁶,
   6.37179069250·10⁻⁵], strictly positive
   (`union/union_B12_B11_B10_B9_B8_B2_B3_B4_B13_B14_B15_B16.json`).

*Proof.* As for Corollary W-U3, with `wunion.py B12 B11 B10 B9 B8 B2 B3 B4
B13 B14 B15 B16`. ∎

U₁₂ covers 91 % of the E_z range of W; the remaining part
(21541/50000, 431/1000] lies toward the Bautin width. The 72 corruptions
of `negative_tests_union.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15 B16` are
rejected.

## 7y. Theorem W17: the box B17 above B16 (COMPUTER-ASSISTED CERTIFIED)

B17 = [2/5, 23/50] × [21541/50000, 43087/100000] = [2/5, 23/50] ×
[0.43082, 0.43087] continues toward the Bautin width (E_z range 5·10⁻⁵,
ρ = 5·10⁻⁵/(E_B − 0.43082) ≈ 0.17). Its κ-slab is [K_LO, K_TOP] =
[51923047/10⁷, 1622597/312500] = [5.1923047, 5.1923104]; K_LO was chosen
below κ_F(E_y, 21541/50000) ≥ 5.192305993806 + 0.0072·6·10⁻⁵ ≥ 5.1923064
(B16 face and slope bounds); the B17 chart itself certifies κ_F > K_LO.
Default chart top D_EXT = 0.0721411248721, fold block [135/10⁴, 205/10⁴],
two cone parts. Conditional only on the B17 ledgers passing `wassemble.py`
(`box_B17/assembly.json`) and the complete replays listed in `REPORT.md` §8.

**Theorem W17.** There is a function κ_F : B17 → ℝ with

    5.192306531531 ≤ κ_F(E_y, E_z) ≤ 5.192306905355     (exact rationals in box_B17/assembly.json)

such that items 1–3 of Theorem W1 hold verbatim for every (E_y, E_z) ∈ B17
and every κ ∈ [K_LO, K_TOP] of B17, with these changes: the chart run is
[0, 0.0295000000001] with label word CONCAVE0 CONCAVE¹¹ DEC⁵⁴ CONVEX⁴⁰
INC²⁹, h(0.0295000000001) > K_TOP, and δ_F(E_y, E_z) ∈ [73517/5000000,
178909/10⁷] = [0.0147034, 0.0178909]. Moreover

4. κ_F is C¹ in E_z with dκ_F/dE_z ∈ [0.005967643314, 0.008890296829], and
   κ_H(E_y) − κ_F(E_y, E_z) ∈ [7.86953593·10⁻⁷, 1.16077662·10⁻⁶];
5. e_F ∈ [5.29333952064, 5.29339598125], e_H ∈ [5.29334070528, 5.29339678591],
   e_H − e_F ∈ [8.02266305001·10⁻⁷, 1.18337577913·10⁻⁶],
   de_F/dE_z ∈ [1.10510392555, 1.10895435555],
   de_H/dE_z ∈ [1.09902040846, 1.09989113921],
   d(e_H − e_F)/dE_z ∈ [−0.00993394707267, −0.00521278636365]
   (`box_B17/derived.json`).

*Proof.* As for Theorem W1, with the B17 ledgers: 487 exterior strips and
499 physical cells on [Y_B, 7.927858875128], all EXCLUDED; zone P− cone on
two κ sub-slabs (299 knots on each side); chart of 221 cells on
[0, 0.0721411248721]; 180 joins between consecutive unique cells; trace and
determinant bounds on the 72 CONVEX and INC chart cells. The 11 CONCAVE
cells follow the CONCAVE0 cell without gap, so Lemma U (§6) applies.
Stability as in W1 (det B̃ ≥ 0.2626; tr DP ≥ 0.4204, det DP ≤ 0.5157). ∎

Margins (`box_B17/margins.json`; label inequalities as the exact assembly
re-derives them, §7t): DEC slope ≤ −3.39·10⁻⁷, the run ends with
h − K_TOP ≥ 9.05·10⁻⁸, the OUTSIDE gains are ≥ K_TOP + 3.59·10⁻⁷, the fold
lies 1.83·10⁻⁶ above K_LO, the fold-block curvature is h″ ≥ 4.16·10⁻⁴,
sup h″ ≤ −0.00433 on the CONCAVE cells, INC slope ≥ 1.05·10⁻⁶, and
h″ ∈ [−0.0239, −0.00649] on the Hopf cell. The chart needed halvings just
past the CONCAVE cells (δ ∈ [0.0011, 0.0063], down to width 2.84·10⁻⁴)
and four rounds near the fold (δ ∈ [0.0107, 0.0198]); the fold-block
cells at δ ∈ [0.0146, 0.0165] needed width 6.25·10⁻⁵, half the width that
sufficed in B13–B16. The label check of `FAILED.md` W20 withdrew no label.
Above the run the chart has 47 cells whose gains lie above K_TOP (three
INC cells and 44 OUTSIDE cells) and 39 EXCLUDED cells.

## 7z. Corollary W-U13: W below E_z = 43087/100000 (COMPUTER-ASSISTED CERTIFIED)

**Corollary W-U13.** Let U₁₃ = B12 ∪ B11 ∪ B10 ∪ B9 ∪ B8 ∪ B2 ∪ B3 ∪ B4 ∪
B13 ∪ B14 ∪ B15 ∪ B16 ∪ B17 = [2/5, 23/50] × [429/1000, 43087/100000].

1. For every (E_y, E_z) ∈ U₁₃ the classification of Theorem W1, items 1–3,
   holds for every κ ∈ [K_LO(E_z), 1622597/312500], where K_LO = 5.1923047
   for E_z ≥ 21541/50000 and as in Corollary W-U12 for E_z ≤ 21541/50000.
2. The fold surfaces of the thirteen boxes are one function κ_F on U₁₃, C¹
   in E_z across the twelve faces, with κ_F(E_y, 21541/50000) ∈
   [5.192306531531, 5.192306536519] and the face enclosures of Corollary
   W-U12 at the other faces;
3. on U₁₃: κ_F ∈ [5.192245168379, 5.192306905355], dκ_F/dE_z ∈
   [0.005967643314, 0.061404848795], κ_H − κ_F ∈ [7.86953593·10⁻⁷,
   6.25239279·10⁻⁵] and e_H − e_F ∈ [8.02266305001·10⁻⁷,
   6.37179069250·10⁻⁵], strictly positive
   (`union/union_B12_B11_B10_B9_B8_B2_B3_B4_B13_B14_B15_B16_B17.json`).

*Proof.* As for Corollary W-U3, with `wunion.py B12 B11 B10 B9 B8 B2 B3 B4
B13 B14 B15 B16 B17`. ∎

U₁₃ covers 93 % of the E_z range of W; the remaining part
(43087/100000, 431/1000] lies toward the Bautin width. The 78 corruptions
of `negative_tests_union.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15 B16 B17`
are rejected.

## 7za. Theorem W18: the box B18 above B17 (COMPUTER-ASSISTED CERTIFIED)

B18 = [2/5, 23/50] × [43087/100000, 43091/100000] = [2/5, 23/50] ×
[0.43087, 0.43091] continues toward the Bautin width (E_z range 4·10⁻⁵,
ρ = 4·10⁻⁵/(E_B − 0.43087) ≈ 0.17). Its κ-slab is [K_LO, K_TOP] =
[51923051/10⁷, 1622597/312500] = [5.1923051, 5.1923104]; K_LO was chosen
below κ_F(E_y, 43087/100000) ≥ 5.192306531531 + 0.0059·5·10⁻⁵ ≥ 5.1923068
(B17 face and slope bounds); the B18 chart itself certifies κ_F > K_LO.
Default chart top D_EXT = 0.0721411248721, fold block [120/10⁴, 190/10⁴],
two cone parts. Conditional only on the B18 ledgers passing `wassemble.py`
(`box_B18/assembly.json`) and the complete replays listed in `REPORT.md` §8.

**Theorem W18.** There is a function κ_F : B18 → ℝ with

    5.192306902055 ≤ κ_F(E_y, E_z) ≤ 5.192307149494     (exact rationals in box_B18/assembly.json)

such that items 1–3 of Theorem W1 hold verbatim for every (E_y, E_z) ∈ B18
and every κ ∈ [K_LO, K_TOP] of B18, with these changes: the chart run is
[0, 0.0280000000001] with label word CONCAVE0 CONCAVE¹⁰ DEC⁶⁰ CONVEX⁴²
INC²⁹, h(0.0280000000001) > K_TOP, and δ_F(E_y, E_z) ∈ [133909/10⁷,
162659/10⁷] = [0.0133909, 0.0162659]. Moreover

4. κ_F is C¹ in E_z with dκ_F/dE_z ∈ [0.004968285947, 0.007392491223], and
   κ_H(E_y) − κ_F(E_y, E_z) ∈ [5.42814058·10⁻⁷, 7.90252594·10⁻⁷];
5. e_F ∈ [5.29339499021, 5.29344011848], e_H ∈ [5.29339578742, 5.29344066983],
   e_H − e_F ∈ [5.53382007834·10⁻⁷, 8.05644706247·10⁻⁷],
   de_F/dE_z ∈ [1.10448602388, 1.10765421564],
   de_H/dE_z ∈ [1.09942117891, 1.10011785292],
   d(e_H − e_F)/dE_z ∈ [−0.00823303670412, −0.00436817097575]
   (`box_B18/derived.json`).

*Proof.* As for Theorem W1, with the B18 ledgers: 494 exterior strips and
511 physical cells on [Y_B, 7.927858875128], all EXCLUDED; zone P− cone on
two κ sub-slabs (299 knots on each side); chart of 231 cells on
[0, 0.0721411248721]; 187 joins between consecutive unique cells; trace and
determinant bounds on the 74 CONVEX and INC chart cells. The 10 CONCAVE
cells follow the CONCAVE0 cell without gap, so Lemma U (§6) applies.
Stability as in W1 (det B̃ ≥ 0.2626; tr DP ≥ 0.3608, det DP ≤ 0.5647). ∎

Margins (`box_B18/margins.json`; label inequalities as the exact assembly
re-derives them, §7t): DEC slope ≤ −2.41·10⁻⁷, the run ends with
h − K_TOP ≥ 5.77·10⁻⁸, the OUTSIDE gains are ≥ K_TOP + 2.15·10⁻⁷, the fold
lies 1.80·10⁻⁶ above K_LO, the fold-block curvature is h″ ≥ 1.98·10⁻⁴,
sup h″ ≤ −0.00377 on the CONCAVE cells, INC slope ≥ 1.82·10⁻⁶, and
h″ ∈ [−0.0208, −0.00437] on the Hopf cell. The chart needed halvings past
the CONCAVE cells over a longer stretch than in B17 (δ ∈ [0.0011, 0.0103],
down to width 2.84·10⁻⁴) and four rounds near the fold
(δ ∈ [0.0103, 0.0183]); as in B17 the fold-block cells next to the fold
(δ ∈ [0.0135, 0.0158]) needed width 6.25·10⁻⁵. The label check of
`FAILED.md` W20 withdrew no label. Above the run the chart has 46 cells
whose gains lie above K_TOP (three INC cells and 43 OUTSIDE cells) and 43
EXCLUDED cells.

## 7zb. Corollary W-U14: W below E_z = 43091/100000 (COMPUTER-ASSISTED CERTIFIED)

**Corollary W-U14.** Let U₁₄ = B12 ∪ B11 ∪ B10 ∪ B9 ∪ B8 ∪ B2 ∪ B3 ∪ B4 ∪
B13 ∪ B14 ∪ B15 ∪ B16 ∪ B17 ∪ B18 = [2/5, 23/50] × [429/1000,
43091/100000].

1. For every (E_y, E_z) ∈ U₁₄ the classification of Theorem W1, items 1–3,
   holds for every κ ∈ [K_LO(E_z), 1622597/312500], where K_LO = 5.1923051
   for E_z ≥ 43087/100000 and as in Corollary W-U13 for E_z ≤
   43087/100000.
2. The fold surfaces of the fourteen boxes are one function κ_F on U₁₄, C¹
   in E_z across the thirteen faces, with κ_F(E_y, 43087/100000) ∈
   [5.192306902055, 5.192306905355] and the face enclosures of Corollary
   W-U13 at the other faces;
3. on U₁₄: κ_F ∈ [5.192245168379, 5.192307149494], dκ_F/dE_z ∈
   [0.004968285947, 0.061404848795], κ_H − κ_F ∈ [5.42814058·10⁻⁷,
   6.25239279·10⁻⁵] and e_H − e_F ∈ [5.53382007834·10⁻⁷,
   6.37179069250·10⁻⁵], strictly positive
   (`union/union_B12_B11_B10_B9_B8_B2_B3_B4_B13_B14_B15_B16_B17_B18.json`).

*Proof.* As for Corollary W-U3, with `wunion.py B12 B11 B10 B9 B8 B2 B3 B4
B13 B14 B15 B16 B17 B18`. ∎

U₁₄ covers 95 % of the E_z range of W; the remaining part
(43091/100000, 431/1000] lies toward the Bautin width. The 84 corruptions
of `negative_tests_union.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15 B16 B17
B18` are rejected.

## 7zc. Theorem W19: the box B19 above B18 (COMPUTER-ASSISTED CERTIFIED)

B19 = [2/5, 23/50] × [43091/100000, 21547/50000] = [2/5, 23/50] ×
[0.43091, 0.43094] continues toward the Bautin width with a slightly
smaller relative width (E_z range 3·10⁻⁵, ρ = 3·10⁻⁵/(E_B − 0.43091) ≈
0.15). Its κ-slab is [K_LO, K_TOP] = [51923053/10⁷, 1622597/312500] =
[5.1923053, 5.1923104]; K_LO was chosen below κ_F(E_y, 43091/100000) ≥
5.192306902055 + 0.0049·4·10⁻⁵ ≥ 5.1923071 (B18 face and slope bounds);
the B19 chart itself certifies κ_F > K_LO. Default chart top
D_EXT = 0.0721411248721, fold block [105/10⁴, 175/10⁴], two cone parts.
Conditional only on the B19 ledgers passing `wassemble.py`
(`box_B19/assembly.json`) and the complete replays listed in `REPORT.md` §8.

**Theorem W19.** There is a function κ_F : B19 → ℝ with

    5.192307148127 ≤ κ_F(E_y, E_z) ≤ 5.192307302827     (exact rationals in box_B19/assembly.json)

such that items 1–3 of Theorem W1 hold verbatim for every (E_y, E_z) ∈ B19
and every κ ∈ [K_LO, K_TOP] of B19, with these changes: the chart run is
[0, 0.0270000000001] with label word CONCAVE0 CONCAVE⁸ DEC⁶¹ CONVEX³⁶
INC³², h(0.0270000000001) > K_TOP, and δ_F(E_y, E_z) ∈ [123909/10⁷,
146409/10⁷] = [0.0123909, 0.0146409]. Moreover

4. κ_F is C¹ in E_z with dκ_F/dE_z ∈ [0.004266181816, 0.005981715151], and
   κ_H(E_y) − κ_F(E_y, E_z) ∈ [3.89481476·10⁻⁷, 5.44180607·10⁻⁷];
5. e_F ∈ [5.29343932862, 5.29347316181], e_H ∈ [5.29343987996, 5.29347356414],
   e_H − e_F ∈ [3.97067529344·10⁻⁷, 5.54783309452·10⁻⁷],
   de_F/dE_z ∈ [1.10410142044, 1.10637301824],
   de_H/dE_z ∈ [1.09975226222, 1.10027483852],
   d(e_H − e_F)/dE_z ∈ [−0.00662075599764, −0.00382658194208]
   (`box_B19/derived.json`).

*Proof.* As for Theorem W1, with the B19 ledgers: 497 exterior strips and
542 physical cells on [Y_B, 7.927858875128], all EXCLUDED; zone P− cone on
two κ sub-slabs (299 knots on each side); chart of 229 cells on
[0, 0.0721411248721]; 183 joins between consecutive unique cells; trace and
determinant bounds on the 71 CONVEX and INC chart cells. The 8 CONCAVE
cells follow the CONCAVE0 cell without gap, so Lemma U (§6) applies.
Stability as in W1 (det B̃ ≥ 0.2626; tr DP ≥ 0.2853, det DP ≤ 0.6282). ∎

Margins (`box_B19/margins.json`; label inequalities as the exact assembly
re-derives them, §7t): DEC slope ≤ −1.23·10⁻⁷, the run ends with
h − K_TOP ≥ 1.65·10⁻⁷, the OUTSIDE gains are ≥ K_TOP + 2.81·10⁻⁷, the fold
lies 1.84·10⁻⁶ above K_LO, the fold-block curvature is h″ ≥ 0.00305,
sup h″ ≤ −0.00404 on the CONCAVE cells, INC slope ≥ 6.05·10⁻⁷, and
h″ ∈ [−0.0181, −0.00304] on the Hopf cell. The chart needed halvings past
the CONCAVE cells (δ ∈ [0.0009, 0.0093], down to width 2.27·10⁻⁴) and near
the fold (δ ∈ [0.0093, 0.0168]); every one of the 36 fold-block cells has
width 6.25·10⁻⁵ (40 cells of that width in [0.0122659, 0.0147659]), so the
fold-block curvature minimum is not set by a single coarse cell as in
B14–B18. The label check of `FAILED.md` W20 withdrew no label. Above the
run the chart has 46 cells whose gains lie above K_TOP (three INC cells and
43 OUTSIDE cells) and 45 EXCLUDED cells.

## 7zd. Corollary W-U15: W below E_z = 21547/50000 (COMPUTER-ASSISTED CERTIFIED)

**Corollary W-U15.** Let U₁₅ = B12 ∪ B11 ∪ B10 ∪ B9 ∪ B8 ∪ B2 ∪ B3 ∪ B4 ∪
B13 ∪ B14 ∪ B15 ∪ B16 ∪ B17 ∪ B18 ∪ B19 = [2/5, 23/50] × [429/1000,
21547/50000].

1. For every (E_y, E_z) ∈ U₁₅ the classification of Theorem W1, items 1–3,
   holds for every κ ∈ [K_LO(E_z), 1622597/312500], where K_LO = 5.1923053
   for E_z ≥ 43091/100000 and as in Corollary W-U14 for E_z ≤
   43091/100000.
2. The fold surfaces of the fifteen boxes are one function κ_F on U₁₅, C¹
   in E_z across the fourteen faces, with κ_F(E_y, 43091/100000) ∈
   [5.192307148127, 5.192307149494] and the face enclosures of Corollary
   W-U14 at the other faces;
3. on U₁₅: κ_F ∈ [5.192245168379, 5.192307302827], dκ_F/dE_z ∈
   [0.004266181816, 0.061404848795], κ_H − κ_F ∈ [3.89481476·10⁻⁷,
   6.25239279·10⁻⁵] and e_H − e_F ∈ [3.97067529344·10⁻⁷,
   6.37179069250·10⁻⁵], strictly positive
   (`union/union_B12_B11_B10_B9_B8_B2_B3_B4_B13_B14_B15_B16_B17_B18_B19.json`).

*Proof.* As for Corollary W-U3, with `wunion.py B12 B11 B10 B9 B8 B2 B3 B4
B13 B14 B15 B16 B17 B18 B19`. ∎

U₁₅ covers 97 % of the E_z range of W; the remaining part
(21547/50000, 431/1000] lies toward the Bautin width. The 90 corruptions
of `negative_tests_union.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15 B16 B17
B18 B19` are rejected.

## 7ze. Theorem W20: the box B20 above B19 (COMPUTER-ASSISTED CERTIFIED)

B20 = [2/5, 23/50] × [21547/50000, 43097/100000] = [2/5, 23/50] ×
[0.43094, 0.43097] continues toward the Bautin width (E_z range 3·10⁻⁵,
ρ = 3·10⁻⁵/(E_B − 0.43094) ≈ 0.18). Its κ-slab is [K_LO, K_TOP] =
[51923055/10⁷, 1622597/312500] = [5.1923055, 5.1923104]; K_LO was chosen
below κ_F(E_y, 21547/50000) ≥ 5.192307148127 + 0.0042·3·10⁻⁵ ≥ 5.1923072
(B19 face and slope bounds); the B20 chart itself certifies κ_F > K_LO.
Default chart top D_EXT = 0.0721411248721, fold block [90/10⁴, 160/10⁴],
two cone parts. Conditional only on the B20 ledgers passing
`wassemble.py` (`box_B20/assembly.json`) and the complete replays listed in
`REPORT.md` §8.

**Theorem W20.** There is a function κ_F : B20 → ℝ with

    5.192307301624 ≤ κ_F(E_y, E_z) ≤ 5.192307430826     (exact rationals in box_B20/assembly.json)

such that items 1–3 of Theorem W1 hold verbatim for every (E_y, E_z) ∈ B20
and every κ ∈ [K_LO, K_TOP] of B20, with these changes: the chart run is
[0, 0.0260000000001] with label word CONCAVE0 CONCAVE⁹ DEC⁵⁹ CONVEX³⁸
INC³⁴, h(0.0260000000001) > K_TOP, and δ_F(E_y, E_z) ∈ [111409/10⁷,
135159/10⁷] = [0.0111409, 0.0135159]. Moreover

4. κ_F is C¹ in E_z with dκ_F/dE_z ∈ [0.003459331177, 0.005118254515], and
   κ_H(E_y) − κ_F(E_y, E_z) ∈ [2.61481919·10⁻⁷, 3.90683124·10⁻⁷];
5. e_F ∈ [5.29347249115, 5.29350630199], e_H ∈ [5.29347288603, 5.29350657021],
   e_H − e_F ∈ [2.66576546861·10⁻⁷, 3.98297596877·10⁻⁷],
   de_F/dE_z ∈ [1.10348807018, 1.10570199200],
   de_H/dE_z ∈ [1.09996142237, 1.10048403965],
   d(e_H − e_F)/dE_z ∈ [−0.00574056960255, −0.00300403055368]
   (`box_B20/derived.json`).

*Proof.* As for Theorem W1, with the B20 ledgers: 504 exterior strips and
635 physical cells on [Y_B, 7.927858875128], all EXCLUDED; zone P− cone on
two κ sub-slabs (299 knots on each side); chart of 234 cells on
[0, 0.0721411248721]; 188 joins between consecutive unique cells; trace and
determinant bounds on the 75 CONVEX and INC chart cells. The 9 CONCAVE
cells follow the CONCAVE0 cell without gap, so Lemma U (§6) applies.
Stability as in W1 (det B̃ ≥ 0.2626; tr DP ≥ 0.2544, det DP ≤ 0.6559). ∎

Margins (`box_B20/margins.json`; label inequalities as the exact assembly
re-derives them, §7t): DEC slope ≤ −5.83·10⁻⁸, the run ends with
h − K_TOP ≥ 7.10·10⁻⁸, the OUTSIDE gains are ≥ K_TOP + 1.04·10⁻⁷, the fold
lies 1.80·10⁻⁶ above K_LO, the fold-block curvature is h″ ≥ 1.19·10⁻⁴,
sup h″ ≤ −0.00160 on the CONCAVE cells, INC slope ≥ 6.46·10⁻⁷, and
h″ ∈ [−0.0164, −0.00123] on the Hopf cell. The chart needed halvings past
the CONCAVE cells (δ ∈ [0.0009, 0.0088], down to width 2.27·10⁻⁴) and near
the fold (δ ∈ [0.0088, 0.0163]); every one of the 38 fold-block cells has
width 6.25·10⁻⁵, and the curvature minimum is attained in the first of
them, at the lower end of the fold scale. The label check of `FAILED.md`
W20 withdrew no label. Above the run the chart has 48 cells whose gains lie
above K_TOP (three INC cells and 45 OUTSIDE cells) and 45 EXCLUDED cells.

Compared with B19 (ρ ≈ 0.15) every curvature margin is smaller: the Hopf
cell's upper curvature bound moved from −0.00304 to −0.00123 and the
CONCAVE bound from −0.00404 to −0.00160. This is the expected effect of
h″(0) ∝ l1 → 0 at E_B (§9) together with the larger relative width.

## 7zf. Corollary W-U16: W below E_z = 43097/100000 (COMPUTER-ASSISTED CERTIFIED)

**Corollary W-U16.** Let U₁₆ = B12 ∪ B11 ∪ B10 ∪ B9 ∪ B8 ∪ B2 ∪ B3 ∪ B4 ∪
B13 ∪ B14 ∪ B15 ∪ B16 ∪ B17 ∪ B18 ∪ B19 ∪ B20 = [2/5, 23/50] × [429/1000,
43097/100000].

1. For every (E_y, E_z) ∈ U₁₆ the classification of Theorem W1, items 1–3,
   holds for every κ ∈ [K_LO(E_z), 1622597/312500], where K_LO = 5.1923055
   for E_z ≥ 21547/50000 and as in Corollary W-U15 for E_z ≤ 21547/50000.
2. The fold surfaces of the sixteen boxes are one function κ_F on U₁₆, C¹
   in E_z across the fifteen faces, with κ_F(E_y, 21547/50000) ∈
   [5.192307301624, 5.192307302827] and the face enclosures of Corollary
   W-U15 at the other faces;
3. on U₁₆: κ_F ∈ [5.192245168379, 5.192307430826], dκ_F/dE_z ∈
   [0.003459331177, 0.061404848795], κ_H − κ_F ∈ [2.61481919·10⁻⁷,
   6.25239279·10⁻⁵] and e_H − e_F ∈ [2.66576546861·10⁻⁷,
   6.37179069250·10⁻⁵], strictly positive
   (`union/union_B12_B11_B10_B9_B8_B2_B3_B4_B13_B14_B15_B16_B17_B18_B19_B20.json`).

*Proof.* As for Corollary W-U3, with `wunion.py B12 B11 B10 B9 B8 B2 B3 B4
B13 B14 B15 B16 B17 B18 B19 B20`. ∎

U₁₆ covers 98 % of the E_z range of W; the remaining part
(43097/100000, 431/1000] lies toward the Bautin width. The 96 corruptions
of `negative_tests_union.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15 B16 B17
B18 B19 B20` are rejected.

## 7zg. Theorem W21: the box B21 above B20 (COMPUTER-ASSISTED CERTIFIED)

B21 = [2/5, 23/50] × [43097/100000, 43099/100000] = [2/5, 23/50] ×
[0.43097, 0.43099] is the first of the two boxes that cover the remaining
part (43097/100000, 431/1000] of W (E_z range 2·10⁻⁵, ρ = 2·10⁻⁵/(E_B −
0.43097) ≈ 0.15). Its κ-slab is [K_LO, K_TOP] = [51923056/10⁷,
1622597/312500] = [5.1923056, 5.1923104]; K_LO was chosen below
κ_F(E_y, 43097/100000) ≥ 5.192307301624 + 0.0034·3·10⁻⁵ ≥ 5.1923074 (B20
face and slope bounds); the B21 chart itself certifies κ_F > K_LO.
Default chart top D_EXT = 0.0721411248721, fold block [80/10⁴, 150/10⁴],
two cone parts. Conditional only on the B21 ledgers passing
`wassemble.py` (`box_B21/assembly.json`) and the complete replays listed in
`REPORT.md` §8.

**Theorem W21.** There is a function κ_F : B21 → ℝ with

    5.192307430097 ≤ κ_F(E_y, E_z) ≤ 5.192307502086     (exact rationals in box_B21/assembly.json)

such that items 1–3 of Theorem W1 hold verbatim for every (E_y, E_z) ∈ B21
and every κ ∈ [K_LO, K_TOP] of B21, with these changes: the chart run is
[0, 0.0255000000001] with label word CONCAVE0 CONCAVE⁶ DEC⁵⁹ CONVEX³⁰
INC³⁷, h(0.0255000000001) > K_TOP, and δ_F(E_y, E_z) ∈ [103909/10⁷,
121409/10⁷] = [0.0103909, 0.0121409]. Moreover

4. κ_F is C¹ in E_z with dκ_F/dE_z ∈ [0.003028341029, 0.004149372353], and
   κ_H(E_y) − κ_F(E_y, E_z) ∈ [1.90222590·10⁻⁷, 2.62210040·10⁻⁷];
5. e_F ∈ [5.29350573564, 5.29352828121], e_H ∈ [5.29350599641, 5.29352847492],
   e_H − e_F ∈ [1.93930037539·10⁻⁷, 2.67321658536·10⁻⁷],
   de_F/dE_z ∈ [1.10331011501, 1.10480148066],
   de_H/dE_z ∈ [1.10022280923, 1.10057125987],
   d(e_H − e_F)/dE_z ∈ [−0.00457867140908, −0.00273885516251]
   (`box_B21/derived.json`).

*Proof.* As for Theorem W1, with the B21 ledgers: 508 exterior strips and
705 physical cells on [Y_B, 7.927858875128], all EXCLUDED; zone P− cone on
two κ sub-slabs (299 knots on each side); chart of 227 cells on
[0, 0.0721411248721]; 180 joins between consecutive unique cells; trace and
determinant bounds on the 70 CONVEX and INC chart cells. The 6 CONCAVE
cells follow the CONCAVE0 cell without gap, so Lemma U (§6) applies.
Stability as in W1 (det B̃ ≥ 0.2626; tr DP ≥ 0.1850, det DP ≤ 0.7192). ∎

Margins (`box_B21/margins.json`; label inequalities as the exact assembly
re-derives them, §7t): DEC slope ≤ −3.46·10⁻⁸, the run ends with
h − K_TOP ≥ 2.88·10⁻⁷, the OUTSIDE gains are ≥ K_TOP + 3.33·10⁻⁷, the fold
lies 1.83·10⁻⁶ above K_LO, the fold-block curvature is h″ ≥ 3.62·10⁻⁵,
sup h″ ≤ −0.00232 on the CONCAVE cells, INC slope ≥ 8.08·10⁻⁷, and
h″ ∈ [−0.0143, −0.000370] on the Hopf cell [0, 10⁻⁵]. The chart needed
halvings past the CONCAVE cells (δ ∈ [0.0009, 0.0078], down to width
2.27·10⁻⁴) and near the fold (δ ∈ [0.0078, 0.0153]); of the 30 fold-block
cells, 26 have width 6.25·10⁻⁵ and 4 width 3.125·10⁻⁵, the first box to
need fold cells finer than 6.25·10⁻⁵. The label check of `FAILED.md` W20
withdrew one label (the INC cell [0.0147659, 0.0152659], W20). Above the
run the chart has 48 cells whose gains lie above K_TOP (three INC cells and
45 OUTSIDE cells) and 46 EXCLUDED cells.

The upper curvature bound on the Hopf cell continued to rise (B18 −0.00437,
B19 −0.00304, B20 −0.00123, B21 −0.00037), although the box midpoints of
h″ on that cell follow h″ ≈ −58 (E_B − E_z) closely; the excess width of
the enclosure comes from the cell [0, 10⁻⁵] itself: over B21 the half cell
[0, 5·10⁻⁶] gives h″ ∈ [−0.00929, −0.00537] with a Krawczyk box about fifty
times narrower in the gain (`box_B21/logs/hopf_cell_halving_test.json`, a
diagnostic run outside the B21 ledger). The B22 grid therefore starts with
the two halves of [0, 10⁻⁵] (`wchart.py`, HOPF_SPLIT).

## 7zh. Corollary W-U17: W below E_z = 43099/100000 (COMPUTER-ASSISTED CERTIFIED)

**Corollary W-U17.** Let U₁₇ = B12 ∪ B11 ∪ B10 ∪ B9 ∪ B8 ∪ B2 ∪ B3 ∪ B4 ∪
B13 ∪ B14 ∪ B15 ∪ B16 ∪ B17 ∪ B18 ∪ B19 ∪ B20 ∪ B21 = [2/5, 23/50] ×
[429/1000, 43099/100000].

1. For every (E_y, E_z) ∈ U₁₇ the classification of Theorem W1, items 1–3,
   holds for every κ ∈ [K_LO(E_z), 1622597/312500], where K_LO = 5.1923056
   for E_z ≥ 43097/100000 and as in Corollary W-U16 for E_z ≤
   43097/100000.
2. The fold surfaces of the seventeen boxes are one function κ_F on U₁₇,
   C¹ in E_z across the sixteen faces, with κ_F(E_y, 43097/100000) ∈
   [5.192307430097, 5.192307430826] and the face enclosures of Corollary
   W-U16 at the other faces;
3. on U₁₇: κ_F ∈ [5.192245168379, 5.192307502086], dκ_F/dE_z ∈
   [0.003028341029, 0.061404848795], κ_H − κ_F ∈ [1.90222590·10⁻⁷,
   6.25239279·10⁻⁵] and e_H − e_F ∈ [1.93930037539·10⁻⁷,
   6.37179069250·10⁻⁵], strictly positive
   (`union/union_B12_B11_B10_B9_B8_B2_B3_B4_B13_B14_B15_B16_B17_B18_B19_B20_B21.json`).

*Proof.* As for Corollary W-U3, with `wunion.py B12 B11 B10 B9 B8 B2 B3 B4
B13 B14 B15 B16 B17 B18 B19 B20 B21`. ∎

U₁₇ covers 99 % of the E_z range of W; the remaining part
(43099/100000, 431/1000] is the box B22. The 102 corruptions of
`negative_tests_union.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15 B16 B17 B18
B19 B20 B21` are rejected.

## 7zi. Theorem W22: the box B22 at the top of W (COMPUTER-ASSISTED CERTIFIED)

B22 = [2/5, 23/50] × [43099/100000, 431/1000] = [2/5, 23/50] ×
[0.43099, 0.431] is the last box of W (E_z range 10⁻⁵, ρ = 10⁻⁵/(E_B −
0.43099) ≈ 0.09). Its κ-slab is [K_LO, K_TOP] = [51923057/10⁷,
1622597/312500] = [5.1923057, 5.1923104]; K_LO was chosen below
κ_F(E_y, 43099/100000) ≥ 5.192307430097 + 0.0030·2·10⁻⁵ ≥ 5.1923074 (B21
lower and slope bounds); the B22 chart itself certifies κ_F > K_LO.
Default chart top D_EXT = 0.0721411248721, fold block [75/10⁴, 140/10⁴],
two cone parts; the chart grid starts with the two halves [0, 5·10⁻⁶] and
[5·10⁻⁶, 10⁻⁵] of the Hopf cell of the earlier boxes (`wchart.py`,
HOPF_SPLIT; §7zg). Conditional only on the B22 ledgers passing
`wassemble.py` (`box_B22/assembly.json`) and the complete replays listed in
`REPORT.md` §8.

**Theorem W22.** There is a function κ_F : B22 → ℝ with

    5.192307501714 ≤ κ_F(E_y, E_z) ≤ 5.192307533511     (exact rationals in box_B22/assembly.json)

such that items 1–3 of Theorem W1 hold verbatim for every (E_y, E_z) ∈ B22
and every κ ∈ [K_LO, K_TOP] of B22, with these changes: the Hopf cell is
[0, 5·10⁻⁶], the chart run is [0, 0.0247659] with label word CONCAVE0
CONCAVE³ DEC⁶³ CONVEX¹⁵ INC³⁸, h(0.0247659) > K_TOP, and
δ_F(E_y, E_z) ∈ [6299/625000, 110159/10⁷] = [0.0100784, 0.0110159].
Moreover

4. κ_F is C¹ in E_z with dκ_F/dE_z ∈ [0.002840265083, 0.003429297542], and
   κ_H(E_y) − κ_F(E_y, E_z) ∈ [1.58797509·10⁻⁷, 1.90593619·10⁻⁷];
5. e_F ∈ [5.29352792347, 5.29353921121], e_H ∈ [5.29352810974, 5.29353937512],
   e_H − e_F ∈ [1.61893156739·10⁻⁷, 1.94309521146·10⁻⁷],
   de_F/dE_z ∈ [1.10331007410, 1.10408487704],
   de_H/dE_z ∈ [1.10041447914, 1.10058875383],
   d(e_H − e_F)/dE_z ∈ [−0.00367039788129, −0.00272132028746]
   (`box_B22/derived.json`).

*Proof.* As for Theorem W1, with the B22 ledgers: 508 exterior strips and
759 physical cells on [Y_B, 7.927858875128], all EXCLUDED; zone P− cone on
two κ sub-slabs (299 knots on each side); chart of 216 cells on
[0, 0.0721411248721]; 168 joins between consecutive unique cells; trace and
determinant bounds on the 56 CONVEX and INC chart cells. The
Hopf-cell argument of Theorem W1 uses only that h′(0) = 0 and h″ < 0 on the
first chart cell, whatever its length; the 3 CONCAVE cells follow it
without gap, so Lemma U (§6) applies. Stability as in W1 (det B̃ ≥ 0.2627;
tr DP ≥ 0.1000, det DP ≤ 0.7991). ∎

Margins (`box_B22/margins.json`; label inequalities as the exact assembly
re-derives them, §7t): DEC slope ≤ −3.88·10⁻⁸, the run ends with
h − K_TOP ≥ 1.77·10⁻⁷, the OUTSIDE gains are ≥ K_TOP + 3.48·10⁻⁹, the fold
lies 1.80·10⁻⁶ above K_LO, the fold-block curvature is h″ ≥ 1.24·10⁻⁴,
sup h″ ≤ −0.00249 on the CONCAVE cells, INC slope ≥ 4.93·10⁻⁸, and
h″ ∈ [−0.00791, −0.00500] on the Hopf cell [0, 5·10⁻⁶]. The chart needed
halvings past the CONCAVE cells (δ ∈ [0.0009, 0.0073], down to width
2.27·10⁻⁴) and near the fold (δ ∈ [0.0073, 0.0143], down to width
1.25·10⁻⁴); all 15 fold-block cells have width 6.25·10⁻⁵. The label check
of `FAILED.md` W20 withdrew no label. Above the run the chart has 49 cells
whose gains lie above K_TOP (one OUTSIDE cell, three INC cells and 45
OUTSIDE cells, in this order) and 47 EXCLUDED cells; the OUTSIDE margin
is that of the first cell after the run, whose left end lies just past
the point where the branch gain crosses K_TOP (as for B15, §7u).

With the half Hopf cell the upper curvature bound on that cell is −0.00500,
against −0.00037 for the full cell over B21 and h″ ≈ −58 (E_B − E_z) ≈
−0.0062 to −0.0068 over B22 (fit, §7zg); the halving restored a
margin comparable to that of B18.

## 7zj. Corollary W-U18: the whole Proposition W box (COMPUTER-ASSISTED CERTIFIED)

**Corollary W-U18.** Let U₁₈ = B12 ∪ B11 ∪ B10 ∪ B9 ∪ B8 ∪ B2 ∪ B3 ∪ B4 ∪
B13 ∪ B14 ∪ B15 ∪ B16 ∪ B17 ∪ B18 ∪ B19 ∪ B20 ∪ B21 ∪ B22 = [2/5, 23/50] ×
[429/1000, 431/1000] = W, the Proposition W box.

1. For every (E_y, E_z) ∈ W the classification of Theorem W1, items 1–3,
   holds for every κ ∈ [K_LO(E_z), 1622597/312500], where K_LO = 5.1923057
   for E_z ≥ 43099/100000 and as in Corollary W-U17 for E_z ≤
   43099/100000; in particular the fold lies strictly below the Hopf
   surface at every width of W (bistability throughout W).
2. The fold surfaces of the eighteen boxes are one function κ_F on W,
   C¹ in E_z across the seventeen faces, with κ_F(E_y, 43099/100000) ∈
   [5.192307501714, 5.192307502086] and the face enclosures of Corollary
   W-U17 at the other faces;
3. on W: κ_F ∈ [5.192245168379, 5.192307533511], dκ_F/dE_z ∈
   [0.002840265083, 0.061404848795], κ_H − κ_F ∈ [1.58797509·10⁻⁷,
   6.25239279·10⁻⁵] and e_H − e_F ∈ [1.61893156739·10⁻⁷,
   6.37179069250·10⁻⁵], strictly positive
   (`union/union_B12_B11_B10_B9_B8_B2_B3_B4_B13_B14_B15_B16_B17_B18_B19_B20_B21_B22.json`).

*Proof.* As for Corollary W-U3, with `wunion.py B12 B11 B10 B9 B8 B2 B3 B4
B13 B14 B15 B16 B17 B18 B19 B20 B21 B22`. ∎

The 108 corruptions of `negative_tests_union.py B12 B11 B10 B9 B8 B2 B3 B4
B13 B14 B15 B16 B17 B18 B19 B20 B21 B22` are rejected. The floating-point
survey values at E_z = 0.431 (κ_H − κ_F ≈ 1.589·10⁻⁷, e_H − e_F ≈
1.620·10⁻⁷, §9) lie above the certified lower bounds, as they must.
Corollary W-U18 is uniform in E_y and E_z over W, but each width is
classified only over the κ-slab of its box: the lower slab end K_LO(E_z)
is piecewise constant and lies at least 1.12·10⁻⁶ below the fold (B2,
the smallest fold margin of the eighteen boxes), and κ > K_TOP, where
K_TOP − κ_H ∈ [2.70·10⁻⁶, 2.71·10⁻⁶], is not covered (REPORT.md §10).

## 7zk. Proposition W-ext: Hopf nondegeneracy beyond W (COMPUTER-ASSISTED CERTIFIED)

Proposition W (`../hopf/NORMAL_FORM.md` §6) stops at E_z = 431/1000. The
boxes above W need the same nondegeneracy of their Hopf points, so
`nf_box_ext.py` repeats the computation of `../hopf/nf_box.py` (its
function `piece` is imported unchanged; nothing under `research/hopf` is
modified) on EXT = [2/5, 23/50] × [431/1000, 43106/100000], with E_z cut
into 60 closed pieces of width 10⁻⁶ (none needed bisection) and E_y one
ball.

**Proposition W-ext.** Uniformly on EXT: e_H ∈ [5.29353923026889,
5.29360530199574], third eigenvalue −(3+m) ≤ −3.25, Re λ′(e_H) ≥
0.0743678930736944, l1 ≥ 1.19830578796609·10⁻⁴ > 0 and l2 ≤
−1.00069866701961 (gauge X₂₁ ⟂ p) (`nf_ext.json`). Hence every Hopf point
over EXT is nondegenerate and subcritical, exactly as over W.

The first Lyapunov coefficient decreases along EXT: l1 ∈ [3.16·10⁻⁴,
3.85·10⁻⁴] on the first piece [0.431, 0.431001] and l1 ∈ [1.20·10⁻⁴,
1.89·10⁻⁴] on the last piece [0.431059, 0.43106]; with ∂l1/∂E_z ≈ −3.32
it vanishes near E_B ≈ 0.431106, about 4.6·10⁻⁵ above EXT. Proposition
W-ext is used only through the Hopf-cell argument of Theorem W1 (h′(0) = 0
by Proposition H, which needs a nondegenerate Hopf point with negative
third eigenvalue); `hopf_surface.py` now reads `nf_ext.json` for a box that
is not contained in W and checks that EXT contains it. The CI recomputes
`nf_ext.json` and compares it byte for byte.

## 7zl. Theorem W23: the box B23 above W (COMPUTER-ASSISTED CERTIFIED)

B23 = [2/5, 23/50] × [431/1000, 86203/200000] = [2/5, 23/50] ×
[0.431, 0.431015] is the first box above W (E_z range 1.5·10⁻⁵, ρ =
1.5·10⁻⁵/(E_B − 0.431) ≈ 0.14). Its κ-slab is [K_LO, K_TOP] =
[25961529/5000000, 1622597/312500] = [5.1923058, 5.1923104]; K_LO was
chosen below κ_F(E_y, 431/1000) ≥ 5.192307501714 + 0.00284·10⁻⁵ ≥
5.19230753 (B22 lower and slope bounds); the B23 chart itself certifies
κ_F > K_LO. Default chart top D_EXT = 0.0721411248721, two cone parts,
Hopf cell [0, 5·10⁻⁶] (HOPF_SPLIT, §7zi). The initial chart grid is that
of B22; the fold block [70/10⁴, 125/10⁴] in `wchart.py` lies below
25/1000 and refines nothing (`FAILED.md` W24). Nondegeneracy of the Hopf
points: Proposition W-ext (§7zk). Conditional only on the B23 ledgers
passing `wassemble.py` (`box_B23/assembly.json`) and the complete replays
listed in `REPORT.md` §8.

**Theorem W23.** There is a function κ_F : B23 → ℝ with

    5.192307532971 ≤ κ_F(E_y, E_z) ≤ 5.192307575244     (exact rationals in box_B23/assembly.json)

such that items 1–3 of Theorem W1 hold verbatim for every (E_y, E_z) ∈ B23
and every κ ∈ [K_LO, K_TOP] of B23, with these changes: the Hopf cell is
[0, 5·10⁻⁶], the chart run is [0, 0.0242659] with label word CONCAVE0
CONCAVE⁶ DEC⁶⁰ CONVEX³⁶ INC³⁹, h(0.0242659) > K_TOP, and
δ_F(E_y, E_z) ∈ [46017/5000000, 106409/10⁷] = [0.0092034, 0.0106409].
Moreover

4. κ_F is C¹ in E_z with dκ_F/dE_z ∈ [0.002383746459, 0.003205061639], and
   κ_H(E_y) − κ_F(E_y, E_z) ∈ [1.17063722·10⁻⁷, 1.59336550·10⁻⁷];
5. e_F ∈ [5.29353890563, 5.29355580365], e_H ∈ [5.29353906209, 5.29355593776],
   e_H − e_F ∈ [1.19346045633·10⁻⁷, 1.62443558194·10⁻⁷],
   de_F/dE_z ∈ [1.10288829159, 1.10398701862],
   de_H/dE_z ∈ [1.10045810415, 1.10071948358],
   d(e_H − e_F)/dE_z ∈ [−0.00352891444530, −0.00216880803234]
   (`box_B23/derived.json`).

*Proof.* As for Theorem W1, with the B23 ledgers: 513 exterior strips and
774 physical cells on [Y_B, 7.927858875128], all EXCLUDED; zone P− cone on
two κ sub-slabs (299 knots on each side); chart of 239 cells on
[0, 0.0721411248721]; 191 joins between consecutive unique cells; trace and
determinant bounds on the 78 CONVEX and INC chart cells. The Hopf-cell
argument of Theorem W1 uses h′(0) = 0, which holds by Proposition H
because Proposition W-ext gives a nondegenerate Hopf point with negative
third eigenvalue at every width of B23, and h″ < 0 on the first chart
cell; the six CONCAVE cells follow it without gap, so Lemma U (§6)
applies. Stability as in W1 (det B̃ ≥ 0.2627; tr DP ≥ 0.0992, det DP ≤
0.8000). ∎

Margins (`box_B23/margins.json`; label inequalities as the exact assembly
re-derives them, §7t): DEC slope ≤ −3.21·10⁻⁸, the run ends with
h − K_TOP ≥ 4.46·10⁻⁸, the OUTSIDE gains are ≥ K_TOP + 1.53·10⁻⁷, the fold
lies 1.73·10⁻⁶ above K_LO, the fold-block curvature is h″ ≥ 1.88·10⁻⁴,
sup h″ ≤ −0.00128 on the CONCAVE cells, INC slope ≥ 3.45·10⁻⁸, and
h″ ∈ [−0.00743, −0.00403] on the Hopf cell [0, 5·10⁻⁶]. The chart needed
halvings past the CONCAVE cells (δ ∈ [0.0007, 0.0043], down to width
9.08·10⁻⁵), on the DEC stretch (δ ∈ [0.0043, 0.0080], width 2.5·10⁻⁴) and
near the fold (δ ∈ [0.0080, 0.0115]); of the 36 CONVEX cells 10 have width
6.25·10⁻⁵ and 26 width 3.125·10⁻⁵. The label check of `FAILED.md` W20
withdrew no label. Above the run the chart has 50 cells whose gains lie
above K_TOP (one INC, one OUTSIDE, two INC and 46 OUTSIDE cells, in this
order) and 47 EXCLUDED cells. The chart stage was interrupted once by a
restart of the computing container and resumed from its results file:
every written record was kept, and the four cells in progress at the
restart were computed again (`box_B23/logs/chart_until_restart_0303.log`,
`box_B23/logs/chart.log`).

The fold enclosure fills 0.27–0.36 of the separation, as for B21 (ρ ≈
0.15); the Hopf-cell curvature bound −0.00403 is weaker than over B22
(−0.00500), as h″(0) ∝ l1 ∝ E_B − E_z predicts.

## 7zm. Corollary W-U19: W and B23 (COMPUTER-ASSISTED CERTIFIED)

**Corollary W-U19.** Let U₁₉ = U₁₈ ∪ B23 = [2/5, 23/50] × [429/1000,
86203/200000].

1. For every (E_y, E_z) ∈ U₁₉ the classification of Theorem W1, items 1–3,
   holds for every κ ∈ [K_LO(E_z), 1622597/312500], where K_LO = 5.1923058
   for E_z ≥ 431/1000 and as in Corollary W-U18 for E_z ≤ 431/1000; the fold lies
   strictly below the Hopf surface at every width of U₁₉.
2. The fold surfaces of the nineteen boxes are one function κ_F on U₁₉,
   C¹ in E_z across the eighteen faces, with κ_F(E_y, 431/1000) ∈
   [5.192307532971, 5.192307533511];
3. on U₁₉: κ_F ∈ [5.192245168379, 5.192307575244], dκ_F/dE_z ∈
   [0.002383746459, 0.061404848795], κ_H − κ_F ∈ [1.17063722·10⁻⁷,
   6.25239279·10⁻⁵] and e_H − e_F ∈ [1.19346045633·10⁻⁷,
   6.37179069250·10⁻⁵], strictly positive
   (`union/union_B12_B11_B10_B9_B8_B2_B3_B4_B13_B14_B15_B16_B17_B18_B19_B20_B21_B22_B23.json`).

*Proof.* As for Corollary W-U3, with `wunion.py B12 B11 B10 B9 B8 B2 B3 B4
B13 B14 B15 B16 B17 B18 B19 B20 B21 B22 B23`. ∎

The 114 corruptions of `negative_tests_union.py` on the same list are
rejected.

## 7zn. Theorem W24: the box B24 above B23 (COMPUTER-ASSISTED CERTIFIED)

B24 = [2/5, 23/50] × [86203/200000, 107757/250000] = [2/5, 23/50] ×
[0.431015, 0.431028] (E_z range 1.3·10⁻⁵, ρ = 1.3·10⁻⁵/(E_B − 0.431015)
≈ 0.14). Its κ-slab is [K_LO, K_TOP] = [25961529/5000000, 1622597/312500]
= [5.1923058, 5.1923104], below the B23 enclosure κ_F ≥ 5.192307532971;
the B24 chart itself certifies κ_F > K_LO. Default chart top
D_EXT = 0.0721411248721, two cone parts, Hopf cell [0, 5·10⁻⁶]. The
initial chart grid is the common grid refined on δ ∈ [0.0007, 0.0138] to
the leaf widths of B23, with the fold zone moved down by 7·10⁻⁴
(`wchart.py`, PRESPLIT; `FAILED.md` W24): 228 initial cells instead of
163. Nondegeneracy of the Hopf points: Proposition W-ext (§7zk).
Conditional only on the B24 ledgers passing `wassemble.py`
(`box_B24/assembly.json`) and the complete replays listed in `REPORT.md`
§8.

**Theorem W24.** There is a function κ_F : B24 → ℝ with

    5.192307574959 ≤ κ_F(E_y, E_z) ≤ 5.192307606296     (exact rationals in box_B24/assembly.json)

such that items 1–3 of Theorem W1 hold verbatim for every (E_y, E_z) ∈ B24
and every κ ∈ [K_LO, K_TOP] of B24, with these changes: the Hopf cell is
[0, 5·10⁻⁶], the chart run is [0, 0.0242659] with label word CONCAVE0
CONCAVE⁶ DEC⁶¹ CONVEX⁴¹ INC⁴⁵, h(0.0242659) > K_TOP, and
δ_F(E_y, E_z) ∈ [85159/10⁷, 98909/10⁷] = [0.0085159, 0.0098909].
Moreover

4. κ_F is C¹ in E_z with dκ_F/dE_z ∈ [0.002044756468, 0.002777209978], and
   κ_H(E_y) − κ_F(E_y, E_z) ∈ [8.60118909·10⁻⁸, 1.17348653·10⁻⁷];
5. e_F ∈ [5.29355546827, 5.29357013112], e_H ∈ [5.29355559493, 5.29357022052],
   e_H − e_F ∈ [8.76890882869·10⁻⁸, 1.19637233658·10⁻⁷],
   de_F/dE_z ∈ [1.10265775275, 1.10363104645],
   de_H/dE_z ∈ [1.10057315043, 1.10079969281],
   d(e_H − e_F)/dE_z ∈ [−0.00305789600046, −0.00185805996351]
   (`box_B24/derived.json`).

*Proof.* As for Theorem W23, with the B24 ledgers: 517 exterior strips and
823 physical cells on [Y_B, 7.927858875128], all EXCLUDED; zone P− cone on
two κ sub-slabs (299 knots on each side); chart of 251 cells on
[0, 0.0721411248721]; 202 joins between consecutive unique cells; trace and
determinant bounds on the 88 CONVEX and INC chart cells. Stability as in
W1 (det B̃ ≥ 0.2627; tr DP ≥ 0.0483, det DP ≤ 0.8492). ∎

Margins (`box_B24/margins.json`; label inequalities as the exact assembly
re-derives them, §7t): DEC slope ≤ −4.30·10⁻⁸, the run ends with
h − K_TOP ≥ 2.82·10⁻⁷, the OUTSIDE gains are ≥ K_TOP + 6.93·10⁻⁸, the fold
lies 1.77·10⁻⁶ above K_LO, the fold-block curvature is h″ ≥ 1.66·10⁻⁴,
sup h″ ≤ −5.81·10⁻⁴ on the CONCAVE cells, INC slope ≥ 4.17·10⁻⁷, and
h″ ∈ [−0.00653, −0.00330] on the Hopf cell [0, 5·10⁻⁶]. With the refined
initial grid one halving round sufficed: 23 of the 228 initial cells were
OPEN (one just past the CONCAVE cells, two on the DEC stretch at δ ≈ 0.007
and 20 fold cells of width 6.25·10⁻⁵), and all 46 halves certified; of the
41 CONVEX cells 38 have width 3.125·10⁻⁵ and 3 width 6.25·10⁻⁵. The chart
cost 12.18 CPU-h against 14.32 for B23. The label check of `FAILED.md` W20
withdrew no label. Above the run the chart has 49 cells whose gains lie
above K_TOP (one INC, one OUTSIDE, one INC and 46 OUTSIDE cells, in this
order) and 48 EXCLUDED cells.

The fold enclosure fills 0.27–0.36 of the separation, as for B23 (same ρ):
the self-similar scaling of §9 holds through this step. The trace bound
tr DP ≥ 0.0483 on the attracting part of the branch is about half that of
B22 and B23 (0.1000, 0.0992); it is positive, which is all the stability
argument uses. It is attained on the INC cell [0.0137659, 0.0142659], the
first cell of width 5·10⁻⁴ after the refined part of the grid (in B23 that
cell starts at 0.0142659), and measures the width of the Floquet box rather
than the multipliers: for the first such cell of B25, [0.0132659,
0.0137659], the whole box gives −0.0091 and its two halves give ≥ 0.669
(`FAILED.md` W25).

## 7zo. Corollary W-U20: W, B23 and B24 (COMPUTER-ASSISTED CERTIFIED)

**Corollary W-U20.** Let U₂₀ = U₁₉ ∪ B24 = [2/5, 23/50] × [429/1000,
107757/250000].

1. For every (E_y, E_z) ∈ U₂₀ the classification of Theorem W1, items 1–3,
   holds for every κ ∈ [K_LO(E_z), 1622597/312500], where K_LO = 5.1923058
   for E_z ≥ 431/1000 and as in Corollary W-U18 for E_z ≤ 431/1000; the fold lies
   strictly below the Hopf surface at every width of U₂₀.
2. The fold surfaces of the twenty boxes are one function κ_F on U₂₀, C¹
   in E_z across the nineteen faces, with κ_F(E_y, 86203/200000) ∈
   [5.192307574959, 5.192307575244] and the face enclosures of Corollary
   W-U19 at the other faces;
3. on U₂₀: κ_F ∈ [5.192245168379, 5.192307606296], dκ_F/dE_z ∈
   [0.002044756468, 0.061404848795], κ_H − κ_F ∈ [8.60118909·10⁻⁸,
   6.25239279·10⁻⁵] and e_H − e_F ∈ [8.76890882869·10⁻⁸,
   6.37179069250·10⁻⁵], strictly positive
   (`union/union_B12_B11_B10_B9_B8_B2_B3_B4_B13_B14_B15_B16_B17_B18_B19_B20_B21_B22_B23_B24.json`).

*Proof.* As for Corollary W-U3, with `wunion.py B12 … B22 B23 B24` (the list
of Corollary W-U19 followed by B24). ∎

The 120 corruptions of `negative_tests_union.py` on the same list are
rejected.

## 7zp. Theorem W25: the box B25 above B24 (COMPUTER-ASSISTED CERTIFIED)

B25 = [2/5, 23/50] × [107757/250000, 431041/1000000] = [2/5, 23/50] ×
[0.431028, 0.431041] (E_z range 1.3·10⁻⁵, ρ = 1.3·10⁻⁵/(E_B − 0.431028)
≈ 0.17). Its κ-slab is [K_LO, K_TOP] = [51923059/10⁷, 1622597/312500] =
[5.1923059, 5.1923104], below the B24 enclosure κ_F ≥ 5.192307574959; the
B25 chart itself certifies κ_F > K_LO. Default chart top
D_EXT = 0.0721411248721, two cone parts, Hopf cell [0, 5·10⁻⁶]. The initial
chart grid is refined from the leaf widths of B24, with the fold zone moved
down by a further 5·10⁻⁴ and cut into 16 (`wchart.py`, PRESPLIT): 254
initial cells. Nondegeneracy of the Hopf points: Proposition W-ext (§7zk).
Conditional only on the B25 ledgers passing `wassemble.py`
(`box_B25/assembly.json`) and the complete replays listed in `REPORT.md`
§8.

**Theorem W25.** There is a function κ_F : B25 → ℝ with

    5.192307606099 ≤ κ_F(E_y, E_z) ≤ 5.192307632572     (exact rationals in box_B25/assembly.json)

such that items 1–3 of Theorem W1 hold verbatim for every (E_y, E_z) ∈ B25
and every κ ∈ [K_LO, K_TOP] of B25, with these changes: the Hopf cell is
[0, 5·10⁻⁶], the chart run is [0, 0.0237659] with label word CONCAVE0
CONCAVE⁶ DEC⁶⁷ CONVEX⁴⁷ INC⁵¹, h(0.0237659) > K_TOP, and
δ_F(E_y, E_z) ∈ [308761/40000000, 91409/10⁷] = [0.007719025, 0.0091409].
Moreover

4. κ_F is C¹ in E_z with dκ_F/dE_z ∈ [0.001687318468, 0.002368261334], and
   κ_H(E_y) − κ_F(E_y, E_z) ∈ [5.97359072·10⁻⁸, 8.62085866·10⁻⁸];
5. e_F ∈ [5.29356981809, 5.29358446603], e_H ∈ [5.29356990004, 5.29358453309],
   e_H − e_F ∈ [6.09008980856·10⁻⁸, 8.78900992785·10⁻⁸],
   de_F/dE_z ∈ [1.10238398767, 1.10330478007],
   de_H/dE_z ∈ [1.10066378116, 1.10089033843],
   d(e_H − e_F)/dE_z ∈ [−0.00264099889048, −0.00149364926163]
   (`box_B25/derived.json`).

*Proof.* As for Theorem W23, with the B25 ledgers: 521 exterior strips and
961 physical cells on [Y_B, 7.927858875128], all EXCLUDED; zone P− cone on
two κ sub-slabs; chart of 270 cells on [0, 0.0721411248721]; 221 joins
between consecutive unique cells; trace and determinant bounds on the 101
CONVEX and INC chart cells, one of them on two δ-pieces of its chart box
(`FAILED.md` W25). Stability as in W1 (det B̃ ≥ 0.2627; tr DP ≥ 0.0476,
det DP ≤ 0.8499). ∎

Margins (`box_B25/margins.json`; label inequalities as the exact assembly
re-derives them, §7t): DEC slope ≤ −7.20·10⁻⁹, the run ends with
h − K_TOP ≥ 1.94·10⁻⁷, the OUTSIDE gains are ≥ K_TOP + 3.00·10⁻⁷, the fold
lies 1.70·10⁻⁶ above K_LO, the fold-block curvature is h″ ≥ 4.95·10⁻⁶,
sup h″ ≤ −3.81·10⁻⁵ on the CONCAVE cells, INC slope ≥ 8.33·10⁻⁸, and
h″ ∈ [−0.00575, −0.00256] on the Hopf cell [0, 5·10⁻⁶]. 11 of the 254
initial cells were OPEN (two just past the CONCAVE cells, six on the DEC
stretch at δ ∈ [0.0017, 0.0063] and three just below the fold zone); 16 OPEN records were halved in
all, down to width 3.125·10⁻⁶ next to the CONCAVE cells and 1.5625·10⁻⁵
next to the fold. Of the 47 CONVEX cells 44 have width 3.125·10⁻⁵ and 3
width 1.5625·10⁻⁵. The chart cost 15.40 CPU-h (B24: 12.18). One label was
withdrawn by the check of `FAILED.md` W20 (a DEC cell at δ ≈ 5.6·10⁻⁵,
whose rounded slope bound was not negative) and recovered by halving. Above
the run the chart has 50 cells whose gains lie above K_TOP (two INC, one
OUTSIDE, one INC and 46 OUTSIDE cells, in this order) and 48 EXCLUDED cells.

The fold enclosure fills 0.31–0.44 of the separation (B23, B24 at ρ ≈ 0.14:
0.27–0.36), as the self-similar scaling predicts for the larger ρ. The
curvature margins are where B25 differs from the boxes below it: sup h″ on
the CONCAVE cells is −3.81·10⁻⁵ (B24: −5.81·10⁻⁴) and inf h″ on the fold
block is 4.95·10⁻⁶ (B24: 1.66·10⁻⁴). Both are set by cells next to a sign
change of h″ or h′ and so are small by construction, but they show that
the margins left at this cell size are of the order of the enclosure
widths.

## 7zq. Corollary W-U21: W, B23, B24 and B25 (COMPUTER-ASSISTED CERTIFIED)

**Corollary W-U21.** Let U₂₁ = U₂₀ ∪ B25 = [2/5, 23/50] × [429/1000,
431041/1000000].

1. For every (E_y, E_z) ∈ U₂₁ the classification of Theorem W1, items 1–3,
   holds for every κ ∈ [K_LO(E_z), 1622597/312500], where K_LO = 5.1923058
   for E_z ∈ [431/1000, 107757/250000], K_LO = 5.1923059 for E_z ≥
   107757/250000, and as in Corollary W-U18 for E_z ≤ 431/1000; the fold
   lies strictly below the Hopf surface at every width of U₂₁.
2. The fold surfaces of the twenty-one boxes are one function κ_F on U₂₁,
   C¹ in E_z across the twenty faces, with κ_F(E_y, 107757/250000) ∈
   [5.192307606099, 5.192307606296] and the face enclosures of Corollaries
   W-U19 and W-U20 at the other faces above W;
3. on U₂₁: κ_F ∈ [5.192245168379, 5.192307632572], dκ_F/dE_z ∈
   [0.001687318468, 0.061404848795], κ_H − κ_F ∈ [5.97359072·10⁻⁸,
   6.25239279·10⁻⁵] and e_H − e_F ∈ [6.09008980856·10⁻⁸,
   6.37179069250·10⁻⁵], strictly positive
   (`union/union_B12_B11_B10_B9_B8_B2_B3_B4_B13_B14_B15_B16_B17_B18_B19_B20_B21_B22_B23_B24_B25.json`).

*Proof.* As for Corollary W-U3, with `wunion.py B12 … B22 B23 B24 B25`. ∎

The 126 corruptions of `negative_tests_union.py` on the same list are
rejected.

## 8. Sensitivity of the fold surface to E_y (COMPUTER-ASSISTED CERTIFIED)

`ey_fold.py` recomputes the run cells near the fold over the sub-box
EY43 = [2/5, 23/50] × {43/100} (c-ranges from the B1 records, valid on the
sub-box) until no B1 record limits the bound. Result in `box_EY43/ey_fold.json`.
Every bound holds for all E_y ∈ [2/5, 23/50] at once, so
|κ_F(E_y, 43/100) − κ_F(E_y′, 43/100)| is at most the width of the
enclosure. The same enclosure must contain f·tanh(100/43), where f is the
fold gain of Theorem S (`../slab`, certified by bordered physical cells, a
different method); it does (consistency check between two certificates):

    κ_F(E_y, 43/100) ∈ [5.1922904259974, 5.1922904281063]  for all E_y ∈ [2/5, 23/50],
    f·tanh(100/43) = 5.192290427956977 ± 1.6·10⁻¹⁵,

so the E_y-oscillation of the fold surface at E_z = 43/100 is at most
2.11·10⁻⁹ (17 cells recomputed: 7 DEC, 2 CONVEX, 8 INC; on the sub-box the
fold block narrows to [1377/40000, 1387/40000]).

## 9. The Proposition W box and above it (survey NUMERICALLY SUPPORTED; classification COMPUTER-ASSISTED CERTIFIED on all of W, Corollary W-U18, and up to E_z = 431041/1000000, Corollary W-U21)

Floating-point continuation of the chart branch (`survey/fold_survey.py`,
no proof weight) over W = [2/5, 23/50] × [429/1000, 431/1000]:

| E_z | δ_F | κ_H − κ_F | e_H − e_F |
|---|---|---|---|
| 0.429 | 0.04866 | 6.249·10⁻⁵ | 6.368·10⁻⁵ |
| 0.4295 | 0.04210 | 3.637·10⁻⁵ | 3.707·10⁻⁵ |
| 0.43 | 0.03456 | 1.726·10⁻⁵ | 1.760·10⁻⁵ |
| 0.4301 | 0.03288 | 1.429·10⁻⁵ | 1.456·10⁻⁵ |
| 0.4305 | 0.02524 | 5.188·10⁻⁶ | 5.288·10⁻⁶ |
| 0.4308 | 0.01773 | 1.323·10⁻⁶ | 1.349·10⁻⁶ |
| 0.431 | 0.01032 | 1.589·10⁻⁷ | 1.620·10⁻⁷ |

κ_F agrees across E_y ∈ {2/5, 43/100, 23/50} to about 10⁻¹⁴. A fit gives
κ_H − κ_F ≈ 14.09 (E_B − E_z)² and δ_F² ≈ 1.12 (E_B − E_z) with
E_B ≈ 0.4311067, the Bautin width of `../hopf/NORMAL_FORM.md`: the fold
surface is tangent to the Hopf surface quadratically at the Bautin curve,
and the fold amplitude vanishes like a square root, as in the Bautin normal
form. The numerics indicated bistability (fold below Hopf) throughout W, with
a separation that becomes small near E_z = 431/1000; this is now certified
on all of W (Corollary W-U18, §7zj). The
survey fold value at E_z = 0.4301 (E_y = 0.43), 5.1922934063, lies in the
certified face enclosure [5.192293360214, 5.192293409695] of Corollary W-U.

*Cost of certifying W, and the obstruction beyond it.* W does not contain the Bautin width
(E_B − 431/1000 ≈ 1.07·10⁻⁴), so finitely many boxes suffice in principle,
but near E_B three scales shrink together: the separation
(∝ (E_B − E_z)²), the fold amplitude δ_F (∝ (E_B − E_z)^{1/2}) and the
curvature h″(0) ∝ l1 (∝ E_B − E_z) that makes the Hopf cell CONCAVE0. Over
a box [a, a + ρ(E_B − a)] the fold value moves by about
dκ_F/dE_z · ρ(E_B − a) ≈ 28.2 ρ (E_B − a)², i.e. by 2ρ times the separation,
independently of a: in the Bautin scaling the problem is self-similar, and
boxes of a fixed relative width ρ are the natural cover. B2 has
ρ ≈ 0.2 (width 2·10⁻⁴ at distance ≈ 10⁻³ from E_B), with its fold enclosure
filling 0.31–0.44 of the separation. With ρ = 0.2 the cover of W needs
about 3 boxes below B2 and ln((E_B − 0.4301)/(E_B − 0.431))/ln(1/0.8) ≈ 10
above it, i.e. about 14 boxes of the B2 type, at about 14 CPU-hours each at
the present cell sizes (B2: chart 10.4, exterior 1.4, joins 1.4, cells 0.3,
cone 0.3 CPU-hours), and with chart cells in δ shrinking like δ_F and
enclosures resolving κ to a fraction of 14.09 (E_B − E_z)² ≈ 1.6·10⁻⁷ at
the top edge. These are estimates, not certificates: whether ρ = 0.2 keeps
working close to E_B has not been tested. One step toward E_B has been
taken: B3 (width 2·10⁻⁴, lower end at distance 1.007·10⁻³ from E_B,
ρ ≈ 0.2) certified
with the B2 cell grid shifted (fold block [270/10⁴, 360/10⁴]), at about
17 CPU-hours (chart 11.8, exterior 3.0, joins 1.2, cells 0.5, cone 0.3),
with its fold enclosure filling 0.36–0.56 of its separation and the
CONCAVE curvature margin down from 0.0130 (B2) to 0.0017. A second step,
B4 (width 1.6·10⁻⁴, lower end at distance 8.07·10⁻⁴, ρ = 0.2), certified at
about 19 CPU-hours (chart 11.6, exterior 4.0, joins ≤ 2.0, cells 0.7, cone
0.4), with its fold enclosure filling 0.36–0.56 of its separation, as for
B3: at fixed ρ the relative position of the fold enclosure in the separation
is unchanged, as the self-similar scaling predicts, while the absolute
margins above the slab top (4.0·10⁻⁷ at the run end, 1.5·10⁻⁷ on the
OUTSIDE cells) and the fold-block curvature (0.0066) keep shrinking. Away
from E_B the scaling works the other way: B8 (width 2·10⁻⁴ below B2,
ρ ≈ 0.14) certified at about 18 CPU-hours (chart 13.2, exterior 3.5, joins
≤ 1.9, cells 0.7, cone 0.4) with wider margins than B2 (OUTSIDE gains
≥ K_TOP + 2.3·10⁻⁷, fold-block h″ ≥ 0.045), but a box of twice that range,
B5 = [859/2000, 4299/10⁴] (ρ ≈ 0.25), did not: its cone needed E_z
sub-boxes (`FAILED.md` W12) and its chart could not certify the cells just
below the fold (W13). The E_z range of a box, not only its relative width,
limits the chart: the cells of B5 below the fold have h″ enclosures about
0.07 wide. B9 = [859/2000, 4297/10⁴] (ρ ≈ 0.12), half of the range of B5,
certified at about 17 CPU-hours (chart 10.4, exterior 3.1, joins ≤ 1.9,
cells 1.4, cone 14 min wall) once the exterior fence pad rule was changed
(`FAILED.md` W14). B10 = [4293/10⁴, 859/2000] (ρ ≈ 0.11) needed the chart
extended to δ ≤ 0.0791, because the attracting branch leaves the slab at
larger δ as E_z decreases and the physical cells just below the default
chart top could not separate those cycles from the slab (W15); it
certified at about 17 CPU-hours (chart 10.8, exterior 2.3, joins ≤ 1.7,
cells 1.5, cone 17 min wall), with OUTSIDE gains ≥ K_TOP + 1.5·10⁻⁷.
B11 = [4291/10⁴, 4293/10⁴] (ρ ≈ 0.10) needed the chart extended once more,
to δ ≤ 0.1101: just below δ = 0.0791 the physical cells have a κ enclosure
of radius about 7·10⁻⁴, the conditioning of the physical return map near the
equilibrium, while the branch gain lies only about 2·10⁻⁴ above K_TOP (W16).
With the longer chart only 25 physical cells remain; B11 certified at about
13.5 CPU-hours (chart 10.9, exterior 2.5, joins ≤ 1.9, cone 15 min wall).
B12 = [429/1000, 4291/10⁴] (E_z range 10⁻⁴, ρ ≈ 0.05) certified with the
same chart top at about 14 CPU-hours (chart 9.8, exterior 2.7, joins
≤ 1.9, cone 18 min wall); with it W is certified from its lower end
E_z = 429/1000 up to 21523/50000 (Corollary W-U8). Toward E_B, B13 =
[21523/50000, 21529/50000] (ρ ≈ 0.19, as B3 and B4) certified at about
19 CPU-hours (chart 12.6, exterior 3.8, joins ≤ 1.9, cells 0.9, cone 5 min
wall), with its fold enclosure filling 0.34–0.51 of its separation; the
chart cells next to the fold had to be refined to width 1.25·10⁻⁴, the
fold-block curvature margin is down to 0.00545 and the OUTSIDE margin to
2.57·10⁻⁷ (§7p). B14 = [21529/50000, 10767/25000] (ρ ≈ 0.19) certified at
about 20 CPU-hours (chart 12.6, exterior 3.5, joins ≤ 3.2 in two runs,
cells 0.7, cone 4 min wall), with its fold enclosure filling 0.34–0.53 of
its separation, as the scaling predicts; its fold-block curvature margin
(4.03·10⁻⁴ as re-derived by the assembly) is the thinnest so far, and one
of its labels needed the stricter cell check of `FAILED.md` W20. The
measured trend of the B2-type boxes toward E_B:

| box | E_B − E_z (lower end) | ρ | fold fill | CONVEX h″ ≥ (assembly) | OUTSIDE gains − K_TOP ≥ | chart CPU-h (ledger records) |
|---|---|---|---|---|---|---|
| B2 | 1.21·10⁻³ | 0.17 | 0.31–0.44 | 0.0279 | 1.23·10⁻⁶ | 9.9 |
| B3 | 1.01·10⁻³ | 0.20 | 0.36–0.56 | 0.0102 | 6.7·10⁻⁷ | 11.8 |
| B4 | 8.07·10⁻⁴ | 0.20 | 0.36–0.56 | 0.00659 | 1.5·10⁻⁷ | 11.6 |
| B13 | 6.47·10⁻⁴ | 0.19 | 0.34–0.51 | 0.00540 | 2.57·10⁻⁷ | 12.6 |
| B14 | 5.27·10⁻⁴ | 0.19 | 0.34–0.53 | 4.03·10⁻⁴ | 4.47·10⁻⁷ | 12.6 |
| B15 | 4.27·10⁻⁴ | 0.19 | 0.34–0.52 | 3.85·10⁻⁴ | 3.11·10⁻⁸ | 11.5 |
| B16 | 3.47·10⁻⁴ | 0.17 | 0.32–0.47 | 2.88·10⁻⁴ | 2.39·10⁻⁷ | 13.0 |
| B17 | 2.87·10⁻⁴ | 0.17 | 0.32–0.48 | 4.16·10⁻⁴ | 3.59·10⁻⁷ | 12.3 |
| B18 | 2.37·10⁻⁴ | 0.17 | 0.31–0.46 | 1.98·10⁻⁴ | 2.15·10⁻⁷ | 12.5 |
| B19 | 1.97·10⁻⁴ | 0.15 | 0.28–0.40 | 0.00305 | 2.81·10⁻⁷ | 10.6 |
| B20 | 1.67·10⁻⁴ | 0.18 | 0.33–0.49 | 1.19·10⁻⁴ | 1.04·10⁻⁷ | 11.2 |
| B21 | 1.37·10⁻⁴ | 0.15 | 0.27–0.38 | 3.62·10⁻⁵ | 3.33·10⁻⁷ | 12.0 |
| B22 | 1.17·10⁻⁴ | 0.09 | 0.17–0.20 | 1.24·10⁻⁴ | 3.48·10⁻⁹ | 11.0 |
| B23 | 1.07·10⁻⁴ | 0.14 | 0.27–0.36 | 1.88·10⁻⁴ | 1.53·10⁻⁷ | 14.3 |
| B24 | 9.17·10⁻⁵ | 0.14 | 0.27–0.36 | 1.66·10⁻⁴ | 6.93·10⁻⁸ | 12.2 |
| B25 | 7.87·10⁻⁵ | 0.17 | 0.31–0.44 | 4.95·10⁻⁶ | 3.00·10⁻⁷ | 15.4 |

B15 = [10767/25000, 10769/25000] (ρ ≈ 0.19) certified at about 18 CPU-hours
(chart 11.5, exterior 5.1, joins 20 min wall, cells 0.9, cone 3 min wall),
with its fold enclosure filling 0.34–0.52 of its separation; its OUTSIDE
margin, 3.11·10⁻⁸, is set by where the cell grid crosses the slab top
(§7u), not by the scaling. The minimal margins in the table are not clean
indicators of the approach to E_B either: a chart cell is halved only until
its label certifies, so the weakest certified cell of a box has a small
margin by construction (the CONVEX minimum of B14 is its first fold-block
cell). The cell width needed next to the fold (1.25·10⁻⁴ in B13, B14 and
B15) and the chart cost (11.5–12.6 CPU-hours) have been stable at
ρ ≈ 0.19. B16 = [10769/25000, 21541/50000] (ρ ≈ 0.17) certified at about
17 CPU-hours (chart 13.0, exterior 2.4, joins 21 min wall, cells 1.0, cone
3 min wall), with its fold enclosure filling 0.32–0.47 of its separation;
its cells next to the fold again needed width 1.25·10⁻⁴, while just past
the CONCAVE cells they needed width 5.95·10⁻⁵ (B13–B15: at least
1.2·10⁻⁴), and one of its labels was withdrawn by the check of
`FAILED.md` W20 and recovered by halving. B17 = [21541/50000,
43087/100000] (ρ ≈ 0.17) certified at about 16 CPU-hours (chart 12.3,
exterior 2.1, joins 25 min wall, cells 1.1, cone 3 min wall); its
fold-block cells needed width 6.25·10⁻⁵, the first box of this sequence to
need cells finer than 1.25·10⁻⁴ there, so the cost of a box at fixed
relative width has begun to grow. B18 = [43087/100000, 43091/100000]
(ρ ≈ 0.17) certified at about 18 CPU-hours (chart 12.5, exterior 2.7,
joins 20 min wall, cells 1.3, cone 3 min wall), again with fold-block
cells of width 6.25·10⁻⁵ and with halvings on the DEC side out to
δ ≈ 0.010 (B17: 0.0063). B19 = [43091/100000, 21547/50000] (ρ ≈ 0.15)
certified at about 15 CPU-hours (chart 10.6, exterior 2.0, joins 20 min
wall, cells 1.2, cone 2 min wall), with every fold-block cell of width
6.25·10⁻⁵. B20 = [21547/50000, 43097/100000] (ρ ≈ 0.18) certified at
about 16 CPU-hours (chart 11.2, exterior 2.3, joins 21 min wall, cells
1.3, cone 3 min wall), but with smaller curvature margins than B19 (Hopf
cell h″ ≤ −0.00123, CONCAVE h″ ≤ −0.00160), as h″(0) ∝ l1 shrinks toward
E_B. The remaining part (43097/100000, 431/1000] (E_B − E_z from
1.37·10⁻⁴ down to 1.07·10⁻⁴) is therefore split into two boxes, B21 =
[43097/100000, 43099/100000] (ρ ≈ 0.15) and B22 = [43099/100000, 431/1000]
(ρ ≈ 0.09), rather than one box at ρ ≈ 0.22. B21 certified at about
17 CPU-hours (chart 12.0, exterior 2.4, joins 23 min wall, cells 1.9, cone
2 min wall), with four fold-block cells of width 3.125·10⁻⁵ and a Hopf-cell
curvature bound of −0.00037 on [0, 10⁻⁵] (§7zg). B22 started its chart
grid with the half cell [0, 5·10⁻⁶] and certified at about 18 CPU-hours
(chart 11.0, exterior 3.0, joins 23 min wall, cells 2.1, cone 3 min wall),
with Hopf-cell curvature bound −0.00500 and all fold-block cells of width
6.25·10⁻⁵ (§7zi). With B22 the whole of W is certified (Corollary W-U18),
by eighteen boxes and about 330 CPU-hours (per-record timings of the
ledgers, joins counted as four workers times their wall time); the
estimate above of about 14 boxes and 200 CPU-hours was low because the
boxes near E_B needed relative widths 0.09–0.18 rather than 0.2 and finer
fold-block cells.

*Above W.* Three further boxes certify the widths up to E_z =
431041/1000000 (Corollary W-U21, §7zk–§7zq): B23 = [431/1000,
86203/200000] (ρ ≈ 0.14) at about 21 CPU-hours (chart 14.3, exterior 2.6,
joins 26 min wall, cells 2.1, cone 3 min wall), B24 = [86203/200000,
107757/250000] (ρ ≈ 0.14) at about 20 CPU-hours (chart 12.2, exterior 3.2,
joins 29 min wall, cells 2.4, cone 3 min wall) and B25 = [107757/250000,
431041/1000000] (ρ ≈ 0.17) at about 26 CPU-hours (chart 15.4, exterior
3.8, joins 37 min wall, cells 4.3, cone 4 min wall; part of the increase
may come from the computing container, which restarted during the B25
chart). Two things were needed that W did not need. The Hopf points above
W must be nondegenerate, which Proposition W-ext (§7zk) certifies up to
43106/100000, where l1 ≥ 1.198·10⁻⁴. And the chart grid had to be refined
near the fold from the start (`FAILED.md` W24): with the grid of B22, the
B23 chart halved 76 OPEN records; with the grid refined from the B23 leaf
widths, B24 needed 23 and B25 16.

The fold enclosure keeps its relative position in the separation (0.27–0.36
at ρ ≈ 0.14, 0.31–0.44 at ρ ≈ 0.17), as the self-similar scaling predicts,
but the curvature margins of the labels do not scale away. In B25 the
CONCAVE cells next to δ = 0 have sup h″ ≤ −3.81·10⁻⁵ at widths 5·10⁻⁶ to
10⁻⁵ (B24: −5.81·10⁻⁴), the fold block has inf h″ ≥ 4.95·10⁻⁶ (B24:
1.66·10⁻⁴), and the first DEC cells needed width 3.125·10⁻⁶. Near δ = 0
this is the expected effect of h″(0) ∝ l1 ∝ E_B − E_z: the curvature that
the CONCAVE label needs shrinks linearly toward E_B, while the enclosure
width of a cell is set by the E_z range of the box and by the cell width.

*Obstruction above 431041/1000000.* E_B − 431041/1000000 ≈ 6.6·10⁻⁵ remains.
At ρ ≈ 0.14 a further factor 10 in E_B − E_z takes about 15 boxes
(ln 10/ln(1/0.86)), at 20–26 CPU-hours each with the present cell sizes, and
the curvature margins say that the cell sizes will have to shrink as well;
no finite number of boxes reaches E_B. Beyond 43106/100000 the boxes also
need Proposition W-ext extended with finer E_z pieces (l1 → 0). At E_B
itself l1 = 0, the Hopf cell has no sign of h″(0), Lemma U does not apply,
and the classification changes (the Bautin point, of codimension two). A
classification on a neighbourhood of the Bautin width needs the
two-parameter unfolding of the Bautin normal form with a rigorous
remainder bound, which is not attempted here.
