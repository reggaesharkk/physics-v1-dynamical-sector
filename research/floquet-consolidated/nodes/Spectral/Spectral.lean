module
public import Mathlib.Analysis.SpecialFunctions.Trigonometric.DerivHyp
public import Mathlib.Tactic.Linarith
public import Mathlib.Tactic.Ring

@[expose] public section


/-! A two-dimensional transverse derivative with a strict row-sum bound
has no complex eigenvalue on or outside the unit circle. -/

namespace FloquetBridge

private theorem row_bound (a b : ℝ) (u v : ℂ) (h : ‖v‖ ≤ ‖u‖) :
    ‖(a : ℂ) * u + (b : ℂ) * v‖ ≤ (|a| + |b|) * ‖u‖ := by
  calc
    _ ≤ ‖(a : ℂ) * u‖ + ‖(b : ℂ) * v‖ := norm_add_le _ _
    _ = |a| * ‖u‖ + |b| * ‖v‖ := by simp [norm_mul, Complex.norm_real, Real.norm_eq_abs]
    _ ≤ _ := by nlinarith [mul_le_mul_of_nonneg_left h (abs_nonneg b)]

theorem eigenvalue_lt_one {a b c d : ℝ}
    (h₁ : |a| + |b| < 1) (h₂ : |c| + |d| < 1)
    {z u v : ℂ} (hn : u ≠ 0 ∨ v ≠ 0)
    (hu : (a : ℂ) * u + (b : ℂ) * v = z * u)
    (hv : (c : ℂ) * u + (d : ℂ) * v = z * v) : ‖z‖ < 1 := by
  by_cases h : ‖v‖ ≤ ‖u‖
  · have hp : 0 < ‖u‖ := norm_pos_iff.mpr (by
      intro hz
      subst u
      have hvz : v = 0 := norm_eq_zero.mp (le_antisymm (by simpa using h) (norm_nonneg _))
      exact hn.elim (fun hu => hu rfl) (fun hv => hv hvz))
    have hb : ‖z‖ * ‖u‖ ≤ (|a| + |b|) * ‖u‖ := by
      rw [← norm_mul, ← hu]
      exact row_bound a b u v h
    have hl := hb.trans_lt (mul_lt_mul_of_pos_right h₁ hp)
    exact lt_of_mul_lt_mul_right (by simpa only [one_mul] using hl) (le_of_lt hp)
  · have h' : ‖u‖ ≤ ‖v‖ := le_of_lt (lt_of_not_ge h)
    have hp : 0 < ‖v‖ := norm_pos_iff.mpr (by
      intro hz
      subst v
      have huz : u = 0 := norm_eq_zero.mp (le_antisymm (by simpa using h') (norm_nonneg _))
      exact hn.elim (fun hu => hu huz) (fun hv => hv rfl))
    have hb : ‖z‖ * ‖v‖ ≤ (|d| + |c|) * ‖v‖ := by
      rw [← norm_mul, ← hv]
      simpa only [add_comm] using row_bound d c v u h'
    have hl := hb.trans_lt (mul_lt_mul_of_pos_right (by simpa [add_comm] using h₂) hp)
    exact lt_of_mul_lt_mul_right (by simpa only [one_mul] using hl) (le_of_lt hp)

#print axioms eigenvalue_lt_one

end FloquetBridge
end
