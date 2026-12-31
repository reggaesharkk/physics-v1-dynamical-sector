module
public import SignedCapDerivative

@[expose] public section


/-! The monodromy at a closed trajectory with a signed terminal correction. -/
namespace FloquetReturnData
open FloquetBridge FloquetV45 Set
noncomputable section
open scoped BigOperators

theorem signed_wall_spectrum {P : State → State} {x y : State} {W : RMat3}
    {σ t : ℝ} (hσ : σ = 1 ∨ σ = -1) (ht : 0 ≤ t) (ht' : t < capD)
    (hy : StateRel endBox y) (hPy : P x = y) (hclose : signedCap y (σ*t) = x)
    (hP : HasFDerivAt P (stateMatrix W) x)
    (hW : MatRel finalW (matrixList W))
    (hT : stateMatrix W (stateField wall x) = stateField wall y) :
    ∃ M : RMat3,
      HasFDerivAt (fun z => signedCap (P z) (σ*t)) (stateMatrix M) x ∧
      MatRel capN (matrixList M) ∧
      ∀ {z : ℂ} {w : Fin 3 → ℂ}, (∃ i, w i ≠ 0) →
        (∀ i, (∑ j, (M i j:ℂ) * w j) = z * w i) → z = 1 ∨ ‖z‖ < 1 := by
  obtain ⟨A, hdA, hA, htA⟩ := signed_cap_spatial_derivative hy hσ ht ht'
  have hdA' : HasFDerivAt (fun z => signedCap z (σ*t)) (stateMatrix A) (P x) := by
    rw [hPy]
    exact hdA
  have hd : HasFDerivAt (fun z => signedCap (P z) (σ*t))
      (stateMatrix (product3 A W)) x := by
    rw [stateMatrix_product]
    exact hdA'.comp x hP
  have hn : stateMatrix (product3 A W) (stateField wall x) = stateField wall x := by
    rw [stateMatrix_product, ContinuousLinearMap.comp_apply, hT, htA, hclose]
  have hN : MatRel capN (matrixList (product3 A W)) := intMatVec_product_sound hA hW
  have hV : VecRel capG (stateList (stateField wall x)) := by
    rw [← hclose]
    exact cap_field_vec_rel (stateRel_of_box ((signedCap_spec hy).2.1 (σ*t)))
  have hv : ∀ i, (∑ j, product3 A W i j * stateVec (stateField wall x) j) =
      stateVec (stateField wall x) i := by
    have he := congrArg stateVec hn
    intro i
    have hi := congrFun he i
    simpa only [stateMatrix_action, stateVec_vecState, jacMap_apply] using hi
  exact ⟨product3 A W, hd, hN, fun hw he => certified_floquet_spectrum hN hV
    cap_transverse_check hv hw he⟩

#print axioms signed_wall_spectrum
end
end FloquetReturnData
end
