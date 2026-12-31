module
public import SignedReturnJoint72

@[expose] public section


/-! The derivative of the actual section return has the certified transverse
    matrix bound. The endpoint and local end-box hypotheses are explicit. -/
namespace FloquetReturnData
open FloquetBridge FloquetV45 Set
noncomputable section
open scoped BigOperators Topology
set_option maxHeartbeats 2000000

theorem projected_matrix_norm {M : RMat3} {x : State}
    (hM : MatRel capN (matrixList M)) (hx : x ∈ stateBox capTube) :
    ‖(alongProjection (stateField wall x)).comp ((stateMatrix M).comp sectionLift)‖ ≤
      (1:ℝ)/10 := by
  have hv := cap_field_vec_rel (stateRel_of_box hx)
  apply ContinuousLinearMap.opNorm_le_bound _ (by norm_num)
  intro w
  have hh := transverse_projection_bound hM hv (x := (0 : State)) (z := sectionLift w) (by rfl)
  have hn : ‖sectionLift w‖ = ‖w‖ := by
    change max ‖w.1‖ (max ‖(0:ℝ)‖ ‖w.2‖) = max ‖w.1‖ ‖w.2‖
    simp
  simpa only [sub_zero, hn, ContinuousLinearMap.comp_apply] using hh

theorem returnOnSection_certified_norm (P : State → State) {u : SectionPlane}
    {W : RMat3} (hP : HasFDerivAt P (stateMatrix W) (sectionEmbed u))
    (hW : MatRel finalW (matrixList W)) (hy : StateRel endBox (P (sectionEmbed u)))
    (hbox : ∀ᶠ v in 𝓝 u, StateRel endBox (P (sectionEmbed v))) :
    ∃ M : RMat3,
      HasFDerivAt (returnOnSection P)
        ((alongProjection (stateField wall
          (signedCap (P (sectionEmbed u)) (crossingTime (P (sectionEmbed u)))))).comp
            ((stateMatrix M).comp sectionLift)) u ∧
      MatRel capN (matrixList M) ∧
      ‖(alongProjection (stateField wall
          (signedCap (P (sectionEmbed u)) (crossingTime (P (sectionEmbed u)))))).comp
            ((stateMatrix M).comp sectionLift)‖ ≤ (1:ℝ)/10 := by
  obtain ⟨A, hR, hA⟩ := FloquetBridge.returnOnSection_certified_joint P hP hy hbox
  have hM : MatRel capN (matrixList (product3 A W)) := intMatVec_product_sound hR hW
  refine ⟨product3 A W, ?_, hM, ?_⟩
  · simpa only [stateMatrix_product] using hA
  · exact projected_matrix_norm hM ((signedCap_spec hy).2.1 _)

#print axioms projected_matrix_norm
#print axioms returnOnSection_certified_norm
end
end FloquetReturnData
end
