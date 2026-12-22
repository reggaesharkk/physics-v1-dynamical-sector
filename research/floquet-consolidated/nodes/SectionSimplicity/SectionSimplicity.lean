module
public import SectionSpectrum
public import NeutralSimplicity

@[expose] public section


/-! The section fixed point has a nonzero neutral tangent. The strict
    transverse bounds also rule out a Jordan chain at that multiplier. -/
namespace FloquetReturnData
open FloquetBridge FloquetV45 Set Metric
noncomputable section

theorem section_floquet_neutral_simple {P : State → State} {s : Set State}
    (hs : Convex ℝ s)
    (hP : ∀ x ∈ s, ∃ M : RMat3, HasFDerivAt P (stateMatrix M) x ∧ MatRel finalW (matrixList M) ∧
      stateMatrix M (stateField wall x) = stateField wall (P x))
    (hbox : ∀ x ∈ s, StateRel endBox (P x))
    (hcenter : StateRel centerEndBox (P initialPoint))
    (hinclude : ∀ u ∈ closedBall (sectionRead initialPoint) ((1:ℝ)/10^10), sectionEmbed u ∈ s) :
    ∃ u ∈ closedBall (sectionRead initialPoint) ((1:ℝ)/10^10), ∃ M : RMat3,
      let x := sectionEmbed u
      let t := crossingTime (P x)
      signedCap (P x) t = x ∧ t ∈ Ioo (-capD) capD ∧
      HasFDerivAt (fun z => signedCap (P z) t) (stateMatrix M) x ∧ MatRel capN (matrixList M) ∧
      stateField wall x ≠ 0 ∧ stateMatrix M (stateField wall x) = stateField wall x ∧
      (∀ {z : ℂ} {w : Fin 3 → ℂ}, (∃ i, w i ≠ 0) →
        (∀ i, (∑ j, (M i j:ℂ) * w j) = z * w i) → z = 1 ∨ ‖z‖ < 1) ∧
      (∀ {z : ℂ} {w : Fin 3 → ℂ},
        (∀ i, (∑ j, (M i j:ℂ) * w j) = w i + z*(stateVec (stateField wall x) i : ℂ)) →
        z = 0 ∧ ∃ q : ℂ, ∀ i, w i = q*(stateVec (stateField wall x) i : ℂ)) := by
  obtain ⟨u, hu, M, hc, ht, hd, hM, hn, hv, he⟩ := section_spectrum hs hP hbox hcenter hinclude
  have hxT : sectionEmbed u ∈ stateBox capTube := by
    rw [← hc]
    exact (signedCap_spec (hbox _ (hinclude u hu))).2.1 _
  have hV : VecRel capG (stateList (stateField wall (sectionEmbed u))) :=
    cap_field_vec_rel (stateRel_of_box hxT)
  have hT : ∀ i, (∑ j, M i j * stateVec (stateField wall (sectionEmbed u)) j) =
      stateVec (stateField wall (sectionEmbed u)) i := by
    have hh := congrArg stateVec hv
    intro i
    have hi := congrFun hh i
    simpa only [stateMatrix_action, stateVec_vecState, jacMap_apply] using hi
  exact ⟨u, hu, M, hc, ht, hd, hM, hn, hv, he,
    fun hw => certified_neutral_chain hM hV cap_transverse_check hT hw⟩

#print axioms section_floquet_neutral_simple
end
end FloquetReturnData
end
