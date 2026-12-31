module
public import TangentTransport
public import Mathlib.Analysis.ODE.ExistUnique
public import Mathlib.Analysis.Calculus.ContDiff.RCLike

@[expose] public section


/-! Existence on an integration step from a bounded vector field on a ball. -/
namespace FloquetBridge

noncomputable section
open Set Metric
open scoped NNReal

theorem solution_on_ball (F : Vec3 → Vec3) (hF : ContDiff ℝ 1 F)
    {a b : ℝ} (hab : a < b) (L : ℝ≥0)
    (hbound : ∀ v ∈ closedBall (0 : Vec3) 1, ‖F v‖ ≤ (L:ℝ))
    (hsmall : (L:ℝ)*(b-a) < 1) :
    ∃ δ > (0:ℝ), ∃ w : ℝ → Vec3, w a = 0 ∧
      ∀ t ∈ Ioo (a-δ) (b+δ), HasDerivAt w (F (w t)) t := by
  let δ := (1-(L:ℝ)*(b-a))/(2*((L:ℝ)+1))
  have hδ : 0 < δ := div_pos (sub_pos.mpr hsmall) (by positivity)
  have he : δ*(2*((L:ℝ)+1)) = 1-(L:ℝ)*(b-a) := div_mul_cancel₀ _ (by positivity)
  have hδs : (L:ℝ)*(b-a+δ) ≤ 1 := by
    calc
      _ = (L:ℝ)*(b-a) + δ*(2*((L:ℝ)+1)) - δ*((L:ℝ)+2) := by ring
      _ = 1 - δ*((L:ℝ)+2) := by rw [he]; ring
      _ ≤ 1 := sub_le_self _ (mul_nonneg hδ.le (by positivity))
  obtain ⟨K, hK⟩ := hF.contDiffOn.exists_lipschitzOnWith (by norm_num : (1:WithTop ℕ∞) ≠ 0)
    (convex_closedBall _ _) (isCompact_closedBall (0:Vec3) 1)
  let t₀ : Icc (a-δ) (b+δ) := ⟨a, by constructor <;> linarith⟩
  have hp : IsPicardLindelof (fun _ v => F v) t₀ (0:Vec3) 1 0 L K := by
    refine ⟨?_, ?_, ?_, ?_⟩
    · intro t ht
      exact hK
    · intro v hv
      exact continuousOn_const
    · intro t ht v hv
      exact hbound v hv
    · change (L:ℝ) * max (b+δ-a) (a-(a-δ)) ≤ 1-0
      rw [max_eq_left (by linarith : a-(a-δ) ≤ b+δ-a)]
      nlinarith only [hδs]
  obtain ⟨w, hw, hd⟩ := hp.exists_eq_forall_mem_Icc_hasDerivWithinAt₀
  refine ⟨δ, hδ, w, hw, ?_⟩
  intro t ht
  exact (hd t ⟨ht.1.le, ht.2.le⟩).hasDerivAt (Icc_mem_nhds ht.1 ht.2)

#print axioms solution_on_ball
end
end FloquetBridge
end
