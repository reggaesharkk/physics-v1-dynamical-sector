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
   ∂h/∂E_z enclosed over K × cell × box (`hz_box`);
4. endpoint enclosures for the joins (`wjoins.py`).

h′ at the centre and h″ over the cell come from first-order directional
ε-jets of the residual (`c2eps.py`, E_z fixed along the direction), as in
`../hopf/CHAIN.md` §4. The chart is a rescaling, valid for every δ > 0; the
Cauchy bounds of `c2blow.py` hold for |δ| ≤ 0.12.

## 6. Counting lemma (PROVED)

**Lemma U.** Fix (E_y, E_z) ∈ W_b. Suppose the chart ledger contains a run
of joined UNIQUE cells [0, δ_end] with labels CONCAVE0 DEC* CONVEX+ INC+,
h(0) = κ_H(E_y), h′(0) = 0, and h(δ_end) > K_TOP. Then h is C² on
[0, δ_end], has exactly one critical point δ_F ∈ (0, δ_end), which lies in
the CONVEX block, strictly decreases on [0, δ_F], strictly increases on
[δ_F, δ_end], and h″(δ_F) > 0.

*Proof.* Joined cells carry one analytic curve (common end boxes lie in one
Krawczyk box). Every label is a statement about the closed cell. On the
CONCAVE0 cell h″ < 0 and h′(0) = 0, so h′ < 0 on (0, d1]. On DEC cells
h′ < 0, on INC cells h′ > 0. On the CONVEX block h″ > 0, so h′ is strictly
increasing there; h′ is negative at its left end (common end with the
preceding DEC or CONCAVE0 cell) and positive at its right end (common end
with the following INC cell), so it has exactly one zero δ_F there. (A DEC
cell next to an INC cell would give h′ < 0 and h′ > 0 at the common end; the
assembly requires a nonempty CONVEX block.) ∎

h(0) = κ_H(E_y) because the δ = 0 chart zero is the Hopf point (the end
enclosure contains the interval of §2); h′(0) = 0 by Proposition H
(`../hopf/NORMAL_FORM.md` §4), which applies for each fixed width in B1
because Proposition W gives a nondegenerate Hopf point with negative third
eigenvalue there.

## 7. Theorem W1 (statement)

Filled in from the assembly in `REPORT.md`; the proof follows the proof of
Theorem S2 (`../hopf/CHAIN.md` §7) with Lemma U in place of the two-run
argument.
