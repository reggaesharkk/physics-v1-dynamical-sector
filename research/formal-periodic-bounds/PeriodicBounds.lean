import Mathlib.Analysis.SpecialFunctions.Trigonometric.Deriv
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Bounds
import Mathlib.Analysis.Calculus.Taylor
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith

namespace PeriodicBounds

noncomputable def surplus (s : ℝ → ℝ) (q x : ℝ) : ℝ :=
  (x-q) * (s x-s q) / s x

theorem mean_split
    (s : ℝ → ℝ) (q x : ℝ)
    (hp : 0 < s x) :
    x-q =
      s q * ((x-q)/s x) +
      surplus s q x := by
  unfold surplus
  field_simp [ne_of_gt hp] <;> ring

theorem surplus_nonneg
    (s : ℝ → ℝ)
    (hm : StrictMono s)
    (q x : ℝ)
    (hp : 0 < s x) :
    0 ≤ surplus s q x := by
  unfold surplus
  rcases le_total x q with h | h
  · exact div_nonneg
      (mul_nonneg_of_nonpos_of_nonpos
        (sub_nonpos.mpr h)
        (sub_nonpos.mpr (hm.monotone h)))
      hp.le
  · exact div_nonneg
      (mul_nonneg
        (sub_nonneg.mpr h)
        (sub_nonneg.mpr (hm.monotone h)))
      hp.le

theorem surplus_strict
    (s : ℝ → ℝ)
    (hm : StrictMono s)
    (q x : ℝ)
    (hp : 0 < s x)
    (hne : x ≠ q) :
    0 < surplus s q x := by
  unfold surplus
  rcases lt_or_gt_of_ne hne with h | h
  · exact div_pos
      (mul_pos_of_neg_of_neg
        (sub_neg.mpr h)
        (sub_neg.mpr (hm h)))
      hp
  · exact div_pos
      (mul_pos
        (sub_pos.mpr h)
        (sub_pos.mpr (hm h)))
      hp

theorem feedback_identity
    (s : ℝ → ℝ)
    (q x eps : ℝ)
    (hp : 0 < s x)
    (he : 0 < eps) :
    (x-q) *
      ((1-(s x)^2)/eps -
       (1-(s q)^2)/eps) / s x =
    -((s x+s q)/eps) * surplus s q x := by
  unfold surplus
  field_simp [ne_of_gt hp, ne_of_gt he] <;> ring

theorem feedback_bound
    (s : ℝ → ℝ)
    (hm : StrictMono s)
    (q x eps m : ℝ)
    (hp : 0 < s x)
    (he : 0 < eps)
    (hx : s m ≤ s x)
    (hq : s m ≤ s q) :
    (x-q) *
      ((1-(s x)^2)/eps -
       (1-(s q)^2)/eps) / s x ≤
    -(2*s m/eps) * surplus s q x := by
  rw [feedback_identity s q x eps hp he]
  have h₁ : 2*s m ≤ s x+s q := by
    linarith
  have h₂ :
      2*s m/eps ≤ (s x+s q)/eps :=
    div_le_div_of_nonneg_right h₁ he.le
  have h₃ := mul_le_mul_of_nonneg_right h₂
    (surplus_nonneg s hm q x hp)
  linarith

#print axioms mean_split
#print axioms surplus_nonneg
#print axioms surplus_strict
#print axioms feedback_identity
#print axioms feedback_bound

end PeriodicBounds
