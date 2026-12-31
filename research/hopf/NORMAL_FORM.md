# Hopf/Bautin normal form at common width E = 43/100 and the fold

Scope: the soft-wall system of `../slab/SLAB.md` at E = 43/100, gain e as the
only parameter. Reproduce with `python3 nf_audit.py` (output `nf_audit.json`,
log `logs/nf_audit.log`; python-flint 0.9.0, 320-bit Arb, runtime < 2 s).

## 1. Normalization audit of the historical coefficients

| quantity | historical value | parameter where computed | status at E = 43/100 |
|---|---|---|---|
| l1 = Re G21/(2ω), ⟨p,q⟩ = 1, \|q\| = 1 | 0.0036746618373835176 | E = 43/100 (`critical_hopf_interval_audit.json`) | reproduced by an independent recursion; balls overlap (COMPUTER-ASSISTED CERTIFIED) |
| l2 | −1.01 ± 0.003 | Bautin width E ∈ [0.431106008887, 0.431106009484] (`bautin.log`) | **not at 0.43**; recomputed: l2(0.43) = −1.007212702516053198… |
| Re λ′(e_H) | 0.0743672 | Bautin width | **not at 0.43**; recomputed: 0.0743842405800687618… |
| ω | 0.3922322702763683 | E = 43/100 | 0.392232270276368296967… |

Conventions agree: the recursion of `normal_form.py` uses w' = λw + Σ C_j w^{j+1} w̄^j with
state = p + wq + c.c. + …, unit Euclidean q, time t (not ωt), so Re C_j = ω l_j and
the archived Kuznetsov G21 satisfies G21 = 2 C1. The recursion is independent of
both archived codes: it solves a bordered homological system
[[L−J, q],[pᵀ, 0]] at every resonant degree, carries an exact first-order jet in
the gain, and does not use the closed-form scalar elimination of `bautin.py`.

**Correction to the preliminary comparison.** The quoted 0.1773 % agreement of
the leading Bautin prediction mixed l2 and Re λ′ from the Bautin width with l1
from E = 0.43. With all coefficients at E = 43/100 the leading-order gap is
1.76732·10⁻⁵ against the validated 1.75973·10⁻⁵, a relative excess of
**0.4315 %**. The 0.18 % figure was a partial cancellation of the two width errors.

## 2. Certified coefficients (Arb, gauge X_{j+1,j} ⟂ p)

e_H = 5.29244219387243970683187013872 (matches the archived ball),
Re C1 = 0.00144132095497486800455, dRe C1/de = 0.20772277434505548,
Re C2 = −0.39506132495906791670, dRe C2/de = −0.48154213382358936,
Re C3 = 0.15903237841837111807, Re C4 = 2.21413316317910392687.
Third eigenvalue −(3+m) < 0. Re C1 and Re C2 are identical in the second gauge
(first component of X_{j+1,j} zero); Re C3, Re C4 and all gain derivatives
differ between gauges, as they must when Re C1 ≠ 0. All values with radii are
in `nf_audit.json`.

## 3. Fold prediction from the truncated radial equation (NUMERICALLY SUPPORTED)

Cycles of the normal form truncated at order 2K+1 satisfy
G(ρ,e) = Re λ(e) + Σ_{j≤K} Re C_j(e) ρ^j = 0, ρ = r², and the fold of cycles is
G = G_ρ = 0. Re λ(e) is the exact real part of the complex root of the
characteristic cubic. "Gain-dependent" uses Re C_j(e_H) + (e−e_H) dRe C_j/de.

| truncation | gauge ⟂ p: relative error of e_H − f | gauge x-component 0 |
|---|---|---|
| leading a²/(4\|b\|Re λ′) | +4.315·10⁻³ | +4.315·10⁻³ |
| K = 2, gain-dependent | −7.48·10⁻⁴ | +1.12·10⁻³ |
| K = 3, frozen gain | +5.05·10⁻³ | +3.17·10⁻³ |
| K = 3, gain-dependent | −1.85·10⁻⁵ | −1.78·10⁻⁵ |
| K = 4, gain-dependent | +3.0·10⁻⁸ | −8.8·10⁻⁸ |

Fold amplitude ρ* = r*² ≈ 1.82·10⁻³. The two small quantities are
ρ* ~ Re C1/|Re C2| ≈ 3.6·10⁻³ and e_H − f ~ ρ*²; the corrections at each order
are consistent with a power series in ρ*, and the gauge-dependence of each
truncation disappears at the next consistent order. The certified fold of
Theorem S is therefore the Bautin fold of the E = 0.43 normal form, organized by
the near-vanishing l1: e_H − f ≈ ω l1²/(4|l2| Re λ′) · (1 + O(l1)).

This is an asymptotic explanation, not a proof: no remainder bound is
attached to the truncations. A rigorous fold location from the normal form would
need validated bounds on the return map in a complex neighbourhood of radius
r ≈ 0.043; that is not attempted. The rigorous fold enclosure is the one of
Theorem S (|f − 5.29242459657590115242906477119| < 2·10⁻²⁸).

## 4. Proposition H (jets of the blown-up branch at the Hopf point)

Chart: q = p + δ(0, −1, c), x = 1/2 section, unknowns (c, T, e) as functions of
δ near δ = 0 (lower ray for δ > 0). Let h(δ) be the gain along the small cycle
branch.

**Statement.** h(0) = e_H, h′(0) = 0, c(0) = c₀, T(0) = 2π/ω and
h″(0) = −2 Re C1 / (Re λ′(e_H) κ²), where κ = 2|Im q_y| (unit q with real
first component), c₀ = −2 Im q_z/κ. Certified values:
κ = 0.768918154173441753210696, c₀ = 0.432692307692308439887525,
T(0) = 16.0190422444140841669796, **h″(0) = −0.0655465040706228113186780**.

**Proof.** By the parametric Hopf normal form theorem (Kuznetsov, *Elements of
Applied Bifurcation Theory*, 3rd ed., §3.5, Lemma 3.6 and Theorem 3.3; the field
is analytic, the third eigenvalue is negative and the center manifold is C^k),
in smooth coordinates on the center manifold w' = λ(e)w + C1(e)w|w|² + O(|w|⁴),
so cycles of amplitude r satisfy Re λ(e) + Re C1(e) r² + O(r³) = 0, that is
e − e_H = −(Re C1/Re λ′) r² + O(r³). On x = 1/2 the state is p + wq + c.c. + O(r²)
with Re(w q_x) = O(r²); since q_x is real and positive, w = ±ir + O(r²) and the
lower crossing has δ = κr + O(r²), z-offset −2r Im q_z + O(r²). Hence
h(δ) = e_H − Re C1 δ²/(Re λ′ κ²) + O(δ³). By local uniqueness of the chart
solution (Krawczyk at δ = 0, §5 of `CHAIN.md` when produced) the branch h is
analytic and coincides with the normal-form cycles, so the jets follow. The
numerical values are Arb enclosures of these closed formulas. ∎
(PROVED from a classical theorem; values COMPUTER-ASSISTED CERTIFIED.)

Consequences: h′(0) = 0 needs no separate pairing argument, and h″(0) < 0 with
Re C1 > 0 is the subcritical sign. The floating-point blow-up branch gives
(h − e_H)/δ² → −0.0328, c(0) = 0.43269231, T(0) = 16.01904224, in agreement.

Proposition H fixes only the jets at δ = 0. The quantitative statement used for
the branch, h″ < 0 on an explicit interval [−δ₁, δ₁], needs a validated
second-order enclosure of the chart branch (`c2eps.py`); its enclosure at δ = 0
must contain the value above, which is an independent check of both computations.

## 5. Status summary

* Coefficients at E = 43/100 and the chart jets: COMPUTER-ASSISTED CERTIFIED.
* Proposition H: PROVED (classical normal form) + certified constants.
* Fold-to-Hopf gap from truncated normal forms: NUMERICALLY SUPPORTED, convergent
  to 10⁻⁷ relative; the shortcut is **not** accepted as a proof of the fold location.
* l2 = −1.01 and 0.0743672 as values at E = 0.43: corrected (they are Bautin-width values).
* Hopf surface over W (§6): Lemma W PROVED; Proposition W COMPUTER-ASSISTED CERTIFIED.

## 6. The Hopf surface over a box of the two gate widths

Write E_y for the width in the y-gate tanh(y/E_y) and E_z for the width in the
z-gate tanh(z/E_z); the slab results use E_y = E_z = 43/100. `normal_form.py`
accepts the two widths separately (Arb balls allowed); with E_y = E_z it
reproduces `nf_audit.json` exactly.

**Lemma W (PROVED).** For all E_y, E_z > 0 and every gain e > 0 the
equilibrium is unique: p = (1/2, p_y, 1) with p_y the unique root of
(10 − y)/2 = tanh(y/E_y). Its characteristic polynomial is
λ³ + (3+m)λ² + (2+3m−a)λ + 2m with m = 1/4 + sech²(p_y/E_y)/(2E_y),
a = e·tanh(1/E_z)·tanh(p_y/E_y)/2, and p is a hyperbolic sink exactly for
e < e_H(E_y, E_z) = 2a_H/(tanh(1/E_z) tanh(p_y/E_y)), a_H = 2 + 3m − 2m/(3+m),
and has a two-dimensional unstable manifold for e > e_H.

*Proof.* At an equilibrium H = 0 forces z = 1 from z′ = 0, then x = 1/2 from
x′ = 0, and (10 − y)/2 − tanh(y/E_y) is strictly decreasing in y with values
of opposite sign at 0 and 10. The Jacobian gives the polynomial. Routh–Hurwitz:
3+m > 0 and 2m > 0, and (3+m)(2+3m−a) − 2m is strictly decreasing in e,
zero at e_H. ∎

**Proposition W (COMPUTER-ASSISTED CERTIFIED, `nf_box.py`, `nf_box.json`).**
On W = [2/5, 23/50] × [429/1000, 431/1000] ∋ (E_y, E_z), uniformly:
e_H ∈ [5.29135198891163, 5.29353937506676], third eigenvalue −(3+m) < 0,
Re λ′(e_H) ≥ 0.0743687851509507, l1 ≥ 2.32404349844728·10⁻⁵ > 0 and
l2 ≤ −0.918932937085629 (gauge X₂₁ ⟂ p). E_z is covered by 200 closed
pieces of width 10⁻⁵, E_y by one ball; runtime 2 s.

Consequently, on the surface {e = e_H(E_y, E_z)} over W every Hopf point is
nondegenerate and subcritical. By the Hopf theorem (Kuznetsov, Theorem 3.3
with the parametric normal form), each has a neighbourhood in which the only
cycles are one saddle-type family existing for e < e_H. The size of that
neighbourhood is not quantified (OPEN). The y-gate width enters only through
sech²(p_y/E_y) ≤ 4e^{−2p_y/E_y} ≤ 4e^{−34} < 10⁻¹⁴ on W; ∂l1/∂E_z ≈ −3.32 and
∂e_H/∂E_z ≈ 1.094, so the Bautin curve l1 = 0 is E_z ≈ 0.431106 and W stops
at 431/1000.

Not certified over W: the fold surface, the cycle count, and the separation
of the fold and Hopf surfaces. A certificate would adjoin (E_y, E_z) as
constant states in every validated flow (`../slab/SLAB.md` §10).
