module
public import SymmetricCap
public import PeriodicSpectrum
public import Mathlib.Analysis.Calculus.MeanValue

@[expose] public section


/-! The archived return permits a signed correction to the nominal time.
The centered solution and the speed certificate give a unique crossing. -/
namespace FloquetReturnData
open FloquetBridge FloquetV45 Set
noncomputable section

  theorem portedSignedReturn_cap_exists (y : State) (hy : StateRel (FloquetTube.inflate endBox) y) :
    ∃ δ > (0:ℝ), ∃ α : ℝ → State, α 0 = y ∧ (∀ t, α t ∈ stateBox capTube) ∧
      ∀ t ∈ Ioo (-capD-δ) (capD+δ), HasDerivAt α (stateField wall (α t)) t :=
  wall_solution_centered_from_margin (FloquetTube.inflate endBox) capTube capG capH y
    cap_pos hy (by simpa using cap_hh) cap_checks.1 cap_checks.2.1 rfl

def signedCap (y : State) : ℝ → State := by
  classical
  exact if hy : StateRel (FloquetTube.inflate endBox) y then
    (portedSignedReturn_cap_exists y hy).choose_spec.2.choose else fun _ => y

theorem signedCap_inflated_spec {y : State} (hy : StateRel (FloquetTube.inflate endBox) y) :
    signedCap y 0 = y ∧ (∀ t, signedCap y t ∈ stateBox capTube) ∧
    ∀ t ∈ Icc (-capD) capD,
      HasDerivAt (signedCap y) (stateField wall (signedCap y t)) t := by
  classical
  have hc := (portedSignedReturn_cap_exists y hy).choose_spec
  have hh := hc.2.choose_spec
  rw [signedCap, dif_pos hy]
  refine ⟨hh.1, hh.2.1, ?_⟩
  intro t ht
  exact hh.2.2 t ⟨by linarith [ht.1, hc.1], by linarith [ht.2, hc.1]⟩

theorem signedCap_spec {y : State} (hy : StateRel endBox y) : signedCap y 0 = y ∧
    (∀ t, signedCap y t ∈ stateBox capTube) ∧
    ∀ t ∈ Icc (-capD) capD,
      HasDerivAt (signedCap y) (stateField wall (signedCap y t)) t := by
  exact signedCap_inflated_spec (stateRel_inflate_nhds hy).self_of_nhds

theorem portedSignedReturn_cap_speed_integer : S ≤ 4*(atV capG 1).1 := by decide +kernel

theorem cap_speed {z : State} (hz : z ∈ stateBox capTube) :
    (1:ℝ)/4 ≤ (stateField wall z).2.1 := by
  have hh := (cap_field_rel (stateRel_of_box hz)).2.1.1
  have hs : (0:ℝ) < (S:ℝ) := by exact_mod_cast (show (0:ℤ) < S by decide)
  have hi : (S:ℝ) ≤ 4*((atV capG 1).1:ℝ) := by exact_mod_cast portedSignedReturn_cap_speed_integer
  nlinarith only [hh, hs, hi]

theorem portedSignedReturn_cap_section_integer :
    -S < 40000000*((atV endBox 1).1-S) ∧ 40000000*((atV endBox 1).2-S) < S := by
  decide +kernel

theorem end_section_bound {y : State} (hy : StateRel endBox y) : |y.2.1-1| < capD/4 := by
  have hs : (0:ℝ) < (S:ℝ) := by exact_mod_cast (show (0:ℤ) < S by decide)
  have hl : -(S:ℝ) < 40000000*((((atV endBox 1).1):ℤ):ℝ) - 40000000*(S:ℝ) := by
    have hh : -(S:ℝ) < 40000000*((((atV endBox 1).1):ℝ)-(S:ℝ)) := by
      exact_mod_cast portedSignedReturn_cap_section_integer.1
    linarith only [hh]
  have hu : 40000000*((((atV endBox 1).2):ℤ):ℝ) - 40000000*(S:ℝ) < (S:ℝ) := by
    have hh : 40000000*((((atV endBox 1).2):ℝ)-(S:ℝ)) < (S:ℝ) := by
      exact_mod_cast portedSignedReturn_cap_section_integer.2
    linarith only [hh]
  rw [abs_lt]
  constructor
  · apply (mul_lt_mul_iff_left₀ hs).mp
    dsimp [capD]
    nlinarith only [hl, hy.2.1.1]
  · apply (mul_lt_mul_iff_left₀ hs).mp
    dsimp [capD]
    nlinarith only [hu, hy.2.1.2]

theorem speed_growth (f f' : ℝ → ℝ) {a b : ℝ} (hab : a ≤ b)
    (hf : ∀ t ∈ Icc a b, HasDerivAt f (f' t) t)
    (hv : ∀ t ∈ Icc a b, (1:ℝ)/4 ≤ f' t) : (b-a)/4 ≤ f b - f a := by
  rcases hab.eq_or_lt with he | he
  · subst b
    simp
  obtain ⟨c, hc, he'⟩ := exists_hasDerivAt_eq_slope f f' he
    (fun t ht => (hf t ht).continuousAt.continuousWithinAt)
    (fun t ht => hf t ⟨ht.1.le, ht.2.le⟩)
  have hv' := hv c ⟨hc.1.le, hc.2.le⟩
  rw [he'] at hv'
  have := (le_div_iff₀ (sub_pos.mpr he)).mp hv'
  linarith

theorem signed_crossing {y : State} (hy : StateRel endBox y) :
    ∃! t : ℝ, t ∈ Ioo (-capD) capD ∧ (signedCap y t).2.1 = 1 := by
  obtain ⟨h0, hT, hd⟩ := signedCap_spec hy
  let f := fun t => (signedCap y t).2.1
  let f' := fun t => (stateField wall (signedCap y t)).2.1
  have hf : ∀ t ∈ Icc (-capD) capD, HasDerivAt f (f' t) t := by
    intro t ht
    simpa [f, f'] using (hd t ht).hasFDerivAt.snd.fst.hasDerivAt
  have hv : ∀ t ∈ Icc (-capD) capD, (1:ℝ)/4 ≤ f' t :=
    fun t _ => cap_speed (hT t)
  have hg {a b : ℝ} (ha : a ∈ Icc (-capD) capD) (hb : b ∈ Icc (-capD) capD)
      (hab : a ≤ b) : (b-a)/4 ≤ f b - f a :=
    speed_growth f f' hab (fun t ht => hf t ⟨ha.1.trans ht.1, ht.2.trans hb.2⟩)
      (fun t ht => hv t ⟨ha.1.trans ht.1, ht.2.trans hb.2⟩)
  have hminus : -capD ∈ Icc (-capD) capD := ⟨le_rfl, by linarith [cap_pos]⟩
  have hzero : (0:ℝ) ∈ Icc (-capD) capD := ⟨by linarith [cap_pos], cap_pos.le⟩
  have hplus : capD ∈ Icc (-capD) capD := ⟨by linarith [cap_pos], le_rfl⟩
  have h0' : f 0 = y.2.1 := congrArg (fun z : State => z.2.1) h0
  have hy' := abs_lt.mp (end_section_bound hy)
  have hl : f (-capD) < 1 := by linarith [hg hminus hzero (by linarith [cap_pos])]
  have hu : 1 < f capD := by linarith [hg hzero hplus cap_pos.le]
  have hc : ContinuousOn f (Icc (-capD) capD) := fun t ht => (hf t ht).continuousAt.continuousWithinAt
  obtain ⟨t, ht, he⟩ := intermediate_value_Icc (by linarith [cap_pos]) hc ⟨hl.le, hu.le⟩
  have ht' : t ∈ Ioo (-capD) capD := by
    constructor
    · exact lt_of_le_of_ne ht.1 (fun h => by rw [h] at hl; linarith)
    · exact lt_of_le_of_ne ht.2 (fun h => by rw [h] at he; linarith)
  refine ⟨t, ⟨ht', he⟩, ?_⟩
  intro u hu'
  have hu'' : u ∈ Icc (-capD) capD := ⟨hu'.1.1.le, hu'.1.2.le⟩
  have hu1 : f u = 1 := hu'.2
  have ht1 : f t = 1 := he
  rcases le_total u t with h | h
  · have := hg hu'' ht h
    linarith
  · have := hg ht hu'' h
    linarith

#print axioms signedCap_spec
#print axioms signedCap_inflated_spec
#print axioms cap_speed
#print axioms end_section_bound
#print axioms signed_crossing
end
end FloquetReturnData
end
