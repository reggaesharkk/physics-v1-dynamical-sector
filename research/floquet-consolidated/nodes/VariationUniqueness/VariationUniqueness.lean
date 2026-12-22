module
public import Mathlib.Analysis.ODE.Gronwall
public import Mathlib.Analysis.Normed.Operator.Basic

@[expose] public section


/-! Uniqueness of the linear variational equation on a bounded time interval. -/
namespace FloquetBridge

theorem linear_variation_unique {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    (J : ℝ → E →L[ℝ] E) (u v : ℝ → E) {a b K : ℝ}
    (hu : ∀ t, HasDerivAt u (J t (u t)) t)
    (hv : ∀ t, HasDerivAt v (J t (v t)) t)
    (h₀ : u a = v a) (hJ : ∀ t ∈ Set.Ico a b, ‖J t‖ ≤ K) :
    ∀ t ∈ Set.Icc a b, u t = v t := by
  have hd (t : ℝ) : HasDerivAt (u-v) (J t ((u-v) t)) t := by
    simpa only [Pi.sub_apply, map_sub] using (hu t).sub (hv t)
  have hz := eq_zero_of_abs_deriv_le_mul_abs_self_of_eq_zero_right
    (f := u-v) (f' := fun t => J t ((u-v) t)) (K := K) (a := a) (b := b)
    (fun t _ => (hd t).continuousAt.continuousWithinAt)
    (fun t _ => (hd t).hasDerivWithinAt)
    (by simp [h₀]) (by
      intro t ht
      exact ((J t).le_opNorm _).trans
        (mul_le_mul_of_nonneg_right (hJ t ht) (norm_nonneg _)))
  intro t ht
  exact sub_eq_zero.mp (hz t ht)

#print axioms linear_variation_unique
end FloquetBridge
end
