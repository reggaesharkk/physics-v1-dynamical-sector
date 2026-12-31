module
public import Mathlib.Analysis.Calculus.IteratedDeriv.Lemmas
public import Mathlib.Algebra.BigOperators.Field
public import Mathlib.Analysis.SpecialFunctions.Trigonometric.DerivHyp
public import Mathlib.Tactic.FieldSimp
public import Mathlib.Tactic.Ring
public import Mathlib.Tactic.NormNum

@[expose] public section


/-! Normalized real Taylor coefficients and the differential recurrence. -/

namespace FloquetBridge

noncomputable section

def coeff (f : ℝ → ℝ) (n : ℕ) (t : ℝ) : ℝ :=
  iteratedDeriv n f t / (n.factorial : ℝ)

theorem coeff_deriv (f : ℝ → ℝ) (n : ℕ) (t : ℝ) :
    coeff (deriv f) n t = (n + 1 : ℕ) * coeff f (n + 1) t := by
  have hn : (n.factorial : ℝ) ≠ 0 := by exact_mod_cast Nat.factorial_ne_zero n
  unfold coeff
  rw [← iteratedDeriv_succ', Nat.factorial_succ]
  push_cast
  field_simp

theorem coeff_ode (f g : ℝ → ℝ) (h : ∀ t, HasDerivAt f (g t) t)
    (n : ℕ) (t : ℝ) : coeff g n t = (n + 1 : ℕ) * coeff f (n + 1) t := by
  have hg : deriv f = g := funext fun x => (h x).deriv
  rw [← hg]
  exact coeff_deriv f n t

theorem coeff_mul {f g : ℝ → ℝ} {n : ℕ} {t : ℝ}
    (hf : ContDiffAt ℝ n f t) (hg : ContDiffAt ℝ n g t) :
    coeff (f * g) n t = ∑ i ∈ Finset.range (n+1), coeff f i t * coeff g (n-i) t := by
  unfold coeff
  rw [iteratedDeriv_mul hf hg, Finset.sum_div]
  apply Finset.sum_congr rfl
  intro i hi
  have hi' : i ≤ n := Nat.lt_succ_iff.mp (Finset.mem_range.mp hi)
  have hfact : (n.choose i : ℝ) * (i.factorial : ℝ) * ((n-i).factorial : ℝ) =
      (n.factorial : ℝ) := by
    exact_mod_cast Nat.choose_mul_factorial_mul_factorial hi'
  have h₁ : (i.factorial : ℝ) ≠ 0 := by exact_mod_cast Nat.factorial_ne_zero i
  have h₂ : ((n-i).factorial : ℝ) ≠ 0 := by exact_mod_cast Nat.factorial_ne_zero (n-i)
  have h₃ : (n.factorial : ℝ) ≠ 0 := by exact_mod_cast Nat.factorial_ne_zero n
  rw [div_mul_div_comm]
  apply (div_eq_div_iff h₃ (mul_ne_zero h₁ h₂)).2
  rw [← hfact]
  ring

theorem coeff_sum {ι : Type*} (s : Finset ι) (f : ι → ℝ → ℝ) {n : ℕ} {t : ℝ}
    (hf : ∀ i ∈ s, ContDiffAt ℝ n (f i) t) :
    coeff (fun x => ∑ i ∈ s, f i x) n t = ∑ i ∈ s, coeff (f i) n t := by
  unfold coeff
  rw [iteratedDeriv_fun_sum hf, Finset.sum_div]

theorem coeff_variation {ι : Type*} [Fintype ι]
    (f : ι → ℝ → ℝ) (J : ι → ι → ℝ → ℝ)
    (h : ∀ i x, HasDerivAt (f i) (∑ j, J i j x * f j x) x)
    {n : ℕ} {t : ℝ} (hf : ∀ j, ContDiffAt ℝ n (f j) t)
    (hJ : ∀ i j, ContDiffAt ℝ n (J i j) t) (i : ι) :
    ((n+1:ℕ):ℝ) * coeff (f i) (n+1) t =
      ∑ j, ∑ k ∈ Finset.range (n+1), coeff (J i j) k t * coeff (f j) (n-k) t := by
  classical
  calc
    _ = coeff (fun x => ∑ j, J i j x * f j x) n t :=
      (coeff_ode (f i) _ (h i) n t).symm
    _ = ∑ j, coeff (fun x => J i j x * f j x) n t :=
      coeff_sum Finset.univ _ (by intro j _; exact (hJ i j).mul (hf j))
    _ = _ := by
      apply Finset.sum_congr rfl
      intro j _
      exact coeff_mul (hJ i j) (hf j)

#print axioms coeff_deriv
#print axioms coeff_ode
#print axioms coeff_mul
#print axioms coeff_variation

end
end FloquetBridge
end
