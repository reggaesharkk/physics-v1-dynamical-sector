module
public import IntervalExponential
public import IntervalDivision
public import Transcendental

@[expose] public section


/-! Soundness of the V45 exponential and hyperbolic interval evaluators
within the range covered by the fixed reduction loop. -/
namespace FloquetBridge

noncomputable section

private def cap : ℤ := (FloquetV45.S/2) * 2^32

private theorem one_interval : Contains FloquetV45.S (FloquetV45.q 1) 1 := by
  simp [Contains, FloquetV45.q]

theorem expPoint_sound (k : ℤ) (hk : |k| ≤ (FloquetV45.S/2) * 2^32) :
    Contains FloquetV45.S (FloquetV45.expPoint k) (Real.exp ((k:ℝ)/(FloquetV45.S:ℝ))) := by
  by_cases h : k < 0
  · have hcap : -k ≤ (FloquetV45.S/2) * 2^32 := (neg_le_abs k).trans hk
    have he := expPos_sound (-k) (by omega) hcap
    have hp := expPos_positive (-k) (by omega)
    have hd := divI_sound hp one_interval he
    have hr : (1:ℝ) / Real.exp (((-k:ℤ):ℝ)/(FloquetV45.S:ℝ)) =
        Real.exp ((k:ℝ)/(FloquetV45.S:ℝ)) := by
      simp [Int.cast_neg, neg_div, Real.exp_neg]
    rw [hr] at hd
    simpa only [FloquetV45.expPoint, if_pos h] using hd
  · have he := expPos_sound k (by omega) ((le_abs_self k).trans hk)
    simpa only [FloquetV45.expPoint, if_neg h] using he

theorem expI_sound {a : Iv} {x : ℝ}
    (ha : Contains FloquetV45.S a x)
    (hl : |a.1| ≤ (FloquetV45.S/2) * 2^32)
    (hu : |a.2| ≤ (FloquetV45.S/2) * 2^32) :
    Contains FloquetV45.S (FloquetV45.expI a) (Real.exp x) := by
  have hs : (0:ℝ) < (FloquetV45.S:ℝ) := by exact_mod_cast (show 0 < FloquetV45.S by decide)
  have h₁ := expPoint_sound a.1 hl
  have h₂ := expPoint_sound a.2 hu
  have h₃ : (a.1:ℝ)/(FloquetV45.S:ℝ) ≤ x := (div_le_iff₀ hs).2 ha.1
  have h₄ : x ≤ (a.2:ℝ)/(FloquetV45.S:ℝ) := (le_div_iff₀ hs).2 ha.2
  exact ⟨h₁.1.trans (mul_le_mul_of_nonneg_right (Real.exp_le_exp.mpr h₃) hs.le),
    (mul_le_mul_of_nonneg_right (Real.exp_le_exp.mpr h₄) hs.le).trans h₂.2⟩

theorem tanhPos_sound (k : ℤ) (hk : 0 ≤ k)
    (hcap : 2*k ≤ (FloquetV45.S/2) * 2^32) :
    Contains FloquetV45.S (FloquetV45.tanhPos k) (Real.tanh ((k:ℝ)/(FloquetV45.S:ℝ))) := by
  have he := expPos_sound (2*k) (by omega) hcap
  have hp := expPos_positive (2*k) (by omega)
  have hd : 0 < (FloquetV45.add (FloquetV45.expPos (2*k)) (FloquetV45.q 1)).1 := by
    change 0 < (FloquetV45.expPos (2*k)).1 + 1*FloquetV45.S
    have hs : 0 < FloquetV45.S := by decide
    omega
  have hsub : Contains FloquetV45.S
      (FloquetV45.sub (FloquetV45.expPos (2*k)) (FloquetV45.q 1))
      (Real.exp (((2*k:ℤ):ℝ)/(FloquetV45.S:ℝ)) - 1) := by
    change Contains FloquetV45.S (addI (FloquetV45.expPos (2*k)) (negI (FloquetV45.q 1))) _
    simpa only [sub_eq_add_neg] using addI_sound he (negI_sound one_interval)
  have hadd := addI_sound he one_interval
  have hdiv := divI_sound hd hsub hadd
  have heq : (((2*k:ℤ):ℝ)/(FloquetV45.S:ℝ)) = 2*((k:ℝ)/(FloquetV45.S:ℝ)) := by
    push_cast
    ring
  rw [heq] at hdiv
  simpa only [FloquetV45.tanhPos, tanh_exp] using hdiv

theorem tanhPoint_sound (k : ℤ) (hk : 2*|k| ≤ (FloquetV45.S/2) * 2^32) :
    Contains FloquetV45.S (FloquetV45.tanhPoint k) (Real.tanh ((k:ℝ)/(FloquetV45.S:ℝ))) := by
  by_cases h : k < 0
  · have ht := tanhPos_sound (-k) (by omega) (by simpa [abs_of_neg h] using hk)
    have hn := negI_sound ht
    have he : -Real.tanh (((-k:ℤ):ℝ)/(FloquetV45.S:ℝ)) =
        Real.tanh ((k:ℝ)/(FloquetV45.S:ℝ)) := by
      simp [Int.cast_neg, neg_div, Real.tanh_neg]
    rw [he] at hn
    rw [FloquetV45.tanhPoint, if_pos h]
    exact hn
  · have ht := tanhPos_sound k (by omega) (by simpa [abs_of_nonneg (le_of_not_gt h)] using hk)
    simpa only [FloquetV45.tanhPoint, if_neg h] using ht

private theorem tanh_mono {x y : ℝ} (h : x ≤ y) : Real.tanh x ≤ Real.tanh y := by
  rw [tanh_exp, tanh_exp]
  exact fraction_mono (Real.exp_pos _).le (Real.exp_le_exp.mpr (by linarith))

theorem tanhI_sound {a : Iv} {x : ℝ} (ha : Contains FloquetV45.S a x)
    (hl : 2*|a.1| ≤ (FloquetV45.S/2) * 2^32)
    (hu : 2*|a.2| ≤ (FloquetV45.S/2) * 2^32) :
    Contains FloquetV45.S (FloquetV45.tanhI a) (Real.tanh x) := by
  have hs : (0:ℝ) < (FloquetV45.S:ℝ) := by exact_mod_cast (show 0 < FloquetV45.S by decide)
  have h₁ := tanhPoint_sound a.1 hl
  have h₂ := tanhPoint_sound a.2 hu
  have h₃ : (a.1:ℝ)/(FloquetV45.S:ℝ) ≤ x := (div_le_iff₀ hs).2 ha.1
  have h₄ : x ≤ (a.2:ℝ)/(FloquetV45.S:ℝ) := (le_div_iff₀ hs).2 ha.2
  exact ⟨h₁.1.trans (mul_le_mul_of_nonneg_right (tanh_mono h₃) hs.le),
    (mul_le_mul_of_nonneg_right (tanh_mono h₄) hs.le).trans h₂.2⟩

#print axioms expPoint_sound
#print axioms expI_sound
#print axioms tanhI_sound
end
end FloquetBridge
end
