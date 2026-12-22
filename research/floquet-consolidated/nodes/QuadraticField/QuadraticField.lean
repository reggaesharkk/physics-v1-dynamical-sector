module
public import Mathlib.Analysis.Calculus.MeanValue
public import Mathlib.Analysis.Calculus.FDeriv.Add
public import Mathlib.Tactic.Ring

@[expose] public section


/-! A derivative Lipschitz bound gives a quadratic field remainder. -/
namespace FloquetBridge

noncomputable section
open Set
open scoped NNReal

theorem quadratic_field_on_convex {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    (F : E → E) (D : E → E →L[ℝ] E) {s : Set E} {M : ℝ≥0}
    (hs : Convex ℝ s) (hF : ∀ x ∈ s, HasFDerivAt F (D x) x)
    (hD : LipschitzOnWith M D s) {x y : E} (hx : x ∈ s) (hy : y ∈ s) :
    ‖F y - F x - D x (y-x)‖ ≤ (M:ℝ) * ‖y-x‖^2 := by
  let G : E → E := fun z => F z - D x z
  have hg (z : E) (hz : z ∈ segment ℝ x y) :
      HasFDerivAt G (D z - D x) z :=
    (hF z (hs.segment_subset hx hy hz)).sub (D x).hasFDerivAt
  have hb (z : E) (hz : z ∈ segment ℝ x y) : ‖D z - D x‖ ≤ (M:ℝ) * ‖y-x‖ := by
    calc
      _ ≤ (M:ℝ) * ‖z-x‖ := by
        simpa only [dist_eq_norm] using hD.dist_le_mul z (hs.segment_subset hx hy hz) x hx
      _ ≤ _ := mul_le_mul_of_nonneg_left (norm_sub_le_of_mem_segment hz) M.2
  have he := (convex_segment x y).norm_image_sub_le_of_norm_hasFDerivWithin_le
    (fun z hz => (hg z hz).hasFDerivWithinAt) hb
    (left_mem_segment ℝ x y) (right_mem_segment ℝ x y)
  have hEq : F y - F x - D x (y-x) = G y - G x := by
    simp only [G, map_sub]
    abel
  rw [hEq]
  calc
    _ ≤ (M:ℝ) * ‖y-x‖ * ‖y-x‖ := he
    _ = _ := by ring

#print axioms quadratic_field_on_convex
end
end FloquetBridge
end
