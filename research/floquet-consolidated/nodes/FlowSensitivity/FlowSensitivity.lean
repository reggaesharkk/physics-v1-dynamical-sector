module
public import Mathlib.Analysis.ODE.Gronwall
public import Mathlib.Tactic.Ring
public import Mathlib.Tactic.Abel
public import Mathlib.Tactic.GCongr

@[expose] public section


/-! Quantitative linearization for solutions on a certified time interval. -/
namespace FloquetBridge

noncomputable section
open Set
open scoped Topology

private theorem gronwall_unit_factor (K ε t : ℝ) :
    gronwallBound 0 K ε t = ε * gronwallBound 0 K 1 t := by
  by_cases h : K = 0
  · simp only [h, gronwallBound_K0, zero_add, one_mul]
  · simp only [gronwallBound_of_K_ne_0 h, zero_mul, zero_add]
    ring

theorem flow_linearization_bound {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    (F : E → E) (J : ℝ → E →L[ℝ] E) (φ ψ u : ℝ → E)
    {a b K M : ℝ} (hab : a ≤ b) (hK : 0 ≤ K) (hM : 0 ≤ M)
    (hφ : ∀ t ∈ Icc a b, HasDerivAt φ (F (φ t)) t)
    (hψ : ∀ t ∈ Icc a b, HasDerivAt ψ (F (ψ t)) t)
    (hu : ∀ t ∈ Icc a b, HasDerivAt u (J t (u t)) t)
    (hu0 : u a = φ a - ψ a)
    (hJ : ∀ t ∈ Icc a b, ‖J t‖ ≤ K)
    (hLip : ∀ t ∈ Icc a b, ‖F (φ t) - F (ψ t)‖ ≤ K * ‖φ t - ψ t‖)
    (hRem : ∀ t ∈ Icc a b,
      ‖F (φ t) - F (ψ t) - J t (φ t - ψ t)‖ ≤ M * ‖φ t - ψ t‖^2) :
    ‖φ b - ψ b - u b‖ ≤
      (M * Real.exp (K*(b-a))^2 * gronwallBound 0 K 1 (b-a)) * ‖φ a - ψ a‖^2 := by
  let d := φ - ψ
  have hd (t : ℝ) (ht : t ∈ Icc a b) : HasDerivAt d (F (φ t) - F (ψ t)) t :=
    (hφ t ht).sub (hψ t ht)
  have hd' := norm_le_gronwallBound_of_norm_deriv_right_le
    (f := d) (f' := fun t => F (φ t) - F (ψ t)) (δ := ‖φ a - ψ a‖) (K := K) (ε := 0)
    (fun t ht => (hd t ht).continuousAt.continuousWithinAt)
    (fun t ht => (hd t ⟨ht.1, ht.2.le⟩).hasDerivWithinAt)
    (by simp [d]) (by
      intro t ht
      simpa only [add_zero, d, Pi.sub_apply] using hLip t ⟨ht.1, ht.2.le⟩)
  have hdBound (t : ℝ) (ht : t ∈ Icc a b) :
      ‖φ t - ψ t‖ ≤ ‖φ a - ψ a‖ * Real.exp (K*(b-a)) := by
    have he := hd' t ht
    rw [gronwallBound_ε0] at he
    exact he.trans (mul_le_mul_of_nonneg_left
      (Real.exp_le_exp.mpr (mul_le_mul_of_nonneg_left (sub_le_sub_right ht.2 _) hK))
      (norm_nonneg _))
  let w := d - u
  let R := fun t => F (φ t) - F (ψ t) - J t (φ t - ψ t)
  have hw (t : ℝ) (ht : t ∈ Icc a b) : HasDerivAt w (J t (w t) + R t) t := by
    have he : J t (w t) + R t = F (φ t) - F (ψ t) - J t (u t) := by
      simp only [w, d, R, Pi.sub_apply, map_sub]
      abel
    rw [he]
    exact (hd t ht).sub (hu t ht)
  let e := M * Real.exp (K*(b-a))^2 * ‖φ a - ψ a‖^2
  have hr (t : ℝ) (ht : t ∈ Icc a b) : ‖R t‖ ≤ e := by
    calc
      _ ≤ M * ‖φ t - ψ t‖^2 := hRem t ht
      _ ≤ M * (‖φ a - ψ a‖ * Real.exp (K*(b-a)))^2 := by
        gcongr
        exact hdBound t ht
      _ = e := by dsimp [e]; ring
  have hwBound := norm_le_gronwallBound_of_norm_deriv_right_le
    (f := w) (f' := fun t => J t (w t) + R t) (δ := 0) (K := K) (ε := e)
    (fun t ht => (hw t ht).continuousAt.continuousWithinAt)
    (fun t ht => (hw t ⟨ht.1, ht.2.le⟩).hasDerivWithinAt)
    (by simp [w, d, hu0]) (by
      intro t ht
      have ht' : t ∈ Icc a b := ⟨ht.1, ht.2.le⟩
      calc
        _ ≤ ‖J t (w t)‖ + ‖R t‖ := norm_add_le _ _
        _ ≤ K * ‖w t‖ + e := add_le_add
          (((J t).le_opNorm _).trans (mul_le_mul_of_nonneg_right (hJ t ht') (norm_nonneg _)))
          (hr t ht'))
  have hb := hwBound b ⟨hab, le_rfl⟩
  rw [gronwall_unit_factor] at hb
  simpa only [w, d, Pi.sub_apply, e, mul_assoc, mul_left_comm, mul_comm] using hb

#print axioms flow_linearization_bound
end
end FloquetBridge
end
