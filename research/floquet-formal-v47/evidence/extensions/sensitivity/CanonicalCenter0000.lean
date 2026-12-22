import CanonicalWallFlow
import Bind0000
import Inflated0000

open Set FloquetV45 FloquetBridge
open FloquetV45.Row0000

namespace FloquetBound.Row0000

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
      StateRel expectedEnd (wallRun X tube G h hab hh FloquetInflatedRows.checked_0000
        FloquetStepRows.checked_0000.2.2.2.1 field_ok.2 c b) := by
  have hc := FloquetStepRows.checked_0000
  have hm : FloquetTube.marginCheck (FloquetTube.inflate X) tube G h :=
    FloquetInflatedRows.checked_0000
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
end FloquetBound.Row0000
