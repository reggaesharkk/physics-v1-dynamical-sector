/-
Exact algebra of the idealized Hopf data (BAUTIN.md, Section 3a).

At the idealized data p_y = 8, T' = 0 the linearization on the Hopf surface
is A = [[-2, 0, 1/2], [1, -1/4, 0], [κ, -κ/4, -1]] with κ = 135/26.  The
integer matrix M = 104·A has, with μ = 104·λ,

    det(μI - M) = μ³ + 338 μ² + 1664 μ + 562432 = (μ + 338)(μ² + 1664),

i.e. det(λI - A) = (λ + 13/4)(λ² + 2/13): eigenvalues -13/4 and ±i·√(2/13).
The characteristic coefficients are computed here from the entries
(trace, sum of the principal 2 × 2 minors, determinant), and the
factorization is checked coefficient by coefficient.  The crossing rate
Re dλ/dκ = a₂₁(3 - a₂₂)/(4(ω² + (3 - a₂₂)²)) at these data equals 169/2229
(cross-multiplied).

Scope: exact integer arithmetic only.  The invariant formula for l1, the
interval enclosures and the sign certificates of Proposition G are not
formalised here.
-/
namespace HopfIdeal

/-- 104 · A at κ = 135/26 (entries are integers: 104/2 = 52, 104·135/26 = 540,
104·135/104 = 135, 104/4 = 26) -/
def M : Fin 3 → Fin 3 → Int
  | 0, 0 => -208 | 0, 1 => 0    | 0, 2 => 52
  | 1, 0 => 104  | 1, 1 => -26  | 1, 2 => 0
  | 2, 0 => 540  | 2, 1 => -135 | 2, 2 => -104

def tr (A : Fin 3 → Fin 3 → Int) : Int := A 0 0 + A 1 1 + A 2 2

def minors (A : Fin 3 → Fin 3 → Int) : Int :=
  (A 0 0 * A 1 1 - A 0 1 * A 1 0) + (A 0 0 * A 2 2 - A 0 2 * A 2 0) + (A 1 1 * A 2 2 - A 1 2 * A 2 1)

def det (A : Fin 3 → Fin 3 → Int) : Int :=
  A 0 0 * (A 1 1 * A 2 2 - A 1 2 * A 2 1) - A 0 1 * (A 1 0 * A 2 2 - A 1 2 * A 2 0)
    + A 0 2 * (A 1 0 * A 2 1 - A 1 1 * A 2 0)

/-- coefficients (c₂, c₁, c₀) of det(μI - A) = μ³ + c₂μ² + c₁μ + c₀ -/
def charCoeffs (A : Fin 3 → Fin 3 → Int) : Int × Int × Int := (-tr A, minors A, -det A)

/-- coefficients of (μ + r)(μ² + w) = μ³ + rμ² + wμ + rw -/
def prodCoeffs (r w : Int) : Int × Int × Int := (r, w, r * w)

theorem char_poly_factors : charCoeffs M = prodCoeffs 338 1664 := by decide

/-- 338 = 104·13/4 and 1664 = 104²·2/13: the eigenvalues of A are -13/4 and ±i√(2/13) -/
theorem scaling : 338 * 4 = 104 * 13 ∧ 1664 * 13 = 104 * 104 * 2 := by decide

/-- κ_H = (2/a₂₁)(2 - 3a₂₂ + 2a₂₂/(3 - a₂₂)) at a₂₁ = 1, a₂₂ = -1/4:
2 - 3a₂₂ = 11/4 and 2a₂₂/(3 - a₂₂) = -2/13, so κ_H = 2(11·13 - 2·4)/52 = 135/26
(cross-multiplied); and ω² = -2a₂₂/(3 - a₂₂) = (1/2)/(13/4) = 2/13 -/
theorem kappa_H : 2 * (11 * 13 - 2 * 4) * 26 = 135 * 52 ∧ 1 * 4 * 13 = 2 * 2 * 13 := by decide

/-- crossing rate a₂₁ c₂/(4(ω² + c₂²)) with c₂ = 13/4, ω² = 2/13:
(13/16)/(2/13 + 169/16) = 169/2229 -/
theorem crossing_rate : 13 * 208 * 2229 = 169 * (16 * (32 + 2197)) := by decide

end HopfIdeal
