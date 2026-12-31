module
public import FlowBridge
public import Transcendental
public import FloquetCore

@[expose] public section


/-! A concrete real enclosure of the V45 e=20 wall coefficient.
The bound is derived from the real exponential estimate and exact rational arithmetic. -/
namespace FloquetBridge

noncomputable section

set_option maxHeartbeats 4000000

theorem wall_exp : wall = (Real.exp 2 + 1) / (2 * (Real.exp 2 - 1)) := by
  have he : Real.exp 2 - 1 ≠ 0 := by
    have := Real.one_lt_exp_iff.mpr (by norm_num : (0:ℝ) < 2)
    linarith
  have hp : Real.exp 2 + 1 ≠ 0 := by positivity
  rw [wall, tanh_exp]
  norm_num only [mul_one]
  field_simp [he, hp]
  <;> ring

theorem wall_from_exp {l u : ℝ} (hl : 1 < l)
    (h₁ : l ≤ Real.exp 2) (h₂ : Real.exp 2 ≤ u) :
    (u+1)/(2*(u-1)) ≤ wall ∧ wall ≤ (l+1)/(2*(l-1)) := by
  rw [wall_exp]
  have hu : 1 < u := lt_of_lt_of_le (lt_of_lt_of_le hl h₁) h₂
  have he : 1 < Real.exp 2 := lt_of_lt_of_le hl h₁
  constructor
  · apply (div_le_div_iff₀ (by linarith : 0 < 2*(u-1))
      (by linarith : 0 < 2*(Real.exp 2-1))).2
    nlinarith
  · apply (div_le_div_iff₀ (by linarith : 0 < 2*(Real.exp 2-1))
      (by linarith : 0 < 2*(l-1))).2
    nlinarith

theorem wall_certificate : Contains FloquetV45.S FloquetV45.wallR wall := by
  let x : ℝ := 1/2
  let l := expPartial x 49
  let u := l + 2 * (x^49 / (((49:ℕ).factorial) : ℝ))
  have hex : l ≤ Real.exp x ∧ Real.exp x ≤ u :=
    exp_enclosure (by dsimp [x]; norm_num) (by dsimp [x]; norm_num) (by decide : 0 < 49)
  have hl : 1 < l := by
    dsimp [l, x, expPartial]
    norm_num [Finset.sum_range_succ]
  have he : Real.exp 2 = (Real.exp x)^4 := by
    rw [← Real.exp_nat_mul]
    congr 1
    dsimp [x]
    norm_num
  have h₁ : l^4 ≤ Real.exp 2 := by
    rw [he]
    exact pow_le_pow_left₀ (by linarith) hex.1 _
  have h₂ : Real.exp 2 ≤ u^4 := by
    rw [he]
    exact pow_le_pow_left₀ (Real.exp_pos _).le hex.2 _
  have hl' : 1 < l^4 := by
    have : 0 < l := by linarith
    nlinarith [sq_nonneg (l^2 - 1)]
  have hw := wall_from_exp hl' h₁ h₂
  have hs : (0:ℝ) ≤ (FloquetV45.S : ℝ) := by exact_mod_cast (show 0 ≤ FloquetV45.S by decide)
  have hlo : ((FloquetV45.wallR.1 : ℤ) : ℝ) ≤
      ((u^4+1)/(2*(u^4-1))) * (FloquetV45.S : ℝ) := by
    dsimp [u, l, x, expPartial, FloquetV45.wallR, FloquetV45.S]
    norm_num [Finset.sum_range_succ]
  have hhi : ((l^4+1)/(2*(l^4-1))) * (FloquetV45.S : ℝ) ≤
      ((FloquetV45.wallR.2 : ℤ) : ℝ) := by
    dsimp [l, x, expPartial, FloquetV45.wallR, FloquetV45.S]
    norm_num [Finset.sum_range_succ]
  exact ⟨hlo.trans (mul_le_mul_of_nonneg_right hw.1 hs),
    (mul_le_mul_of_nonneg_right hw.2 hs).trans hhi⟩

#print axioms wall_certificate
end
end FloquetBridge
end
