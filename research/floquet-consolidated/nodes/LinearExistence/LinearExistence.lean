module
public import TangentTransport
public import Mathlib.Analysis.ODE.ExistUnique

@[expose] public section


/-! Existence of a fundamental matrix on a padded integration step. -/
namespace FloquetBridge

noncomputable section
open Set Metric
open scoped NNReal BigOperators

theorem fundamental_small_padded (J : ℝ → RMat3) {a b δ : ℝ} (K : ℝ≥0)
    (hab : a < b) (hδ : 0 < δ)
    (hK : ∀ t ∈ Icc (a-δ) (b+δ), ‖jacMap (J t)‖ ≤ (K:ℝ))
    (hC : ContinuousOn (fun t => jacMap (J t)) (Icc (a-δ) (b+δ)))
    (hsmall : 2 * (K:ℝ) * (b-a+δ) ≤ 1) :
    ∃ A : Fin 3 → Fin 3 → ℝ → ℝ,
      (∀ i j, A i j a = if i = j then 1 else 0) ∧
      (∀ i j t, t ∈ Ioo (a-δ) (b+δ) → HasDerivAt (A i j)
        (∑ l, J t i l * A l j t) t) := by
  classical
  let t₀ : Icc (a-δ) (b+δ) := ⟨a, by constructor <;> linarith⟩
  have col (j : Fin 3) : ∃ w : ℝ → Vec3, w a = (fun i => if i = j then 1 else 0) ∧
      ∀ t ∈ Ioo (a-δ) (b+δ), HasDerivAt w (jacMap (J t) (w t)) t := by
    let v : Vec3 := fun i => if i = j then 1 else 0
    have hv : ‖v‖ ≤ 1 := by
      apply (pi_norm_le_iff_of_nonneg (by norm_num : (0:ℝ) ≤ 1)).2
      intro i
      by_cases hi : i = j <;> simp [v, hi]
    have hp : IsPicardLindelof (fun t w => jacMap (J t) w) t₀ v 1 0 (2*K) K := by
      refine ⟨?_, ?_, ?_, ?_⟩
      · intro t ht
        have hn : ‖jacMap (J t)‖₊ ≤ K :=
          NNReal.coe_le_coe.mp (by simpa using hK t ht)
        exact ((jacMap (J t)).lipschitzWith.weaken hn).lipschitzOnWith
      · intro w hw
        exact hC.clm_apply continuousOn_const
      · intro t ht w hw
        have hw' : ‖w-v‖ ≤ 1 := by simpa only [mem_closedBall, dist_eq_norm, NNReal.coe_one] using hw
        have hnorm : ‖w‖ ≤ 2 := calc
          ‖w‖ = ‖(w-v)+v‖ := by simp
          _ ≤ ‖w-v‖ + ‖v‖ := norm_add_le _ _
          _ ≤ 2 := by linarith
        change ‖jacMap (J t) w‖ ≤ 2 * (K:ℝ)
        calc
          _ ≤ ‖jacMap (J t)‖ * ‖w‖ := (jacMap (J t)).le_opNorm _
          _ ≤ (K:ℝ) * 2 := mul_le_mul (hK t ht) hnorm (norm_nonneg _) K.2
          _ = _ := by ring
      · change (2*(K:ℝ)) * max (b+δ-a) (a-(a-δ)) ≤ 1-0
        rw [max_eq_left (by linarith : a-(a-δ) ≤ b+δ-a)]
        nlinarith only [hsmall]
    obtain ⟨w, hw, hd⟩ := hp.exists_eq_forall_mem_Icc_hasDerivWithinAt₀
    refine ⟨w, hw, ?_⟩
    intro t ht
    exact (hd t ⟨ht.1.le, ht.2.le⟩).hasDerivAt (Icc_mem_nhds ht.1 ht.2)
  choose w hw hd using col
  refine ⟨fun i j t => w j t i, ?_, ?_⟩
  · intro i j
    exact congrFun (hw j) i
  · intro i j t ht
    simpa only [jacMap_apply] using (hasDerivAt_pi.mp (hd j t ht)) i

#print axioms fundamental_small_padded
end
end FloquetBridge
end
