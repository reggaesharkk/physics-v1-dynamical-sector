module
public import FlowSensitivity
public import QuadraticField
public import Mathlib.Analysis.Asymptotics.Lemmas

@[expose] public section


/-! The endpoint derivative follows from actual solution curves and their
variational equation on a common interval. -/
namespace FloquetBridge

noncomputable section
open Set Filter Asymptotics
open scoped Topology NNReal

theorem flow_endpoint_hasFDerivAt {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    (F : E → E) (φ : E → ℝ → E) (B : ℝ → E →L[ℝ] E) {s : Set E}
    {a b : ℝ} {x : E} {K M : ℝ≥0} (hab : a ≤ b) (hs : Convex ℝ s)
    (hF : ∀ z ∈ s, HasFDerivAt F (fderiv ℝ F z) z)
    (hLip : LipschitzOnWith K F s) (hD : LipschitzOnWith M (fderiv ℝ F) s)
    (hxa : φ x a = x)
    (hx : ∀ t ∈ Icc a b, φ x t ∈ s ∧ HasDerivAt (φ x) (F (φ x t)) t)
    (hy : ∀ᶠ y in 𝓝 x, φ y a = y ∧
      ∀ t ∈ Icc a b, φ y t ∈ s ∧ HasDerivAt (φ y) (F (φ y t)) t)
    (hJ : ∀ t ∈ Icc a b, ‖fderiv ℝ F (φ x t)‖ ≤ (K:ℝ))
    (hB0 : B a = ContinuousLinearMap.id ℝ E)
    (hB : ∀ t ∈ Icc a b, ∀ v, HasDerivAt (fun u => B u v)
      ((fderiv ℝ F (φ x t)) (B t v)) t) :
    HasFDerivAt (fun y => φ y b) (B b) x := by
  let C := (M:ℝ) * Real.exp ((K:ℝ)*(b-a))^2 * gronwallBound 0 (K:ℝ) 1 (b-a)
  have herr : ∀ᶠ y in 𝓝 x,
      ‖φ y b - φ x b - B b (y-x)‖ ≤ C * ‖y-x‖^2 := by
    filter_upwards [hy] with y hy
    have hl (t : ℝ) (ht : t ∈ Icc a b) :
        ‖F (φ y t) - F (φ x t)‖ ≤ (K:ℝ) * ‖φ y t - φ x t‖ := by
      simpa only [dist_eq_norm] using hLip.dist_le_mul (φ y t) (hy.2 t ht).1
        (φ x t) (hx t ht).1
    have hr (t : ℝ) (ht : t ∈ Icc a b) :
        ‖F (φ y t) - F (φ x t) - (fderiv ℝ F (φ x t)) (φ y t - φ x t)‖ ≤
          (M:ℝ) * ‖φ y t - φ x t‖^2 :=
      quadratic_field_on_convex F (fderiv ℝ F) hs hF hD (hx t ht).1 (hy.2 t ht).1
    have h0 : B a (y-x) = φ y a - φ x a := by simp [hB0, hy.1, hxa]
    have hb := flow_linearization_bound F (fun t => fderiv ℝ F (φ x t))
      (φ y) (φ x) (fun t => B t (y-x)) hab K.2 M.2
      (fun t ht => (hy.2 t ht).2) (fun t ht => (hx t ht).2)
      (fun t ht => hB t ht (y-x)) h0 hJ hl hr
    rw [hy.1, hxa] at hb
    dsimp only [C]
    exact hb
  have ho : (fun y => φ y b - φ x b - B b (y-x)) =O[𝓝 x]
      (fun y => ‖y-x‖^2) := by
    apply IsBigO.of_bound C
    filter_upwards [herr] with y h
    simpa only [Real.norm_eq_abs, abs_pow, abs_norm] using h
  apply HasFDerivAt.of_isLittleO
  exact ho.trans_isLittleO (isLittleO_pow_sub_sub x (by decide : 1 < 2))

#print axioms flow_endpoint_hasFDerivAt
end
end FloquetBridge
end
