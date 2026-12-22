module
public import Mathlib.Analysis.Complex.Basic
public import Mathlib.Tactic.LinearCombination

@[expose] public section


/-! Quotienting the neutral tangent direction of a three-dimensional
monodromy matrix. This algebraic reduction does not establish the flow identity. -/
namespace FloquetBridge

theorem transverse_eigen {m : Fin 3 → Fin 3 → ℂ} {p r x y w z : ℂ}
    (hf₀ : m 0 0*p + m 0 1 + m 0 2*r = p)
    (hf₁ : m 1 0*p + m 1 1 + m 1 2*r = 1)
    (hf₂ : m 2 0*p + m 2 1 + m 2 2*r = r)
    (he₀ : m 0 0*x + m 0 1*y + m 0 2*w = z*x)
    (he₁ : m 1 0*x + m 1 1*y + m 1 2*w = z*y)
    (he₂ : m 2 0*x + m 2 1*y + m 2 2*w = z*w)
    (hn : x ≠ 0 ∨ y ≠ 0 ∨ w ≠ 0) (hz : z ≠ 1) :
    (x-p*y ≠ 0 ∨ w-r*y ≠ 0) ∧
    (m 0 0-p*m 1 0)*(x-p*y) + (m 0 2-p*m 1 2)*(w-r*y) = z*(x-p*y) ∧
    (m 2 0-r*m 1 0)*(x-p*y) + (m 2 2-r*m 1 2)*(w-r*y) = z*(w-r*y) := by
  constructor
  · by_contra! h
    have hx : x = p*y := sub_eq_zero.mp h.1
    have hw : w = r*y := sub_eq_zero.mp h.2
    have hy : y ≠ 0 := by
      intro hy
      subst y
      simp only [mul_zero] at hx hw
      exact hn.elim (fun h' => h' hx) (fun h' => h'.elim (fun h'' => h'' rfl) (fun h'' => h'' hw))
    have hzy : z*y = y := by
      rw [hx, hw] at he₁
      linear_combination -he₁ + y*hf₁
    apply hz
    apply mul_right_cancel₀ hy
    simpa only [one_mul] using hzy
  · constructor
    · linear_combination he₀ - p*he₁ - y*hf₀ + p*y*hf₁
    · linear_combination he₂ - r*he₁ - y*hf₂ + r*y*hf₁

#print axioms transverse_eigen
end FloquetBridge
end
