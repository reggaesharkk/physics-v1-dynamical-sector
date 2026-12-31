import Mathlib

namespace FloquetV41
open Set
open scoped BigOperators
set_option maxHeartbeats 8000000
set_option maxRecDepth 10000

-- V37 exp_point: sum k=0,...,48, with two times the first omitted term.
theorem exp48 (x : ℝ) (hx : 0 ≤ x) (hu : x ≤ 1/2) :
    (∑ k ∈ Finset.range 49, x^k / (k.factorial : ℝ)) ≤ Real.exp x ∧
    Real.exp x ≤ (∑ k ∈ Finset.range 49, x^k / (k.factorial : ℝ)) +
      2 * (x^49 / ((49 : ℕ).factorial : ℝ)) := by
  refine ⟨Real.sum_le_exp_of_nonneg hx 49, ?_⟩
  have h := Real.exp_bound' hx (show x ≤ 1 by linarith) (n := 49) (by decide)
  have hn : 0 ≤ x^49 / ((49 : ℕ).factorial : ℝ) := by positivity
  have he : x^49 * (↑(49 : ℕ) + 1) / (↑((49 : ℕ).factorial) * ↑(49 : ℕ)) =
      (x^49 / ((49 : ℕ).factorial : ℝ)) * (50/49 : ℝ) := by
    norm_num [div_eq_mul_inv, Nat.factorial] <;> ring
  have htail : x^49 / ((49 : ℕ).factorial : ℝ) * (50/49 : ℝ) ≤
      2 * (x^49 / ((49 : ℕ).factorial : ℝ)) := by nlinarith only [hn]
  have ht : x^49 * (↑(49 : ℕ) + 1) / (↑((49 : ℕ).factorial) * ↑(49 : ℕ)) ≤
      2 * (x^49 / ((49 : ℕ).factorial : ℝ)) := by rw [he]; exact htail
  exact h.trans (add_le_add le_rfl ht)

-- Squaring and reciprocal identities used by range reduction.
theorem exp_square (x : ℝ) : Real.exp (2*x) = Real.exp x * Real.exp x := by
  rw [two_mul, Real.exp_add]

theorem exp_recip (x : ℝ) : Real.exp (-x) = 1 / Real.exp x := by
  rw [Real.exp_neg, one_div]

theorem exp_endpoint (a x b : ℝ) (ha : a ≤ x) (hb : x ≤ b) :
    Real.exp a ≤ Real.exp x ∧ Real.exp x ≤ Real.exp b :=
  ⟨Real.exp_le_exp.mpr ha, Real.exp_le_exp.mpr hb⟩

-- V37 tanh_point uses this expression and oddness.
theorem tanh_exp_formula (x : ℝ) : Real.tanh x =
    (Real.exp (2*x)-1)/(Real.exp (2*x)+1) := by
  rw [Real.tanh_eq, Real.exp_neg, exp_square]
  have hp : 0 < Real.exp x := Real.exp_pos x
  have h1 : Real.exp x + (Real.exp x)⁻¹ ≠ 0 := by positivity
  have h2 : Real.exp x * Real.exp x + 1 ≠ 0 := by positivity
  field_simp [ne_of_gt hp, h1, h2] <;> ring

theorem tanh_fraction_monotone (a b : ℝ) (ha : 0 < a) (hab : a ≤ b) :
    (a-1)/(a+1) ≤ (b-1)/(b+1) := by
  have hb : 0 < b := lt_of_lt_of_le ha hab
  apply (div_le_div_iff₀ (by linarith : 0 < a+1) (by linarith : 0 < b+1)).2
  nlinarith only [hab]

theorem tanh_endpoint (a x b : ℝ) (ha : a ≤ x) (hb : x ≤ b) :
    Real.tanh a ≤ Real.tanh x ∧ Real.tanh x ≤ Real.tanh b := by
  simp only [tanh_exp_formula]
  exact ⟨tanh_fraction_monotone _ _ (Real.exp_pos _) (Real.exp_le_exp.mpr (by linarith)),
    tanh_fraction_monotone _ _ (Real.exp_pos _) (Real.exp_le_exp.mpr (by linarith))⟩

-- General Lagrange bound, centered at zero, valid for either sign of x.
theorem unit_derivative_remainder (f : ℝ → ℝ) (n : ℕ) (x : ℝ)
    (hx : x ≠ 0) (hu : |x| ≤ 1)
    (hf : ContDiffOn ℝ (n+1) f (uIcc 0 x))
    (hd : ∀ t ∈ uIoo 0 x, |iteratedDeriv (n+1) f t| ≤ 1) :
    |f x - taylorWithinEval f n (uIcc 0 x) 0 x| ≤ 1 / ((n+1).factorial : ℝ) := by
  obtain ⟨t, ht, he⟩ := taylor_mean_remainder_lagrange_iteratedDeriv (Ne.symm hx) hf
  have hp : |x|^(n+1) ≤ 1 := by
    simpa using pow_le_pow_left₀ (abs_nonneg x) hu (n+1)
  have hfac : 0 < ((n+1).factorial : ℝ) := by positivity
  rw [he, sub_zero, abs_div, abs_mul, abs_pow, abs_of_pos hfac]
  apply (div_le_div_iff_of_pos_right hfac).2
  calc
    |iteratedDeriv (n+1) f t| * |x|^(n+1) ≤ 1 * 1 :=
      mul_le_mul (hd t ht) hp (by positivity) (by norm_num)
    _ = 1 := by ring

-- The actual polynomials, as used by V38 (not a freely supplied Taylor polynomial).
noncomputable def sinPoly (x : ℝ) : ℝ :=
  (1 : ℝ) * x^1 / (1 : ℝ) +
  (-1 : ℝ) * x^3 / (6 : ℝ) +
  (1 : ℝ) * x^5 / (120 : ℝ) +
  (-1 : ℝ) * x^7 / (5040 : ℝ) +
  (1 : ℝ) * x^9 / (362880 : ℝ) +
  (-1 : ℝ) * x^11 / (39916800 : ℝ) +
  (1 : ℝ) * x^13 / (6227020800 : ℝ) +
  (-1 : ℝ) * x^15 / (1307674368000 : ℝ) +
  (1 : ℝ) * x^17 / (355687428096000 : ℝ) +
  (-1 : ℝ) * x^19 / (121645100408832000 : ℝ) +
  (1 : ℝ) * x^21 / (51090942171709440000 : ℝ) +
  (-1 : ℝ) * x^23 / (25852016738884976640000 : ℝ) +
  (1 : ℝ) * x^25 / (15511210043330985984000000 : ℝ) +
  (-1 : ℝ) * x^27 / (10888869450418352160768000000 : ℝ) +
  (1 : ℝ) * x^29 / (8841761993739701954543616000000 : ℝ) +
  (-1 : ℝ) * x^31 / (8222838654177922817725562880000000 : ℝ)

theorem sin_poly_eq (x : ℝ) (hx : x ≠ 0) :
    taylorWithinEval Real.sin 31 (uIcc 0 x) 0 x = sinPoly x := by
  have hs (k : ℕ) : iteratedDerivWithin k Real.sin (uIcc 0 x) 0 =
      iteratedDeriv k Real.sin 0 :=
    iteratedDerivWithin_eq_iteratedDeriv (uniqueDiffOn_uIcc (Ne.symm hx))
      Real.contDiff_sin.contDiffAt left_mem_uIcc
  have d0 : iteratedDeriv 0 Real.sin 0 = (0 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_even_sin 0) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d1 : iteratedDeriv 1 Real.sin 0 = (1 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_odd_sin 0) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d2 : iteratedDeriv 2 Real.sin 0 = (0 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_even_sin 1) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d3 : iteratedDeriv 3 Real.sin 0 = (-1 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_odd_sin 1) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d4 : iteratedDeriv 4 Real.sin 0 = (0 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_even_sin 2) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d5 : iteratedDeriv 5 Real.sin 0 = (1 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_odd_sin 2) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d6 : iteratedDeriv 6 Real.sin 0 = (0 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_even_sin 3) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d7 : iteratedDeriv 7 Real.sin 0 = (-1 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_odd_sin 3) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d8 : iteratedDeriv 8 Real.sin 0 = (0 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_even_sin 4) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d9 : iteratedDeriv 9 Real.sin 0 = (1 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_odd_sin 4) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d10 : iteratedDeriv 10 Real.sin 0 = (0 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_even_sin 5) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d11 : iteratedDeriv 11 Real.sin 0 = (-1 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_odd_sin 5) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d12 : iteratedDeriv 12 Real.sin 0 = (0 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_even_sin 6) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d13 : iteratedDeriv 13 Real.sin 0 = (1 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_odd_sin 6) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d14 : iteratedDeriv 14 Real.sin 0 = (0 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_even_sin 7) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d15 : iteratedDeriv 15 Real.sin 0 = (-1 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_odd_sin 7) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d16 : iteratedDeriv 16 Real.sin 0 = (0 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_even_sin 8) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d17 : iteratedDeriv 17 Real.sin 0 = (1 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_odd_sin 8) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d18 : iteratedDeriv 18 Real.sin 0 = (0 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_even_sin 9) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d19 : iteratedDeriv 19 Real.sin 0 = (-1 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_odd_sin 9) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d20 : iteratedDeriv 20 Real.sin 0 = (0 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_even_sin 10) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d21 : iteratedDeriv 21 Real.sin 0 = (1 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_odd_sin 10) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d22 : iteratedDeriv 22 Real.sin 0 = (0 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_even_sin 11) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d23 : iteratedDeriv 23 Real.sin 0 = (-1 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_odd_sin 11) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d24 : iteratedDeriv 24 Real.sin 0 = (0 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_even_sin 12) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d25 : iteratedDeriv 25 Real.sin 0 = (1 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_odd_sin 12) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d26 : iteratedDeriv 26 Real.sin 0 = (0 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_even_sin 13) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d27 : iteratedDeriv 27 Real.sin 0 = (-1 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_odd_sin 13) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d28 : iteratedDeriv 28 Real.sin 0 = (0 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_even_sin 14) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d29 : iteratedDeriv 29 Real.sin 0 = (1 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_odd_sin 14) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d30 : iteratedDeriv 30 Real.sin 0 = (0 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_even_sin 15) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d31 : iteratedDeriv 31 Real.sin 0 = (-1 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_odd_sin 15) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  rw [taylor_within_apply]
  simp only [hs, sub_zero, smul_eq_mul]
  norm_num [Finset.sum_range_succ, sinPoly, d0, d1, d2, d3, d4, d5, d6, d7, d8, d9, d10, d11, d12, d13, d14, d15, d16, d17, d18, d19, d20, d21, d22, d23, d24, d25, d26, d27, d28, d29, d30, d31] <;> ring

theorem sin_error (x : ℝ) (hu : |x| ≤ 1) :
    |Real.sin x - sinPoly x| ≤ 1 / ((32 : ℕ).factorial : ℝ) := by
  by_cases hx : x = 0
  · subst x; norm_num [sinPoly]
  have h := unit_derivative_remainder Real.sin 31 x hx hu
    Real.contDiff_sin.contDiffOn (fun t _ => Real.abs_iteratedDeriv_sin_le_one _ t)
  rw [sin_poly_eq x hx] at h
  exact h

noncomputable def cosPoly (x : ℝ) : ℝ :=
  (1 : ℝ) * x^0 / (1 : ℝ) +
  (-1 : ℝ) * x^2 / (2 : ℝ) +
  (1 : ℝ) * x^4 / (24 : ℝ) +
  (-1 : ℝ) * x^6 / (720 : ℝ) +
  (1 : ℝ) * x^8 / (40320 : ℝ) +
  (-1 : ℝ) * x^10 / (3628800 : ℝ) +
  (1 : ℝ) * x^12 / (479001600 : ℝ) +
  (-1 : ℝ) * x^14 / (87178291200 : ℝ) +
  (1 : ℝ) * x^16 / (20922789888000 : ℝ) +
  (-1 : ℝ) * x^18 / (6402373705728000 : ℝ) +
  (1 : ℝ) * x^20 / (2432902008176640000 : ℝ) +
  (-1 : ℝ) * x^22 / (1124000727777607680000 : ℝ) +
  (1 : ℝ) * x^24 / (620448401733239439360000 : ℝ) +
  (-1 : ℝ) * x^26 / (403291461126605635584000000 : ℝ) +
  (1 : ℝ) * x^28 / (304888344611713860501504000000 : ℝ) +
  (-1 : ℝ) * x^30 / (265252859812191058636308480000000 : ℝ)

theorem cos_poly_eq (x : ℝ) (hx : x ≠ 0) :
    taylorWithinEval Real.cos 30 (uIcc 0 x) 0 x = cosPoly x := by
  have hs (k : ℕ) : iteratedDerivWithin k Real.cos (uIcc 0 x) 0 =
      iteratedDeriv k Real.cos 0 :=
    iteratedDerivWithin_eq_iteratedDeriv (uniqueDiffOn_uIcc (Ne.symm hx))
      Real.contDiff_cos.contDiffAt left_mem_uIcc
  have d0 : iteratedDeriv 0 Real.cos 0 = (1 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_even_cos 0) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d1 : iteratedDeriv 1 Real.cos 0 = (0 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_odd_cos 0) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d2 : iteratedDeriv 2 Real.cos 0 = (-1 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_even_cos 1) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d3 : iteratedDeriv 3 Real.cos 0 = (0 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_odd_cos 1) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d4 : iteratedDeriv 4 Real.cos 0 = (1 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_even_cos 2) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d5 : iteratedDeriv 5 Real.cos 0 = (0 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_odd_cos 2) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d6 : iteratedDeriv 6 Real.cos 0 = (-1 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_even_cos 3) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d7 : iteratedDeriv 7 Real.cos 0 = (0 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_odd_cos 3) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d8 : iteratedDeriv 8 Real.cos 0 = (1 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_even_cos 4) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d9 : iteratedDeriv 9 Real.cos 0 = (0 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_odd_cos 4) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d10 : iteratedDeriv 10 Real.cos 0 = (-1 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_even_cos 5) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d11 : iteratedDeriv 11 Real.cos 0 = (0 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_odd_cos 5) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d12 : iteratedDeriv 12 Real.cos 0 = (1 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_even_cos 6) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d13 : iteratedDeriv 13 Real.cos 0 = (0 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_odd_cos 6) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d14 : iteratedDeriv 14 Real.cos 0 = (-1 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_even_cos 7) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d15 : iteratedDeriv 15 Real.cos 0 = (0 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_odd_cos 7) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d16 : iteratedDeriv 16 Real.cos 0 = (1 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_even_cos 8) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d17 : iteratedDeriv 17 Real.cos 0 = (0 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_odd_cos 8) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d18 : iteratedDeriv 18 Real.cos 0 = (-1 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_even_cos 9) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d19 : iteratedDeriv 19 Real.cos 0 = (0 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_odd_cos 9) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d20 : iteratedDeriv 20 Real.cos 0 = (1 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_even_cos 10) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d21 : iteratedDeriv 21 Real.cos 0 = (0 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_odd_cos 10) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d22 : iteratedDeriv 22 Real.cos 0 = (-1 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_even_cos 11) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d23 : iteratedDeriv 23 Real.cos 0 = (0 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_odd_cos 11) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d24 : iteratedDeriv 24 Real.cos 0 = (1 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_even_cos 12) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d25 : iteratedDeriv 25 Real.cos 0 = (0 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_odd_cos 12) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d26 : iteratedDeriv 26 Real.cos 0 = (-1 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_even_cos 13) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d27 : iteratedDeriv 27 Real.cos 0 = (0 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_odd_cos 13) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d28 : iteratedDeriv 28 Real.cos 0 = (1 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_even_cos 14) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d29 : iteratedDeriv 29 Real.cos 0 = (0 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_odd_cos 14) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  have d30 : iteratedDeriv 30 Real.cos 0 = (-1 : ℝ) := by
    have hd := congrFun (Real.iteratedDeriv_even_cos 15) (0 : ℝ)
    norm_num at hd ⊢ <;> exact hd
  rw [taylor_within_apply]
  simp only [hs, sub_zero, smul_eq_mul]
  norm_num [Finset.sum_range_succ, cosPoly, d0, d1, d2, d3, d4, d5, d6, d7, d8, d9, d10, d11, d12, d13, d14, d15, d16, d17, d18, d19, d20, d21, d22, d23, d24, d25, d26, d27, d28, d29, d30] <;> ring

theorem cos_error (x : ℝ) (hu : |x| ≤ 1) :
    |Real.cos x - cosPoly x| ≤ 1 / ((31 : ℕ).factorial : ℝ) := by
  by_cases hx : x = 0
  · subst x; norm_num [cosPoly]
  have h := unit_derivative_remainder Real.cos 30 x hx hu
    Real.contDiff_cos.contDiffOn (fun t _ => Real.abs_iteratedDeriv_cos_le_one _ t)
  rw [cos_poly_eq x hx] at h
  exact h

-- Exact periodic and quadrant identities used by sincos.
theorem quadrant_one (x : ℝ) :
    Real.sin (x + Real.pi/2) = Real.cos x ∧
    Real.cos (x + Real.pi/2) = -Real.sin x := by
  constructor <;> simp [Real.sin_add, Real.cos_add]

theorem quadrant_two (x : ℝ) :
    Real.sin (x + Real.pi) = -Real.sin x ∧
    Real.cos (x + Real.pi) = -Real.cos x := by
  constructor <;> simp [Real.sin_add, Real.cos_add]

theorem quadrant_three (x : ℝ) :
    Real.sin (x + 3*Real.pi/2) = -Real.cos x ∧
    Real.cos (x + 3*Real.pi/2) = Real.sin x := by
  rw [show x + 3*Real.pi/2 = (x + Real.pi/2) + Real.pi by ring]
  rw [(quadrant_two (x+Real.pi/2)).1, (quadrant_two (x+Real.pi/2)).2,
      (quadrant_one x).1, (quadrant_one x).2, neg_neg]
  exact ⟨rfl, rfl⟩

theorem quadrant_period (x : ℝ) (k : ℤ) :
    Real.sin (x + (k:ℝ)*(2*Real.pi)) = Real.sin x ∧
    Real.cos (x + (k:ℝ)*(2*Real.pi)) = Real.cos x :=
  ⟨Real.sin_add_int_mul_two_pi x k, Real.cos_add_int_mul_two_pi x k⟩

-- Machin identity; alternating arctan tail bounds remain separate.
theorem machin : Real.pi = 16*Real.arctan (1/5) - 4*Real.arctan (1/239) := by
  have h := Real.four_mul_arctan_inv_5_sub_arctan_inv_239
  simp only [one_div] 
  linarith only [h]

-- Exact V38 pi endpoints, conditional on the 48-term arctan bounds.
theorem pi_record_from_atan_bounds
    (h5l : ((58907717269462455122797496067350617654806452782327768532219131579655739117581359974156090158023952656 : ℝ) / 298424733131088408189407969035645550547644312713954946252405998896595207270365790463984012603759765625) ≤ Real.arctan (1/5))
    (h5u : Real.arctan (1/5) ≤ ((28570242875689290734556785592665049562581129599428967738126278816133057115670214373303049268492178389321 : ℝ) / 144735995568577877971862864982288092015607491666268148932416909464848675526127408375032246112823486328125))
    (h239l : ((21930804395642329767858729164165110349830993555199908026484093364794327393938032539144407154188906222848612423489896032633296402728442953153037244311091194016164570104101825258301638428579189082329362791832238010602332714753478037928913683023129835242341041424 : ℝ) / 5241492837311673949632387117501443092154013419941450538416954675895590328016344725477924107054523848710200508052550408395861822948883150713907012770733689121177489679000508110848546001567371559499728659575406441004460127292600789618208706622505571911327186390975) ≤ Real.arctan (1/239))
    (h239u : Real.arctan (1/239) ≤ ((121512819354698095310976271452868701024391529738057672798937396017770427181706032596841365062279177698467552253490136074164512810564384822924300121932502489059541631664890834976206445201850570378458346607128178938150737158945041644031226494702173267569689238870268513 : ℝ) / 29041733298927772384664303700263593294092151854366132831876742200057705467282297825210376783148961305931010232385563992164062249300325981837121000218276668460205600631556238308578640227086393592467848074069858757711729392314823021266824854505461654995251260742371648575)) :
    (19720096697726538562396133364228268891463450865190089732556 : ℝ)/6277101735386680763835789423207666416102355444464034512896 ≤ Real.pi ∧ Real.pi ≤ (19720096697726538562396133364228268891463450865190089732576 : ℝ)/6277101735386680763835789423207666416102355444464034512896 := by
  rw [machin]
  constructor <;> linarith only [h5l, h5u, h239l, h239u]

#print axioms exp48
#print axioms exp_square
#print axioms exp_recip
#print axioms exp_endpoint
#print axioms tanh_exp_formula
#print axioms tanh_fraction_monotone
#print axioms tanh_endpoint
#print axioms unit_derivative_remainder
#print axioms sin_poly_eq
#print axioms sin_error
#print axioms cos_poly_eq
#print axioms cos_error
#print axioms quadrant_one
#print axioms quadrant_two
#print axioms quadrant_three
#print axioms quadrant_period
#print axioms machin
#print axioms pi_record_from_atan_bounds
end FloquetV41

namespace FloquetV43
open Set Filter
open scoped BigOperators Topology
set_option maxHeartbeats 8000000
set_option maxRecDepth 10000

noncomputable def atanTerm (x : ℝ) (i : ℕ) : ℝ :=
  x^(2*i+1) / ((2*i+1 : ℕ) : ℝ)

noncomputable def atanPartial (x : ℝ) (n : ℕ) : ℝ :=
  ∑ i ∈ Finset.range n, (-1 : ℝ)^i * atanTerm x i

theorem atanTerm_antitone (x : ℝ) (hx : 0 ≤ x) (hu : x ≤ 1) :
    Antitone (atanTerm x) := by
  apply antitone_nat_of_succ_le
  intro n
  have hx2 : x^2 ≤ 1 := by nlinarith [mul_nonneg hx (sub_nonneg.mpr hu)]
  have hp : x^(2*(n+1)+1) ≤ x^(2*n+1) := by
    rw [show 2*(n+1)+1 = 2*n+1+2 by omega, pow_add]
    simpa only [mul_one] using
      (mul_le_mul_of_nonneg_left hx2 (show 0 ≤ x^(2*n+1) by positivity))
  have hd : (((2*n+1 : ℕ) : ℝ)) ≤ (((2*(n+1)+1 : ℕ) : ℝ)) := by
    exact_mod_cast (show 2*n+1 ≤ 2*(n+1)+1 by omega)
  unfold atanTerm
  exact (div_le_div_of_nonneg_right hp (by positivity)).trans
    (div_le_div_of_nonneg_left (by positivity) (by positivity) hd)

-- The even truncation is a lower bound; the next positive term is the upper error.
theorem atan48 (x : ℝ) (hx : 0 ≤ x) (hu : x < 1) :
    atanPartial x 48 ≤ Real.arctan x ∧
    Real.arctan x ≤ atanPartial x 48 + x^97 / 97 := by
  have ha : ‖x‖ < 1 := by simpa [Real.norm_eq_abs, abs_of_nonneg hx] using hu
  have hs := Real.hasSum_arctan ha
  have ht : Tendsto (fun n : ℕ => ∑ i ∈ Finset.range n, (-1 : ℝ)^i * atanTerm x i)
      atTop (𝓝 (Real.arctan x)) := by
    have h := hs.summable.tendsto_sum_tsum_nat
    rw [hs.tsum_eq] at h
    simpa only [atanTerm, mul_div_assoc] using h
  have hm := atanTerm_antitone x hx hu.le
  have hl := hm.alternating_series_le_tendsto ht 24
  have hh := hm.tendsto_le_alternating_series ht 24
  change atanPartial x 48 ≤ Real.arctan x at hl
  change Real.arctan x ≤ atanPartial x 49 at hh
  have he : atanPartial x 49 = atanPartial x 48 + x^97 / 97 := by
    unfold atanPartial
    rw [Finset.sum_range_succ]
    norm_num [atanTerm]
  rw [he] at hh
  exact ⟨hl, hh⟩

theorem atan_inv_5 :
    ((58907717269462455122797496067350617654806452782327768532219131579655739117581359974156090158023952656 : ℝ) / 298424733131088408189407969035645550547644312713954946252405998896595207270365790463984012603759765625) ≤ Real.arctan (1/5) ∧
    Real.arctan (1/5) ≤ ((28570242875689290734556785592665049562581129599428967738126278816133057115670214373303049268492178389321 : ℝ) / 144735995568577877971862864982288092015607491666268148932416909464848675526127408375032246112823486328125) := by
  have h := atan48 (1/5 : ℝ) (by norm_num) (by norm_num)
  have hL : atanPartial (1/5 : ℝ) 48 = ((58907717269462455122797496067350617654806452782327768532219131579655739117581359974156090158023952656 : ℝ) / 298424733131088408189407969035645550547644312713954946252405998896595207270365790463984012603759765625) := by
    norm_num [atanPartial, atanTerm, Finset.sum_range_succ]
  have hU : atanPartial (1/5 : ℝ) 48 + (1/5 : ℝ)^97 / 97 = ((28570242875689290734556785592665049562581129599428967738126278816133057115670214373303049268492178389321 : ℝ) / 144735995568577877971862864982288092015607491666268148932416909464848675526127408375032246112823486328125) := by
    rw [hL]
    norm_num
  constructor
  · rw [← hL]; exact h.1
  · rw [← hU]; exact h.2

theorem atan_inv_239 :
    ((21930804395642329767858729164165110349830993555199908026484093364794327393938032539144407154188906222848612423489896032633296402728442953153037244311091194016164570104101825258301638428579189082329362791832238010602332714753478037928913683023129835242341041424 : ℝ) / 5241492837311673949632387117501443092154013419941450538416954675895590328016344725477924107054523848710200508052550408395861822948883150713907012770733689121177489679000508110848546001567371559499728659575406441004460127292600789618208706622505571911327186390975) ≤ Real.arctan (1/239) ∧
    Real.arctan (1/239) ≤ ((121512819354698095310976271452868701024391529738057672798937396017770427181706032596841365062279177698467552253490136074164512810564384822924300121932502489059541631664890834976206445201850570378458346607128178938150737158945041644031226494702173267569689238870268513 : ℝ) / 29041733298927772384664303700263593294092151854366132831876742200057705467282297825210376783148961305931010232385563992164062249300325981837121000218276668460205600631556238308578640227086393592467848074069858757711729392314823021266824854505461654995251260742371648575) := by
  have h := atan48 (1/239 : ℝ) (by norm_num) (by norm_num)
  have hL : atanPartial (1/239 : ℝ) 48 = ((21930804395642329767858729164165110349830993555199908026484093364794327393938032539144407154188906222848612423489896032633296402728442953153037244311091194016164570104101825258301638428579189082329362791832238010602332714753478037928913683023129835242341041424 : ℝ) / 5241492837311673949632387117501443092154013419941450538416954675895590328016344725477924107054523848710200508052550408395861822948883150713907012770733689121177489679000508110848546001567371559499728659575406441004460127292600789618208706622505571911327186390975) := by
    norm_num [atanPartial, atanTerm, Finset.sum_range_succ]
  have hU : atanPartial (1/239 : ℝ) 48 + (1/239 : ℝ)^97 / 97 = ((121512819354698095310976271452868701024391529738057672798937396017770427181706032596841365062279177698467552253490136074164512810564384822924300121932502489059541631664890834976206445201850570378458346607128178938150737158945041644031226494702173267569689238870268513 : ℝ) / 29041733298927772384664303700263593294092151854366132831876742200057705467282297825210376783148961305931010232385563992164062249300325981837121000218276668460205600631556238308578640227086393592467848074069858757711729392314823021266824854505461654995251260742371648575) := by
    rw [hL]
    norm_num
  constructor
  · rw [← hL]; exact h.1
  · rw [← hU]; exact h.2

-- No arctangent enclosure hypothesis remains.
theorem pi_record :
    (19720096697726538562396133364228268891463450865190089732556 : ℝ)/6277101735386680763835789423207666416102355444464034512896 ≤ Real.pi ∧ Real.pi ≤ (19720096697726538562396133364228268891463450865190089732576 : ℝ)/6277101735386680763835789423207666416102355444464034512896 := by
  exact FloquetV41.pi_record_from_atan_bounds atan_inv_5.1 atan_inv_5.2 atan_inv_239.1 atan_inv_239.2

#print axioms atanTerm_antitone
#print axioms atan48
#print axioms atan_inv_5
#print axioms atan_inv_239
#print axioms pi_record
end FloquetV43
