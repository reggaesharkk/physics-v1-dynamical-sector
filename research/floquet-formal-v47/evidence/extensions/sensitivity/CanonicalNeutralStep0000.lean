import CanonicalCenter0000
import Bind0000
import Inflated0000
import AutonomousNeutral

open Set FloquetV45 FloquetBridge
open FloquetV45.Row0000

namespace FloquetBound.Row0000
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
  have hc := FloquetStepRows.checked_0000
  have hm : FloquetTube.marginCheck (FloquetTube.inflate X) tube G h :=
    FloquetInflatedRows.checked_0000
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
end FloquetBound.Row0000
