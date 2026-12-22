module
public import SignedSpectrum
public import Mathlib.Analysis.Calculus.MeanValue

@[expose] public section


/-! Bounds on the time correction and displacement at the certified section. -/
namespace FloquetReturnData
open FloquetBridge FloquetV45 Set
noncomputable section

theorem portedSignedReturnBounds_cap_velocity_integer : ∀ i : Fin 3,
    -(3:ℤ)*S ≤ (atV capG i).1 ∧ (atV capG i).2 ≤ 3*S := by
  intro i
  fin_cases i <;> decide +kernel

theorem portedSignedReturnBounds_cap_scalar_bound {I : FloquetV45.Iv} {x : ℝ} (hx : Contains S I x)
    (hl : -(3:ℤ)*S ≤ I.1) (hu : I.2 ≤ 3*S) : |x| ≤ 3 := by
  have hs : (0:ℝ) < (S:ℝ) := by exact_mod_cast (show (0:ℤ) < S by decide)
  have hl' : -(3:ℝ)*(S:ℝ) ≤ (I.1:ℝ) := by exact_mod_cast hl
  have hu' : (I.2:ℝ) ≤ 3*(S:ℝ) := by exact_mod_cast hu
  apply abs_le.mpr
  constructor <;> nlinarith only [hl', hu', hx.1, hx.2, hs]

theorem cap_field_norm {z : State} (hz : z ∈ stateBox capTube) :
    ‖stateField wall z‖ ≤ 3 := by
  have h := cap_field_rel (stateRel_of_box hz)
  have h0 := portedSignedReturnBounds_cap_scalar_bound h.1 (portedSignedReturnBounds_cap_velocity_integer 0).1 (portedSignedReturnBounds_cap_velocity_integer 0).2
  have h1 := portedSignedReturnBounds_cap_scalar_bound h.2.1 (portedSignedReturnBounds_cap_velocity_integer 1).1 (portedSignedReturnBounds_cap_velocity_integer 1).2
  have h2 := portedSignedReturnBounds_cap_scalar_bound h.2.2 (portedSignedReturnBounds_cap_velocity_integer 2).1 (portedSignedReturnBounds_cap_velocity_integer 2).2
  simpa only [Prod.norm_def, Real.norm_eq_abs, max_le_iff] using ⟨h0, h1, h2⟩

theorem signed_crossing_time_bound {y : State} (hy : StateRel endBox y) {t : ℝ}
    (ht : t ∈ Ioo (-capD) capD) (he : (signedCap y t).2.1 = 1) :
    |t| ≤ 4*|y.2.1-1| := by
  obtain ⟨h0, hT, hd⟩ := signedCap_spec hy
  let f := fun u => (signedCap y u).2.1
  let f' := fun u => (stateField wall (signedCap y u)).2.1
  have hf : ∀ u ∈ Icc (-capD) capD, HasDerivAt f (f' u) u := by
    intro u hu
    simpa [f, f'] using (hd u hu).hasFDerivAt.snd.fst.hasDerivAt
  have hg {a b : ℝ} (ha : a ∈ Icc (-capD) capD) (hb : b ∈ Icc (-capD) capD)
      (hab : a ≤ b) : (b-a)/4 ≤ f b - f a :=
    speed_growth f f' hab (fun u hu => hf u ⟨ha.1.trans hu.1, hu.2.trans hb.2⟩)
      (fun u _ => cap_speed (hT u))
  have hz : (0:ℝ) ∈ Icc (-capD) capD := ⟨by linarith [cap_pos], cap_pos.le⟩
  have ht' : t ∈ Icc (-capD) capD := ⟨ht.1.le, ht.2.le⟩
  have he0 : f 0 = y.2.1 := congrArg (fun z : State => z.2.1) h0
  have he1 : f t = 1 := he
  rcases le_total 0 t with h | h
  · have hh := hg hz ht' h
    rw [he0, he1] at hh
    rw [abs_of_nonneg h]
    linarith [neg_le_abs (y.2.1-1)]
  · have hh := hg ht' hz h
    rw [he0, he1] at hh
    rw [abs_of_nonpos h]
    linarith [le_abs_self (y.2.1-1)]

theorem signed_cap_displacement {y : State} (hy : StateRel endBox y) {t : ℝ}
    (ht : t ∈ Icc (-capD) capD) : ‖signedCap y t-y‖ ≤ 3*|t| := by
  obtain ⟨h0, hT, hd⟩ := signedCap_spec hy
  have hz : (0:ℝ) ∈ Icc (-capD) capD := ⟨by linarith [cap_pos], cap_pos.le⟩
  rcases le_total 0 t with h | h
  · have hh := norm_image_sub_le_of_norm_deriv_le_segment'
      (f := signedCap y) (f' := fun u => stateField wall (signedCap y u))
      (a := 0) (b := t) (fun u hu => (hd u ⟨hz.1.trans hu.1, hu.2.trans ht.2⟩).hasDerivWithinAt)
      (fun u _ => cap_field_norm (hT u)) t ⟨h, le_rfl⟩
    simpa only [h0, sub_zero, abs_of_nonneg h] using hh
  · have hh := norm_image_sub_le_of_norm_deriv_le_segment'
      (f := signedCap y) (f' := fun u => stateField wall (signedCap y u))
      (a := t) (b := 0) (fun u hu => (hd u ⟨ht.1.trans hu.1, hu.2.trans hz.2⟩).hasDerivWithinAt)
      (fun u _ => cap_field_norm (hT u)) 0 ⟨h, le_rfl⟩
    simpa only [h0, norm_sub_rev, zero_sub, abs_of_nonpos h] using hh

theorem signed_crossing_displacement {y : State} (hy : StateRel endBox y) {t : ℝ}
    (ht : t ∈ Ioo (-capD) capD) (he : (signedCap y t).2.1 = 1) :
    ‖signedCap y t-y‖ ≤ 12*|y.2.1-1| := by
  calc
    _ ≤ 3*|t| := signed_cap_displacement hy ⟨ht.1.le, ht.2.le⟩
    _ ≤ _ := by linarith [signed_crossing_time_bound hy ht he]

#print axioms cap_field_norm
#print axioms signed_crossing_time_bound
#print axioms signed_cap_displacement
#print axioms signed_crossing_displacement
end
end FloquetReturnData
end
