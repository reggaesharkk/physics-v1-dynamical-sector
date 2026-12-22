module
public import CenterEndData
public import ReturnSecant
public import ReturnContraction

@[expose] public section


/-! The archived center endpoint gives the residual for the actual section map. -/
namespace FloquetReturnData
open FloquetBridge FloquetV45 Set
noncomputable section

theorem contains_near {I : FloquetV45.Iv} {x : ℝ} {p d m : ℤ}
    (hx : Contains S I x) (hd : 0 < d)
    (hl : (p-m)*S ≤ d*I.1) (hu : d*I.2 ≤ (p+m)*S) :
    |x-(p:ℝ)/(d:ℝ)| ≤ (m:ℝ)/(d:ℝ) := by
  have hs : (0:ℝ) < (S:ℝ) := by exact_mod_cast (show (0:ℤ) < S by decide)
  have hd' : (0:ℝ) < (d:ℝ) := by exact_mod_cast hd
  have hl' : ((p:ℝ)-(m:ℝ))*(S:ℝ) ≤ (d:ℝ)*(I.1:ℝ) := by exact_mod_cast hl
  have hu' : (d:ℝ)*(I.2:ℝ) ≤ ((p:ℝ)+(m:ℝ))*(S:ℝ) := by exact_mod_cast hu
  have hlow : (p:ℝ)-(m:ℝ) ≤ (d:ℝ)*x := by
    apply (mul_le_mul_iff_left₀ hs).mp
    calc
      _ ≤ (d:ℝ)*(I.1:ℝ) := hl'
      _ ≤ _ := by nlinarith only [mul_le_mul_of_nonneg_left hx.1 hd'.le]
  have hhigh : (d:ℝ)*x ≤ (p:ℝ)+(m:ℝ) := by
    apply (mul_le_mul_iff_left₀ hs).mp
    calc
      _ ≤ (d:ℝ)*(I.2:ℝ) := by nlinarith only [mul_le_mul_of_nonneg_left hx.2 hd'.le]
      _ ≤ _ := hu'
  have h₁ : (p:ℝ)/(d:ℝ) - (m:ℝ)/(d:ℝ) ≤ x := by
    rw [← sub_div]
    exact (div_le_iff₀ hd').2 (by linarith only [hlow])
  have h₂ : x ≤ (p:ℝ)/(d:ℝ) + (m:ℝ)/(d:ℝ) := by
    rw [← add_div]
    exact (le_div_iff₀ hd').2 (by linarith only [hhigh])
  exact abs_le.mpr ⟨by linarith only [h₁], by linarith only [h₂]⟩

theorem center_end_distance {y : State} (hy : StateRel centerEndBox y) :
    ‖y-initialPoint‖ ≤ (1:ℝ)/10^11 ∧ |y.2.1-1| ≤ (1:ℝ)/10^12 := by
  have h0 : |y.1-(8291017120878279:ℝ)/10^16| ≤ (1:ℝ)/10^11 := by
    have h := contains_near (p := 8291017120878279) (d := 10^16) (m := 100000)
      hy.1 (by norm_num) (by decide +kernel) (by decide +kernel)
    convert h using 1 <;> norm_num
  have h1 : |y.2.1-1| ≤ (1:ℝ)/10^12 := by
    have h := contains_near (p := 10^16) (d := 10^16) (m := 10000)
      hy.2.1 (by norm_num) (by decide +kernel) (by decide +kernel)
    convert h using 1 <;> norm_num
  have h2 : |y.2.2-(5549094834380998:ℝ)/10^15| ≤ (1:ℝ)/10^11 := by
    have h := contains_near (p := 55490948343809980) (d := 10^16) (m := 100000)
      hy.2.2 (by norm_num) (by decide +kernel) (by decide +kernel)
    convert h using 1 <;> norm_num
  refine ⟨?_, h1⟩
  change max |y.1-(8291017120878279:ℝ)/10^16|
    (max |y.2.1-1| |y.2.2-(5549094834380998:ℝ)/10^15|) ≤ (1:ℝ)/10^11
  exact max_le h0 (max_le (h1.trans (by norm_num)) h2)

theorem sectionRead_bound (z : State) : ‖sectionRead z‖ ≤ ‖z‖ := by
  change max ‖z.1‖ ‖z.2.2‖ ≤ ‖z‖
  exact max_le (norm_fst_le z) ((norm_snd_le z.2).trans (norm_snd_le z))

theorem center_crossing_residual {y : State} (hy : StateRel endBox y)
    (hc : StateRel centerEndBox y) {t : ℝ} (ht : t ∈ Ioo (-capD) capD)
    (he : (signedCap y t).2.1 = 1) :
    ‖sectionRead (signedCap y t)-sectionRead initialPoint‖ ≤ (9/10:ℝ)*(1/10^10) := by
  obtain ⟨h0, h1⟩ := center_end_distance hc
  calc
    _ = ‖sectionRead (signedCap y t-initialPoint)‖ := by rw [map_sub]
    _ ≤ ‖signedCap y t-initialPoint‖ := sectionRead_bound _
    _ = ‖(signedCap y t-y)+(y-initialPoint)‖ := by congr 1; abel
    _ ≤ ‖signedCap y t-y‖ + ‖y-initialPoint‖ := norm_add_le _ _
    _ ≤ _ := by linarith [signed_crossing_displacement hy ht he]

#print axioms contains_near
#print axioms center_end_distance
#print axioms sectionRead_bound
#print axioms center_crossing_residual
end
end FloquetReturnData
end
