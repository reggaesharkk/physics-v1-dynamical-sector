module
public import CapFlow
public import FloquetSpectrum

@[expose] public section


/-! Apply the checked transverse bounds to the derivative of an actual
periodic wall trajectory, once the complete preceding flow is identified. -/
namespace FloquetReturnData
open FloquetBridge FloquetV45 Set
open scoped BigOperators

noncomputable section

theorem stateRel_of_box {T : FloquetV45.Vec} {z : State} (hz : z ∈ stateBox T) :
    StateRel T z := by
  have hs : (0:ℝ) < (S:ℝ) := by exact_mod_cast (show (0:ℤ) < S by decide)
  exact ⟨⟨(div_le_iff₀ hs).mp hz.1.1, (le_div_iff₀ hs).mp hz.1.2⟩,
    ⟨(div_le_iff₀ hs).mp hz.2.1.1, (le_div_iff₀ hs).mp hz.2.1.2⟩,
    ⟨(div_le_iff₀ hs).mp hz.2.2.1, (le_div_iff₀ hs).mp hz.2.2.2⟩⟩

theorem cap_field_vec_rel {z : State} (hz : StateRel capTube z) :
    VecRel capG (stateList (stateField wall z)) := by
  have h := cap_field_rel hz
  have he : capG = [atV capG 0, atV capG 1, atV capG 2] := rfl
  rw [he]
  exact .cons h.1 (.cons h.2.1 (.cons h.2.2 .nil))

theorem flowChain_neutral (F : ℕ → State → State) (A : ℕ → RMat3) (x : State) {n : ℕ}
    (h : ∀ k < n, stateMatrix (A k) (stateField wall (flowChain F k x)) =
      stateField wall (flowChain F (k+1) x)) :
    stateMatrix (realChain A n) (stateField wall x) = stateField wall (flowChain F n x) := by
  induction n with
  | zero => simpa only [realChain, flowChain, stateMatrix_one, ContinuousLinearMap.id_apply,
      id_eq]
  | succ n ih =>
    rw [realChain, stateMatrix_product, ContinuousLinearMap.comp_apply,
      ih (fun k hk => h k (by omega))]
    exact h n (by omega)

theorem fixed_duration_wall_spectrum {P : State → State} {x y : State} {W : RMat3}
    (hy : StateRel endBox y) (hPy : P x = y) (hclose : capRun y capD = x)
    (hP : HasFDerivAt P (stateMatrix W) x)
    (hW : MatRel finalW (matrixList W))
    (ht : stateMatrix W (stateField wall x) = stateField wall y) :
    ∃ M : RMat3,
      HasFDerivAt (fun z => capRun (P z) capD) (stateMatrix M) x ∧
      MatRel capN (matrixList M) ∧
      ∀ {z : ℂ} {w : Fin 3 → ℂ}, (∃ i, w i ≠ 0) →
        (∀ i, (∑ j, (M i j:ℂ) * w j) = z * w i) → z = 1 ∨ ‖z‖ < 1 := by
  obtain ⟨A, hdA, hA, htA⟩ := cap_run_derivative hy
  have hdA' : HasFDerivAt (fun z => capRun z capD) (stateMatrix A) (P x) := by
    rw [hPy]
    exact hdA
  have hd : HasFDerivAt (fun z => capRun (P z) capD)
      (stateMatrix (product3 A W)) x := by
    rw [stateMatrix_product]
    exact hdA'.comp x hP
  have hn : stateMatrix (product3 A W) (stateField wall x) = stateField wall x := by
    rw [stateMatrix_product, ContinuousLinearMap.comp_apply, ht, htA, hclose]
  have hN : MatRel capN (matrixList (product3 A W)) :=
    intMatVec_product_sound hA hW
  have hs := wallRun_spec endBox capTube capG capH cap_pos cap_hh cap_checks.1
    cap_checks.2.1 rfl y (stateRel_inflate_nhds hy).self_of_nhds
  have hxT : StateRel capTube x := by
    rw [← hclose]
    exact stateRel_of_box (hs.2 capD ⟨cap_pos.le, le_rfl⟩).1
  have hV : VecRel capG (stateList (stateField wall x)) :=
    cap_field_vec_rel hxT
  have hv : ∀ i, (∑ j, product3 A W i j * stateVec (stateField wall x) j) =
      stateVec (stateField wall x) i := by
    have he := congrArg stateVec hn
    intro i
    have hi := congrFun he i
    simpa only [stateMatrix_action, stateVec_vecState, jacMap_apply] using hi
  exact ⟨product3 A W, hd, hN, fun hw he => certified_floquet_spectrum hN hV
    cap_transverse_check hv hw he⟩

#print axioms stateRel_of_box
#print axioms cap_field_vec_rel
#print axioms flowChain_neutral
#print axioms fixed_duration_wall_spectrum
end
end FloquetReturnData
end
