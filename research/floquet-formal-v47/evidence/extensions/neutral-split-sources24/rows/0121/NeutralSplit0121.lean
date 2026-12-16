import Row0121
import CertifiedSteps
import CanonicalWallFlow
import WallVariationExistence
import WallTubeExistence
import StepBinding
import InflatedInteger
set_option maxRecDepth 1000
set_option maxHeartbeats 20000000


namespace FloquetStepRows
def X_0121 := FloquetV45.Row0121.X
def center_0121 := FloquetV45.Row0121.center
def tube_0121 := FloquetV45.Row0121.tube
def G_0121 := FloquetV45.Row0121.G
def h_0121 := FloquetV45.Row0121.h
def L_0121 : Int := 251775254009288403259052034547954766010453534176279598728016
theorem checked_0121 : FloquetTube.marginCheck X_0121 tube_0121 G_0121 h_0121 ∧
    FloquetTube.rangeCheck X_0121 ∧ FloquetTube.rangeCheck center_0121 ∧
    FloquetTube.rangeCheck tube_0121 ∧ 0 ≤ L_0121 ∧
    FloquetTube.iabs (FloquetV45.mul (FloquetV45.pt L_0121) h_0121).1 ≤ (FloquetV45.S/2)*2^32 ∧
    FloquetTube.iabs (FloquetV45.mul (FloquetV45.pt L_0121) h_0121).2 ≤ (FloquetV45.S/2)*2^32 ∧
    2*L_0121*h_0121.2 < FloquetV45.S*FloquetV45.S := by decide +kernel
#print axioms checked_0121
end FloquetStepRows
namespace FloquetInflatedRows
theorem checked_0121 : FloquetTube.marginCheck (FloquetTube.inflate FloquetStepRows.X_0121)
    FloquetStepRows.tube_0121 FloquetStepRows.G_0121 FloquetStepRows.h_0121 := by decide +kernel
#print axioms checked_0121
end FloquetInflatedRows


open FloquetV45 FloquetBridge
open FloquetV45.Row0121
open scoped BigOperators

namespace FloquetBound.Row0121

noncomputable section

theorem variation (α : ℝ → State)
    {s : Set ℝ} (hs : IsOpen s) {a b : ℝ} (hab : a < b) (hsub : Set.Icc a b ⊆ s)
    (hα : ∀ x ∈ s, HasDerivAt α (stateField wall (α x)) x)
    (hx : StateRel X (α a)) (hh : Contains S h (b-a)) :
    ∃ B : Fin 3 → Fin 3 → ℝ → ℝ,
      (∀ i j, B i j a = if i = j then 1 else 0) ∧
      (∀ i j t, t ∈ Set.Icc a b → HasDerivAt (B i j)
        (∑ l, jac3 wall (α t).1 (α t).2.1 (α t).2.2 i l * B l j t) t) ∧
      MatRel expectedU (matrixList (fun i j => B i j b)) := by
  have hDs : ∀ k < 24, (fun i => jetStep D R true i) k = true := by
    intro k hk
    by_cases h0 : k < 4
    · exact block_index (fun i => jetStep D R true i) 4 0 jet_D_0 k (by omega) (by omega)
    by_cases h4 : k < 8
    · exact block_index (fun i => jetStep D R true i) 4 4 jet_D_4 k (by omega) (by omega)
    by_cases h8 : k < 12
    · exact block_index (fun i => jetStep D R true i) 4 8 jet_D_8 k (by omega) (by omega)
    by_cases h12 : k < 16
    · exact block_index (fun i => jetStep D R true i) 4 12 jet_D_12 k (by omega) (by omega)
    by_cases h16 : k < 20
    · exact block_index (fun i => jetStep D R true i) 4 16 jet_D_16 k (by omega) (by omega)
    exact block_index (fun i => jetStep D R true i) 4 20 jet_D_20 k (by omega) (by omega)
  have hZs : ∀ k < 23, (fun i => jetStep J R true i) k = true := by
    intro k hk
    by_cases h0 : k < 4
    · exact block_index (fun i => jetStep J R true i) 4 0 jet_J_0 k (by omega) (by omega)
    by_cases h4 : k < 8
    · exact block_index (fun i => jetStep J R true i) 4 4 jet_J_4 k (by omega) (by omega)
    by_cases h8 : k < 12
    · exact block_index (fun i => jetStep J R true i) 4 8 jet_J_8 k (by omega) (by omega)
    by_cases h12 : k < 16
    · exact block_index (fun i => jetStep J R true i) 4 12 jet_J_12 k (by omega) (by omega)
    by_cases h16 : k < 20
    · exact block_index (fun i => jetStep J R true i) 4 16 jet_J_16 k (by omega) (by omega)
    exact block_index (fun i => jetStep J R true i) 3 20 jet_J_20 k (by omega) (by omega)
  have hVs : ∀ k < 24, (fun i => varStep D.J V i) k = true := by
    intro k hk
    by_cases h0 : k < 2
    · exact block_index (fun i => varStep D.J V i) 2 0 var_V_0 k (by omega) (by omega)
    by_cases h2 : k < 4
    · exact block_index (fun i => varStep D.J V i) 2 2 var_V_2 k (by omega) (by omega)
    by_cases h4 : k < 6
    · exact block_index (fun i => varStep D.J V i) 2 4 var_V_4 k (by omega) (by omega)
    by_cases h6 : k < 8
    · exact block_index (fun i => varStep D.J V i) 2 6 var_V_6 k (by omega) (by omega)
    by_cases h8 : k < 10
    · exact block_index (fun i => varStep D.J V i) 2 8 var_V_8 k (by omega) (by omega)
    by_cases h10 : k < 12
    · exact block_index (fun i => varStep D.J V i) 2 10 var_V_10 k (by omega) (by omega)
    by_cases h12 : k < 14
    · exact block_index (fun i => varStep D.J V i) 2 12 var_V_12 k (by omega) (by omega)
    by_cases h14 : k < 16
    · exact block_index (fun i => varStep D.J V i) 2 14 var_V_14 k (by omega) (by omega)
    by_cases h16 : k < 18
    · exact block_index (fun i => varStep D.J V i) 2 16 var_V_16 k (by omega) (by omega)
    by_cases h18 : k < 20
    · exact block_index (fun i => varStep D.J V i) 2 18 var_V_18 k (by omega) (by omega)
    by_cases h20 : k < 22
    · exact block_index (fun i => varStep D.J V i) 2 20 var_V_20 k (by omega) (by omega)
    exact block_index (fun i => varStep D.J V i) 2 22 var_V_22 k (by omega) (by omega)
  have hWs : ∀ k < 23, (fun i => varStep J.J W i) k = true := by
    intro k hk
    by_cases h0 : k < 2
    · exact block_index (fun i => varStep J.J W i) 2 0 var_W_0 k (by omega) (by omega)
    by_cases h2 : k < 4
    · exact block_index (fun i => varStep J.J W i) 2 2 var_W_2 k (by omega) (by omega)
    by_cases h4 : k < 6
    · exact block_index (fun i => varStep J.J W i) 2 4 var_W_4 k (by omega) (by omega)
    by_cases h6 : k < 8
    · exact block_index (fun i => varStep J.J W i) 2 6 var_W_6 k (by omega) (by omega)
    by_cases h8 : k < 10
    · exact block_index (fun i => varStep J.J W i) 2 8 var_W_8 k (by omega) (by omega)
    by_cases h10 : k < 12
    · exact block_index (fun i => varStep J.J W i) 2 10 var_W_10 k (by omega) (by omega)
    by_cases h12 : k < 14
    · exact block_index (fun i => varStep J.J W i) 2 12 var_W_12 k (by omega) (by omega)
    by_cases h14 : k < 16
    · exact block_index (fun i => varStep J.J W i) 2 14 var_W_14 k (by omega) (by omega)
    by_cases h16 : k < 18
    · exact block_index (fun i => varStep J.J W i) 2 16 var_W_16 k (by omega) (by omega)
    by_cases h18 : k < 20
    · exact block_index (fun i => varStep J.J W i) 2 18 var_W_18 k (by omega) (by omega)
    by_cases h20 : k < 22
    · exact block_index (fun i => varStep J.J W i) 2 20 var_W_20 k (by omega) (by omega)
    exact block_index (fun i => varStep J.J W i) 1 22 var_W_22 k (by omega) (by omega)
  have hc := FloquetStepRows.checked_0121
  have hhe : FloquetStepRows.h_0121 = h := rfl
  have he : expI (mul (pt FloquetStepRows.L_0121) h) = expectedExp := radius_ok.2.1
  have hV : atM V 0 = remainderMatrix (expI (mul (pt FloquetStepRows.L_0121) h)) := by
    rw [var_init.2.2.1, he]
    exact radius_ok.2.2.2.2
  have hl : |(mul (pt FloquetStepRows.L_0121) h).1| ≤ (S/2)*2^32 := by
    rw [← hhe]
    simpa only [FloquetTube.iabs, ← abs_eq_max_neg] using hc.2.2.2.2.2.1
  have hu : |(mul (pt FloquetStepRows.L_0121) h).2| ≤ (S/2)*2^32 := by
    rw [← hhe]
    simpa only [FloquetTube.iabs, ← abs_eq_max_neg] using hc.2.2.2.2.2.2.1
  obtain ⟨B, hBa, hB, ht⟩ := wall_variation_exists_sound D J X tube G h
    FloquetStepRows.L_0121 V W α hs hab hsub hα hx hh hc.1 hc.2.1 hc.2.2.2.1 field_ok.2
    initial_ok.2.1 initial_ok.2.2 hDs hZs radius_ok.1 hc.2.2.2.2.1 hl hu hc.2.2.2.2.2.2.2 hV
    var_init.2.2.2 var_init.2.1 hVs hWs
  rw [endpoint_ok.2.1, endpoint_ok.2.2.2] at ht
  exact ⟨B, hBa, hB, ht⟩

theorem flow_variation (y : State) {a b : ℝ} (hab : a < b)
    (hy : StateRel X y) (hh : Contains S h (b-a)) :
    ∃ δ > (0:ℝ), ∃ α : ℝ → State, α a = y ∧
      (∀ t ∈ Set.Ioo (a-δ) (b+δ), HasDerivAt α (stateField wall (α t)) t) ∧
      ∃ B : Fin 3 → Fin 3 → ℝ → ℝ,
        (∀ i j, B i j a = if i = j then 1 else 0) ∧
        (∀ i j t, t ∈ Set.Icc a b → HasDerivAt (B i j)
          (∑ l, jac3 wall (α t).1 (α t).2.1 (α t).2.2 i l * B l j t) t) ∧
        MatRel expectedU (matrixList (fun i j => B i j b)) := by
  have hc := FloquetStepRows.checked_0121
  obtain ⟨δ, hδ, α, ha, hα⟩ := wall_solution_from_margin X tube G h y hab hy hh
    hc.1 hc.2.2.2.1 field_ok.2
  have hsub : Set.Icc a b ⊆ Set.Ioo (a-δ) (b+δ) := by
    intro t ht
    constructor <;> linarith [ht.1, ht.2]
  have hy' : StateRel X (α a) := ha.symm ▸ hy
  exact ⟨δ, hδ, α, ha, hα, variation α isOpen_Ioo hab hsub hα hy' hh⟩

#print axioms variation
#print axioms flow_variation
end
end FloquetBound.Row0121


open Set FloquetV45 FloquetBridge
open FloquetV45.Row0121

namespace FloquetBound.Row0121

noncomputable section

private def boxSubset (C X : FloquetV45.Vec) : Prop :=
  ∀ i : Fin 3, (FloquetV45.atV X i.val).1 ≤ (FloquetV45.atV C i.val).1 ∧
    (FloquetV45.atV C i.val).2 ≤ (FloquetV45.atV X i.val).2

private theorem boxSubset_sound {C X : FloquetV45.Vec} {x : State}
    (h : boxSubset C X) (hx : StateRel C x) : StateRel X x := by
  have aux {i : Fin 3} {v : ℝ} (hv : Contains S (FloquetV45.atV C i.val) v) :
      Contains S (FloquetV45.atV X i.val) v := by
    have hl : ((FloquetV45.atV X i.val).1:ℝ) ≤ ((FloquetV45.atV C i.val).1:ℝ) := by
      exact_mod_cast (h i).1
    have hu : ((FloquetV45.atV C i.val).2:ℝ) ≤ ((FloquetV45.atV X i.val).2:ℝ) := by
      exact_mod_cast (h i).2
    exact ⟨hl.trans hv.1, hv.2.trans hu⟩
  exact ⟨aux (i := 0) hx.1, aux (i := 1) hx.2.1, aux (i := 2) hx.2.2⟩

theorem canonical_center_certificate {a b : ℝ} (hab : a < b) (hh : Contains S h (b-a)) :
    ∀ c, StateRel center c →
      StateRel expectedEnd (wallRun X tube G h hab hh FloquetInflatedRows.checked_0121
        FloquetStepRows.checked_0121.2.2.2.1 field_ok.2 c b) := by
  have hc := FloquetStepRows.checked_0121
  have hm : FloquetTube.marginCheck (FloquetTube.inflate X) tube G h :=
    FloquetInflatedRows.checked_0121
  have hcx : boxSubset center X := by
    intro i
    fin_cases i <;> decide +kernel
  have hAs : ∀ k < 24, (fun i => jetStep A R false i) k = true := by
    intro k hk
    by_cases h0 : k < 4
    · exact block_index _ 4 0 jet_A_0 k (by omega) (by omega)
    by_cases h4 : k < 8
    · exact block_index _ 4 4 jet_A_4 k (by omega) (by omega)
    by_cases h8 : k < 12
    · exact block_index _ 4 8 jet_A_8 k (by omega) (by omega)
    by_cases h12 : k < 16
    · exact block_index _ 4 12 jet_A_12 k (by omega) (by omega)
    by_cases h16 : k < 20
    · exact block_index _ 4 16 jet_A_16 k (by omega) (by omega)
    exact block_index _ 4 20 jet_A_20 k (by omega) (by omega)
  have hDs : ∀ k < 24, (fun i => jetStep D R true i) k = true := by
    intro k hk
    by_cases h0 : k < 4
    · exact block_index _ 4 0 jet_D_0 k (by omega) (by omega)
    by_cases h4 : k < 8
    · exact block_index _ 4 4 jet_D_4 k (by omega) (by omega)
    by_cases h8 : k < 12
    · exact block_index _ 4 8 jet_D_8 k (by omega) (by omega)
    by_cases h12 : k < 16
    · exact block_index _ 4 12 jet_D_12 k (by omega) (by omega)
    by_cases h16 : k < 20
    · exact block_index _ 4 16 jet_D_16 k (by omega) (by omega)
    exact block_index _ 4 20 jet_D_20 k (by omega) (by omega)
  intro c hcc
  have hcx' := boxSubset_sound hcx hcc
  obtain ⟨δ, hδ, α, ha, hα⟩ := wall_solution_from_margin X tube G h c hab hcx' hh
    hc.1 hc.2.2.2.1 field_ok.2
  have hsub : Icc a b ⊆ Ioo (a-δ) (b+δ) := by
    intro t ht
    exact ⟨by linarith [ht.1], by linarith [ht.2]⟩
  have hT := wall_tube_invariance X tube G h α isOpen_Ioo hab.le hsub hα
    (ha.symm ▸ hcx') hh (marginCheck_sound _ _ _ _ hc.1)
    (rangeCheck_sound _ hc.2.2.2.1) field_ok.2
  have hα' : ∀ t ∈ Icc a b, α t ∈ stateBox tube ∧
      HasDerivAt α (stateField wall (α t)) t :=
    fun t ht => ⟨stateRel_mem_box (hT t ht), hα t (hsub ht)⟩
  have hc' : StateRel center (α a) := ha.symm ▸ hcc
  have he := wall_center_step_sound A D X center tube G expectedEnd expectedStateRem h α
    isOpen_Ioo hab hsub hα (ha.symm ▸ hcx') hc' hh hc.1 hc.2.2.1 hc.2.2.2.1
    field_ok.2 initial_ok.1 initial_ok.2.1 hAs hDs endpoint_ok.1 endpoint_ok.2.2.1
  have hn := stateRel_inflate_nhds hcx'
  have hs := wallRun_spec X tube G h hab hh hm hc.2.2.2.1 field_ok.2 c hn.self_of_nhds
  have hu := wall_solution_unique tube hs.2 hα' (hs.1.trans ha.symm)
  simpa only [hu ⟨hab.le, le_rfl⟩] using he

#print axioms canonical_center_certificate
end
end FloquetBound.Row0121


open Set FloquetV45 FloquetBridge
open FloquetV45.Row0121

namespace FloquetBound.Row0121
noncomputable section

theorem canonical_neutral_flow_step_certificate {a b : ℝ} (hab : a < b)
    (hh : Contains S h (b-a)) :
    ∃ F : State → State,
      (∀ x, StateRel X x → ∃ α : ℝ → State, α a = x ∧ F x = α b ∧
        ∀ t ∈ Icc a b, α t ∈ stateBox tube ∧ HasDerivAt α (stateField wall (α t)) t) ∧
      (∀ c, StateRel center c → StateRel expectedEnd (F c)) ∧
      ∀ x, StateRel X x → ∃ A : Fin 3 → Fin 3 → ℝ → ℝ,
        HasFDerivAt F (stateMatrix (fun i j => A i j b)) x ∧
        MatRel expectedU (matrixList (fun i j => A i j b)) ∧
        stateMatrix (fun i j => A i j b) (stateField wall x) = stateField wall (F x) := by
  have hc := FloquetStepRows.checked_0121
  have hm : FloquetTube.marginCheck (FloquetTube.inflate X) tube G h :=
    FloquetInflatedRows.checked_0121
  let φ := wallRun X tube G h hab hh hm hc.2.2.2.1 field_ok.2
  refine ⟨fun y => φ y b, ?_, ?_, ?_⟩
  · intro x hx
    have hn := stateRel_inflate_nhds hx
    have hs := wallRun_spec X tube G h hab hh hm hc.2.2.2.1 field_ok.2 x hn.self_of_nhds
    exact ⟨φ x, hs.1, rfl, hs.2⟩
  · exact canonical_center_certificate hab hh
  · intro x hx
    obtain ⟨δ, hδ, α, ha, hα⟩ := wall_solution_from_margin X tube G h x hab hx hh
      hc.1 hc.2.2.2.1 field_ok.2
    have hsub : Icc a b ⊆ Ioo (a-δ) (b+δ) := by
      intro t ht
      exact ⟨by linarith [ht.1], by linarith [ht.2]⟩
    have hi : StateRel X (α a) := ha.symm ▸ hx
    have hT := wall_tube_invariance X tube G h α isOpen_Ioo hab.le hsub hα hi hh
      (marginCheck_sound _ _ _ _ hc.1) (rangeCheck_sound _ hc.2.2.2.1) field_ok.2
    have hα' : ∀ t ∈ Icc a b, α t ∈ stateBox tube ∧
        HasDerivAt α (stateField wall (α t)) t :=
      fun t ht => ⟨stateRel_mem_box (hT t ht), hα t (hsub ht)⟩
    obtain ⟨A, hAa, hA, hU⟩ := variation α isOpen_Ioo hab hsub hα hi hh
    have hn := stateRel_inflate_nhds hx
    have hs := wallRun_spec X tube G h hab hh hm hc.2.2.2.1 field_ok.2 x hn.self_of_nhds
    have he := wall_solution_unique tube hs.2 hα' (hs.1.trans ha.symm)
    have ht := wall_variation_neutral hab.le (fun t ht => (hα' t ht).2) hAa hA
    have ht' : stateMatrix (fun i j => A i j b) (stateField wall x) =
        stateField wall (φ x b) := by
      rw [ha] at ht
      rw [← he ⟨hab.le, le_rfl⟩] at ht
      exact ht
    exact ⟨A, wallRun_derivative_of_matrix X tube G h hab hh hm hc.2.2.2.1 field_ok.2
      hx α ha hα' A hAa hA, hU, ht'⟩

#print axioms canonical_neutral_flow_step_certificate
end
end FloquetBound.Row0121

namespace FloquetBound.Row0121
open Set FloquetV45 FloquetBridge
open FloquetV45.Row0121
noncomputable section
def certified_step : StepCertificate X center expectedEnd expectedU nominalTime := by
  have hd : (0:ℝ) < nominalTime := by norm_num [nominalTime]
  have hh : Contains S h (nominalTime - 0) := by norm_num [Contains, S, h, nominalTime]
  let H := canonical_neutral_flow_step_certificate (a := 0) hd hh
  refine ⟨H.choose, ?_, H.choose_spec.2.1, ?_⟩
  · intro x hx
    obtain ⟨α, ha, hb, hf⟩ := H.choose_spec.1 x hx
    exact ⟨α, ha, hb.symm, fun t ht => (hf t ht).2⟩
  · intro x hx
    obtain ⟨A, hdA, hA, ht⟩ := H.choose_spec.2.2 x hx
    exact ⟨fun i j => A i j nominalTime, hdA, hA, ht⟩
#print axioms certified_step
end
end FloquetBound.Row0121

#print axioms FloquetV45.Row0121.pilot_121_pass
