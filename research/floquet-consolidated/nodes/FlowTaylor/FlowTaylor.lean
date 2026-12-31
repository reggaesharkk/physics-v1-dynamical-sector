module
public import TaylorBridge
public import Mathlib.Analysis.Calculus.Taylor
public import Mathlib.Tactic.Ring

@[expose] public section


/-! A real Taylor remainder bound in the same normalized coefficients used by
the variational recurrence. The concrete derivative bounds are still open. -/
namespace FloquetBridge

noncomputable section

def polynomial (f : ℝ → ℝ) (n : ℕ) (a b : ℝ) : ℝ :=
  ∑ k ∈ Finset.range (n+1), coeff f k a * (b-a)^k

theorem polynomial_eq {f : ℝ → ℝ} {n : ℕ} {a b : ℝ}
    (hf : ContDiff ℝ (n+1) f) (hab : a ≠ b) :
    taylorWithinEval f n (Set.uIcc a b) a b = polynomial f n a b := by
  rw [taylor_within_apply]
  unfold polynomial
  apply Finset.sum_congr rfl
  intro k hk
  have hk' : k ≤ n+1 := (Nat.le_of_lt (Finset.mem_range.mp hk))
  have hfk : ContDiffAt ℝ k f a :=
    (hf.of_le (by exact_mod_cast hk')).contDiffAt
  rw [iteratedDerivWithin_eq_iteratedDeriv (uniqueDiffOn_uIcc hab) hfk Set.left_mem_uIcc]
  simp only [smul_eq_mul, coeff, div_eq_mul_inv]
  ring

theorem polynomial_error {f : ℝ → ℝ} {n : ℕ} {a b C : ℝ}
    (hf : ContDiff ℝ (n+1) f) (hab : a ≠ b)
    (hC : ∀ y ∈ Set.uIcc a b, |iteratedDeriv (n+1) f y| ≤ C) :
    |f b - polynomial f n a b| ≤ C * |b-a|^(n+1) / ((n+1).factorial : ℝ) := by
  obtain ⟨y, hy, he⟩ := taylor_mean_remainder_lagrange_iteratedDeriv hab hf.contDiffOn
  rw [polynomial_eq hf hab] at he
  rw [he, abs_div, abs_mul, abs_pow, abs_of_pos (by positivity : (0:ℝ) < (n+1).factorial)]
  exact div_le_div_of_nonneg_right
    (mul_le_mul_of_nonneg_right
      (hC y (show y ∈ Set.uIcc a b from ⟨le_of_lt hy.1, le_of_lt hy.2⟩)) (by positivity))
    (by positivity)

#print axioms polynomial_eq
#print axioms polynomial_error
end
end FloquetBridge
end
