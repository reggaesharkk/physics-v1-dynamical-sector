# From the fold through the Hopf point: the upper slab S2

Working document. Evidence classes as in `../slab/SLAB.md`. Numbers are
quoted from the ledgers named; the ledgers are authoritative.

## 0. Provenance and scope

* Branch `research/fold-hopf-global-classification`, created from
  `f8585ad38803a5bd46ed98378a9c360f8ca58a9b` (`research/global-slab-classification`,
  draft PR #9, Theorem S, CI runs 49927284429 and 49927294408). Nothing in
  `research/slab` is modified. All new material is in `research/hopf`.
* System, width and notation as in `../slab/SLAB.md` §1:

      x' = z(1-x) - x,  y' = H = (x(10-y) - tanh(y/E))/2,  z' = e tanh(z/E) H + 1 - z,   E = 43/100.

* b = 5292434/10^6 (top of Theorem S), e_top = 5292445/10^6,
  **S2 = [b, e_top]**. The Hopf gain e_H = 2 a_H/(t·TP),
  a_H = 3(m+1)(m+2)/(3+m), t = tanh(1/E), TP = tanh(p_y/E), m = 1/4 + sech²(p_y/E)/(2E),
  is enclosed by `nf_audit.json`: e_H = 5.29244219387243970683187013872 ± 3·10^-30,
  in the interior of S2.

## 1. The equilibrium on S2 (PROVED, exact algebra plus a certified ball)

p = (1/2, p_y, 1) is the only equilibrium for every e > 0 (the equilibrium
equations do not involve e). Its characteristic polynomial is
λ³ + (3+m)λ² + (2+3m−a)λ + 2m with a = e·t·TP/2 (`NORMAL_FORM.md`). By
Routh–Hurwitz, p is a hyperbolic sink for e < e_H. At e = e_H the spectrum is
{±iω, −(3+m)}, with Re λ′(e_H) = 0.07438424058… > 0 and first Lyapunov
coefficient l1 = 0.0036746618… > 0 (weak unstable focus on the centre
manifold, subcritical Hopf). For e > e_H, p has a two-dimensional unstable
manifold (complex pair with positive real part, third eigenvalue negative; the
real part has no zero on (e_H, ∞) because the Routh–Hurwitz quantity
(3+m)(2+3m−a) − 2m is strictly decreasing in e).

## 2. Lemma K″-mono (PROVED)

The box K″ = `kbox.iterate()` at gain e_top contains A_e for every e ∈ (0, e_top].
The proof of Lemma K′-mono (`../slab/SLAB.md` §2) uses only the gain of the
iteration as an upper bound for e and the certified signs at that gain; it
applies verbatim with b replaced by e_top. Lower ordinate
Y_L″ = 3034952781/10^9 (`s2config.py`).

## 3. Ray coverage for S2

The section lemma (`../section-count.md`) gives: every nonconstant periodic
orbit with gain e ∈ S2 lies in A_e ⊂ K″ and meets R = {x = 1/2, y < p_y, z > 1}
exactly once. Pieces (exact rationals, s = p_y − y):

| ordinates | method | ledger | gains |
|---|---|---|---|
| y < Y_L″ | outside K″ | `s2config.py` (kbox at e_top) | (0, e_top] |
| [Y_L″, Y_B] | fences + gain-augmented ribbons (`exterior_s2.py`) | `exterior_s2_ledger.json` | S2 |
| [Y_B, 7975/1000] | fences, thinning, (z, e) Krawczyk, C² shooting, OUTSIDE refinement (`cells_s2.py`) | `cells_s2_ledger.json` | S2 |
| 0 < s ≤ 25/1000 + 10^-13 | blow-up chart cells (`chain.py`) | `chain_ledger.json` | S2 |

The chart covers y = 7975/1000 because p_y ≤ 8 + 10^-13. The c-ranges of the
chart cells come from the zone P− cone pieces recomputed for S2
(`cone_s2_results.jsonl`, 596 pieces, all PASS) for s ≤ 447/50000, and from
the order fences (Lemma F, gain ball S2) beyond.

## 4. The chart cells (method)

For a cell δ ∈ [d0, d1], d0 ≥ 0, `chain.py`:

1. bounds c by the cone or fences;
2. computes one validated first return (rr4, gain ball S2; scale as a ball for
   d0 = 0, as a tracked state otherwise) over c-pieces of width ≤ 10^-3:
   pieces whose P_2-enclosure misses −1, or whose c-thinning is empty, hold
   no fixed point; the others give a thinned c-range and the window τ of
   first-return times;
3. forms U = (c-range, T-range ⊇ τ, e-range ⊇ S2 ∪ predicted branch gains)
   and iterates the interval Krawczyk operator of the shooting residual
   R(δ; c, T, e) of `c2eps.py`, uniformly in δ ∈ [d0, d1], on K ∩ U.
   Derivatives B = R_(c,T,e) and R_δ are enclosed as **values** of
   first-order directional jets (mean-value form), not as derivative output.
   K ⊂ int U: for each δ exactly one zero in U (UNIQUE). K ∩ U = ∅: none.
4. For UNIQUE cells encloses h′(δ_c) at the cell centre (value Jacobians over
   {δ_c} × K) and u″ = −B^{-1} D²R[dv, dv] on the cell from the ε-jet values,
   with the direction box dv = (1, u′(δ_c) + U2·[−r, r]) verified to contain
   u′ on the cell (U2 ⊂ its guess). Labels: CONCAVE0 (d0 = 0, sup h″ < 0),
   DEC (h′(δ_c) + [−r, r] sup|h″| < 0).
5. records the Krawczyk enclosures at both cell ends for gluing.

Completeness: a cycle of gain e ∈ S2 crossing R at s ∈ [d0, d1] gives a zero
(c, T, e) with c in the cone/fence range (it lies on A_e), c in the thinned
range and T in τ (it is a fixed point of the first return, T its first-return
time by the section lemma), e ∈ S2. So it lies in U, hence on the unique
curve.

## 5. Proposition H (jets at δ = 0)

See `NORMAL_FORM.md` §4: h(0) = e_H, h′(0) = 0,
h″(0) = −2 Re C1/(Re λ′ κ²) = −0.0655465040706228113186780 (certified).
Independent check: the validated second-order enclosure on the Hopf cell
contains this value.

## 6. Saddle type in the chart

With z = 1 + δc and R̃ = R/δ the chart residual, det B̃ = M/δ² where
M = det R_(z,T,e) is the physical minor of `../bridge.md`. The bridge identity
−M g′(y) = x′ det(DP − I), with g(y) = h(p_y − y), gives
det(DP − I) = M h′(δ)/x′. On every UNIQUE chart cell det B̃ > 0 (Krawczyk
regularity, ledger field `detB`), x′ > 0 on the lower ray, and h′ < 0, so
det(DP − I) < 0. Both transverse multipliers are real and positive (reverse
positivity, `../global-dynamics.md`), hence μ_s < 1 < μ_u: a hyperbolic
saddle. Floating-point illustration (no proof weight): multipliers
1 + 1.9·10^-6 at δ = 0.005 and 1 + 6.9·10^-6 at δ = 0.01.

## 7. Theorem S2 and the combined statement

**Theorem S2 (COMPUTER-ASSISTED CERTIFIED, conditional only on the ledgers
passing `assemble_s2.py` and the replays of §8).** Let E = 43/100 and
e ∈ S2 = [b, e_top]. In the closed nonnegative octant:

1. p is the only equilibrium. For e < e_H it is a hyperbolic sink; at e = e_H
   its linearisation has spectrum {±iω, −(3+m)} with l1 > 0; for e > e_H it
   is a hyperbolic saddle-focus with two-dimensional unstable manifold.
2. For b ≤ e < e_H there are exactly two nonconstant periodic orbits, both
   primitive and hyperbolic: an attracting cycle Γ_a(e) (transverse Floquet
   multipliers in (0, 1)) and a saddle cycle Γ_s(e) (multipliers
   0 < μ_s < 1 < μ_u).
3. For e_H ≤ e ≤ e_top there is exactly one nonconstant periodic orbit, the
   attracting cycle Γ_a(e).
4. Γ_s(e) crosses R at y = p_y − δ(e), where δ: [b, e_H) → (0, 25/1000) is the
   inverse of the strictly decreasing chart gain h; δ is continuous and
   δ(e) → 0 as e ↑ e_H, with δ(e) = κ_H (e_H − e)^{1/2} (1 + o(1)),
   κ_H = (2/|h″(0)|)^{1/2}. So Γ_s(e) collapses onto p: the saddle cycle is
   the subcritical Hopf branch and terminates at the Hopf point.
5. Γ_a(e) crosses R at y = g_a^{-1}(e) with g_a strictly decreasing and
   continuous on its physical graph cells, so Γ_a persists through e_H to
   e_top without a secondary bifurcation.

*Proof.* Every nonconstant periodic orbit with gain e ∈ S2 lies in K″ (§2)
and crosses R exactly once (section lemma). By §3 the crossing ordinate lies
in one of the four ledgers.
Exterior and the excluded physical cells contain none. A physical cell
labelled OUTSIDE has a certified unique zero curve in U (parametric Krawczyk)
whose gain, enclosed by the endpoint boxes and a box bound on e′ (mean value
theorem along the curve), misses S2, while its localisation box, which holds
every fixed point with gain in S2, lies in U: it contains none. A physical graph cell
contains exactly one zero of the shooting residual for each y, on a curve
y ↦ (z, e); the cells whose gain enclosure meets S2 are contiguous, joined
(Krawczyk end boxes nested in the neighbour's U, so the curves coincide on
the common end), and DEC, so the gain is a strictly decreasing continuous
function g_a on their union whose range contains S2 (left-end gain > e_top,
right-end gain < b). Hence for each e ∈ S2 there is exactly one physical
crossing. The chart cells likewise give one continuous curve δ ↦ (c, T, h(δ))
on [0, 25/1000 + 10^-13] with h(0) = e_H (the δ = 0 end enclosure contains
e_H and the Hopf eigen-data), h′(0) = 0 (Proposition H), h″ < 0 on the
Hopf cell and h′ < 0 on every later cell; so h is strictly decreasing on
[0, 25/1000] and its value at the top end is below b. For δ > 0 a chart
zero is a genuine cycle crossing (δ is the distance to p); δ = 0 is p
itself. Hence for e ∈ [b, e_H) exactly one chart crossing, none for
e ≥ e_H. Primitivity: one crossing of R per orbit. Stability: graph cells
via tr DP > 0, det DP < 1 and the bridge sign (as in Theorem S); chart cells
via §6. Item 4 follows from h(δ) = e_H + h″(0)δ²/2 + O(δ³) with h″(0) < 0. ∎

**Corollary FH (fold to Hopf; COMPUTER-ASSISTED CERTIFIED).** Combining
Theorem S (gains [52924245/10^7, b]) and Theorem S2 (gains [b, e_top]), at
E = 43/100:

* for f < e < e_H: exactly two nonconstant periodic orbits, an attracting
  and a saddle cycle, both hyperbolic, and p is a hyperbolic sink;
* at e = f: exactly one (the fold cycle, non-hyperbolic);
* for e_H ≤ e ≤ e_top: exactly one, the attracting cycle;
* for 52924245/10^7 ≤ e < f: none.

At e = b both theorems apply and each gives exactly two cycles, so the
attracting cycles (resp. saddle cycles) of the two theorems coincide at b;
the saddle branch is therefore a single continuous family from the fold
(Theorem S, convex cells) to the Hopf point (Theorem S2, chart), and the
attracting branch a single continuous family from the fold to e_top. There
are no other periodic orbits, no disconnected components, no secondary
bifurcations on [52924245/10^7, e_top].
