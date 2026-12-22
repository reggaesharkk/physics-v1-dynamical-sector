module
public import MatrixSensitivity
public import Mathlib.Analysis.ODE.Gronwall

@[expose] public section


/-! The variational equation transports the autonomous vector field. -/
namespace FloquetBridge
noncomputable section
open Set
open scoped Topology

theorem autonomous_variation_neutral {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    (F : E → E) (α : ℝ → E) (B : ℝ → E →L[ℝ] E) {a b : ℝ} (hab : a ≤ b)
    (hF : ContDiff ℝ 1 F)
    (hα : ∀ t ∈ Icc a b, HasDerivAt α (F (α t)) t)
    (hB0 : B a = ContinuousLinearMap.id ℝ E)
    (hB : ∀ t ∈ Icc a b, ∀ v, HasDerivAt (fun u => B u v)
      ((fderiv ℝ F (α t)) (B t v)) t) :
    B b (F (α a)) = F (α b) := by
  have hc : ContinuousOn (fun t => fderiv ℝ F (α t)) (Icc a b) :=
    (hF.continuous_fderiv (by norm_num)).comp_continuousOn
      (fun t ht => (hα t ht).continuousAt.continuousWithinAt)
  obtain ⟨K, hK⟩ := isCompact_Icc.exists_bound_of_continuousOn hc
  let u := fun t => B t (F (α a))
  let v := fun t => F (α t)
  have hu : ∀ t ∈ Icc a b, HasDerivAt u ((fderiv ℝ F (α t)) (u t)) t :=
    fun t ht => hB t ht _
  have hv : ∀ t ∈ Icc a b, HasDerivAt v ((fderiv ℝ F (α t)) (v t)) t := by
    intro t ht
    exact ((hF.differentiable (by norm_num) _).hasFDerivAt.comp_hasDerivAt t (hα t ht))
  let w := u-v
  have hw : ∀ t ∈ Icc a b, HasDerivAt w ((fderiv ℝ F (α t)) (w t)) t := by
    intro t ht
    simpa only [w, Pi.sub_apply, map_sub] using (hu t ht).sub (hv t ht)
  have h0 : w a = 0 := by simp [w, u, v, hB0]
  have hz := eq_zero_of_abs_deriv_le_mul_abs_self_of_eq_zero_right
    (f := w) (f' := fun t => (fderiv ℝ F (α t)) (w t)) (K := K) (a := a) (b := b)
    (fun t ht => (hw t ht).continuousAt.continuousWithinAt)
    (fun t ht => (hw t ⟨ht.1, ht.2.le⟩).hasDerivWithinAt) h0 (by
      intro t ht
      exact ((fderiv ℝ F (α t)).le_opNorm _).trans
        (mul_le_mul_of_nonneg_right (hK t ⟨ht.1, ht.2.le⟩) (norm_nonneg _)))
  exact sub_eq_zero.mp (hz b ⟨hab, le_rfl⟩)

theorem wall_variation_neutral {α : ℝ → State} {A : Fin 3 → Fin 3 → ℝ → ℝ}
    {a b : ℝ} (hab : a ≤ b)
    (hα : ∀ t ∈ Icc a b, HasDerivAt α (stateField wall (α t)) t)
    (hA0 : ∀ i j, A i j a = if i = j then 1 else 0)
    (hA : ∀ i j t, t ∈ Icc a b → HasDerivAt (A i j)
      (∑ l, jac3 wall (α t).1 (α t).2.1 (α t).2.2 i l * A l j t) t) :
    stateMatrix (fun i j => A i j b) (stateField wall (α a)) = stateField wall (α b) := by
  apply autonomous_variation_neutral (stateField wall) α (fun t => stateMatrix (fun i j => A i j t))
    hab ((stateField_contDiff wall : ContDiff ℝ 2 _).of_le (by norm_num)) hα
    (stateMatrix_identity A hA0)
  intro t ht v
  rw [stateField_fderiv]
  exact stateMatrix_variation_deriv A _ hA ht v

#print axioms autonomous_variation_neutral
#print axioms wall_variation_neutral
end
end FloquetBridge
end
