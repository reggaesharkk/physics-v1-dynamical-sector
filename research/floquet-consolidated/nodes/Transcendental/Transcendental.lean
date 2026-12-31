module
public import Mathlib.Analysis.SpecialFunctions.Trigonometric.DerivHyp
public import Mathlib.Algebra.BigOperators.Field
public import Mathlib.Tactic.Linarith
public import Mathlib.Tactic.Ring
public import Mathlib.Tactic.FieldSimp
public import Mathlib.Tactic.NormNum

@[expose] public section


/-! Real estimates underlying the exponential and tanh interval calculations.
`IntervalExponential` and `IntervalHyperbolic` prove bounded implementation soundness. -/
namespace FloquetBridge

noncomputable section

def expPartial (x : ℝ) (n : ℕ) : ℝ := ∑ i ∈ Finset.range n, x^i / (i.factorial : ℝ)

theorem exp_enclosure {x : ℝ} (hx : 0 ≤ x) (hx' : x ≤ 1) {n : ℕ} (hn : 0 < n) :
    expPartial x n ≤ Real.exp x ∧
    Real.exp x ≤ expPartial x n + 2 * (x^n / (n.factorial : ℝ)) := by
  constructor
  · exact Real.sum_le_exp_of_nonneg hx n
  · have h := Real.exp_bound' hx hx' hn
    have hn' : (0:ℝ) < n := by exact_mod_cast hn
    have hf : (0:ℝ) < n.factorial := by exact_mod_cast Nat.factorial_pos n
    have hm : ((n:ℝ)+1) / n ≤ 2 := (div_le_iff₀ hn').2 (by
      have : (1:ℝ) ≤ n := by exact_mod_cast hn
      linarith)
    have he : x^n * ((n:ℝ)+1) / ((n.factorial:ℝ) * n) =
        (x^n / (n.factorial:ℝ)) * (((n:ℝ)+1) / n) := by ring
    rw [he] at h
    unfold expPartial
    linarith [mul_le_mul_of_nonneg_left hm (show 0 ≤ x^n / (n.factorial:ℝ) by positivity)]

theorem tanh_exp (x : ℝ) : Real.tanh x = (Real.exp (2*x)-1)/(Real.exp (2*x)+1) := by
  rw [Real.tanh_eq, Real.exp_neg, show 2*x = x+x by ring, Real.exp_add]
  have h : Real.exp x ≠ 0 := (Real.exp_pos x).ne'
  have h' : Real.exp x * Real.exp x + 1 ≠ 0 := by positivity
  field_simp <;> ring

theorem fraction_mono {a b : ℝ} (ha : 0 ≤ a) (hab : a ≤ b) :
    (a-1)/(a+1) ≤ (b-1)/(b+1) := by
  apply (div_le_div_iff₀ (by linarith : 0 < a+1) (by linarith : 0 < b+1)).2
  nlinarith

theorem tanh_enclosure {x l u : ℝ} (hl : 0 ≤ l)
    (h₁ : l ≤ Real.exp (2*x)) (h₂ : Real.exp (2*x) ≤ u) :
    (l-1)/(l+1) ≤ Real.tanh x ∧ Real.tanh x ≤ (u-1)/(u+1) := by
  rw [tanh_exp]
  exact ⟨fraction_mono hl h₁, fraction_mono (Real.exp_pos _).le h₂⟩

#print axioms exp_enclosure
#print axioms tanh_enclosure
end
end FloquetBridge
end
