module
public import ReturnData
public import VariationBounds

@[expose] public section


/-! A conservative real Jacobian bound on the e=20 return cap. -/
namespace FloquetBridge

noncomputable section
open scoped BigOperators

theorem wall_abs_le_one : |wall| ≤ 1 := by
  have h := magnitude_sound wall_certificate
  have hs : (0:ℝ) < (FloquetV45.S:ℝ) := by
    exact_mod_cast (show (0:ℤ) < FloquetV45.S by decide)
  apply h.trans
  apply (div_le_iff₀ hs).2
  norm_num [FloquetV45.mag, FloquetV45.wallR, FloquetV45.S]

theorem tanh_abs_le_one (x : ℝ) : |Real.tanh x| ≤ 1 :=
  abs_le.mpr ⟨(Real.neg_one_lt_tanh x).le, (Real.tanh_lt_one x).le⟩

theorem tanh_square_complement (x : ℝ) : |1 - Real.tanh x ^ 2| ≤ 1 := by
  have h := abs_le.mp (tanh_abs_le_one x)
  rw [abs_le]
  constructor <;> nlinarith [sq_nonneg (Real.tanh x),
    mul_nonneg (show 0 ≤ 1 + Real.tanh x by linarith) (show 0 ≤ 1 - Real.tanh x by linarith)]

theorem jacobian_coarse_bound (r g h i : ℝ) (hr : |r| ≤ 1) (hg : |g| ≤ 2)
    (hh : |h| ≤ 2) (hi : |i| ≤ 6) : ‖jacMap (jac3 r g h i)‖ ≤ 1000 := by
  have h2 : |2-h| ≤ 4 := (abs_sub _ _).trans (by norm_num at *; linarith)
  have h1 : |1-g| ≤ 3 := (abs_sub _ _).trans (by norm_num at *; linarith)
  have h0 : |-i-1| ≤ 7 := (abs_sub _ _).trans (by rw [abs_neg]; norm_num; linarith)
  have ht := tanh_abs_le_one i
  have hu := tanh_abs_le_one h
  have hq := tanh_square_complement h
  have hq' := tanh_square_complement i
  have hp : |hd r g h| ≤ 9 := by
    unfold hd
    calc
      _ ≤ |g| * |2-h| + |r| * |Real.tanh h| := by
        simpa only [abs_mul] using abs_sub (g*(2-h)) (r*Real.tanh h)
      _ ≤ 9 := by calc
        _ ≤ 2*4 + 1*1 := add_le_add (mul_le_mul hg h2 (abs_nonneg _) (by norm_num))
          (mul_le_mul hr hu (abs_nonneg _) (by norm_num))
        _ = _ := by norm_num
  have ha : |20*(2*Real.tanh i - Real.tanh i*h)| ≤ 80 := by
    rw [show 2*Real.tanh i - Real.tanh i*h = Real.tanh i*(2-h) by ring,
      abs_mul, abs_mul, abs_of_nonneg (by norm_num : (0:ℝ) ≤ 20)]
    have he := mul_le_mul ht h2 (abs_nonneg _) (by norm_num : (0:ℝ) ≤ 1)
    linarith
  have hb : |-20*(Real.tanh i*g + r*Real.tanh i*(1-Real.tanh h^2))| ≤ 60 := by
    have he : |Real.tanh i*g + r*Real.tanh i*(1-Real.tanh h^2)| ≤ 3 := by
      calc
        _ ≤ |Real.tanh i| * |g| + |r| * |Real.tanh i| * |1-Real.tanh h^2| := by
          rw [← abs_mul, ← abs_mul, ← abs_mul]
          exact abs_add_le _ _
        _ ≤ 3 := by calc
          _ ≤ 1*2 + 1*1*1 := add_le_add
            (mul_le_mul ht hg (abs_nonneg _) (by norm_num))
            (mul_le_mul (mul_le_mul hr ht (abs_nonneg _) (by norm_num)) hq
              (abs_nonneg _) (by norm_num))
          _ = _ := by norm_num
    rw [abs_mul, show |(-20:ℝ)| = 20 by norm_num]
    linarith
  have hc : |20*(1-Real.tanh i^2)*hd r g h-1| ≤ 181 := by
    calc
      _ ≤ |20*(1-Real.tanh i^2)*hd r g h| + |(1:ℝ)| := abs_sub _ _
      _ ≤ 181 := by
        rw [abs_mul, abs_mul, show |(20:ℝ)| = 20 by norm_num, show |(1:ℝ)| = 1 by norm_num]
        have he := mul_le_mul (mul_le_mul_of_nonneg_left hq' (by norm_num : (0:ℝ) ≤ 20)) hp
          (abs_nonneg _) (by norm_num : (0:ℝ) ≤ 20*1)
        linarith
  have hd2 : |-g-r*(1-Real.tanh h^2)| ≤ 3 := by
    calc
      _ ≤ |-g| + |r*(1-Real.tanh h^2)| := abs_sub _ _
      _ ≤ 3 := by
        rw [abs_neg, abs_mul]
        have := mul_le_mul hr hq (abs_nonneg _) (by norm_num)
        linarith
  apply jacMap_norm_le _ (by norm_num)
  intro a
  rw [Fin.sum_univ_three]
  fin_cases a
  · change |-i-1| + |(0:ℝ)| + |1-g| ≤ 1000
    rw [abs_zero]
    linarith
  · change |2-h| + |-g-r*(1-Real.tanh h^2)| + |(0:ℝ)| ≤ 1000
    rw [abs_zero]
    linarith
  · change |20*(2*Real.tanh i-Real.tanh i*h)| +
      |-20*(Real.tanh i*g+r*Real.tanh i*(1-Real.tanh h^2))| +
      |20*(1-Real.tanh i^2)*hd r g h-1| ≤ 1000
    linarith

#print axioms wall_abs_le_one
#print axioms tanh_square_complement
#print axioms jacobian_coarse_bound
end
end FloquetBridge
end
