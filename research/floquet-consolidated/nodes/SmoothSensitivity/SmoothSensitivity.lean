module
public import FlowDifferentiability
public import Mathlib.Analysis.Calculus.ContDiff.RCLike
public import Mathlib.Analysis.Calculus.ContDiff.Comp

@[expose] public section


/-! Smoothness on a compact convex enclosure supplies the analytic constants. -/
namespace FloquetBridge

noncomputable section
open Set Filter
open scoped Topology NNReal

theorem smooth_flow_endpoint_hasFDerivAt {E : Type*}
    [NormedAddCommGroup E] [NormedSpace ℝ E]
    (F : E → E) (φ : E → ℝ → E) (B : ℝ → E →L[ℝ] E) {s : Set E}
    {a b : ℝ} {x : E} (hab : a ≤ b) (hs : Convex ℝ s) (hc : IsCompact s)
    (hF : ContDiff ℝ 2 F) (hxa : φ x a = x)
    (hx : ∀ t ∈ Icc a b, φ x t ∈ s ∧ HasDerivAt (φ x) (F (φ x t)) t)
    (hy : ∀ᶠ y in 𝓝 x, φ y a = y ∧
      ∀ t ∈ Icc a b, φ y t ∈ s ∧ HasDerivAt (φ y) (F (φ y t)) t)
    (hB0 : B a = ContinuousLinearMap.id ℝ E)
    (hB : ∀ t ∈ Icc a b, ∀ v, HasDerivAt (fun u => B u v)
      ((fderiv ℝ F (φ x t)) (B t v)) t) :
    HasFDerivAt (fun y => φ y b) (B b) x := by
  have hF1 : ContDiff ℝ 1 F := hF.of_le (by norm_num)
  have hD1 : ContDiff ℝ 1 (fderiv ℝ F) := hF.fderiv_right (by norm_num)
  obtain ⟨K₁, hK₁⟩ := hF1.contDiffOn.exists_lipschitzOnWith
    (by norm_num : (1 : WithTop ℕ∞) ≠ 0) hs hc
  obtain ⟨M, hM⟩ := hD1.contDiffOn.exists_lipschitzOnWith
    (by norm_num : (1 : WithTop ℕ∞) ≠ 0) hs hc
  obtain ⟨L, hL⟩ := hc.exists_bound_of_continuousOn
    (hF.continuous_fderiv (by norm_num)).continuousOn
  let K := max K₁ (Real.toNNReal L)
  have hK : LipschitzOnWith K F s := hK₁.weaken (le_max_left _ _)
  have hJ : ∀ t ∈ Icc a b, ‖fderiv ℝ F (φ x t)‖ ≤ (K:ℝ) := by
    intro t ht
    exact (hL _ (hx t ht).1).trans ((Real.le_coe_toNNReal L).trans
      (by exact_mod_cast (le_max_right K₁ (Real.toNNReal L))))
  exact flow_endpoint_hasFDerivAt F φ B hab hs
    (fun z _ => (hF1.differentiable (by norm_num) z).hasFDerivAt)
    hK hM hxa hx hy hJ hB0 hB

#print axioms smooth_flow_endpoint_hasFDerivAt
end
end FloquetBridge
end
