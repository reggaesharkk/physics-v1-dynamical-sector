module
public import FlowChain

@[expose] public section


/-! The affine ledger's matrix recurrence encloses the derivative of the
    composed real flow, once the affine state enclosure has been established. -/
namespace FloquetBridge

noncomputable section

theorem integerChain_eq_ledger (U W : ℕ → FloquetV45.Mat) {n : ℕ}
    (h0 : W 0 = FloquetV45.eye)
    (hs : ∀ k < n, W (k+1) = FloquetV45.mm (U k) (W k)) :
    integerChain U n = W n := by
  have aux (k : ℕ) (hk : k ≤ n) : integerChain U k = W k := by
    induction k with
    | zero => exact h0.symm
    | succ k ih =>
      rw [integerChain, ih (by omega), ← hs k (by omega)]
  exact aux n le_rfl

theorem validated_flow_derivative (F : ℕ → State → State) (A : ℕ → State → RMat3)
    (X : ℕ → FloquetV45.Vec) (U W : ℕ → FloquetV45.Mat) (x0 : State) {n : ℕ}
    (hx : ∀ k < n, StateRel (X k) (flowChain F k x0))
    (hF : ∀ k < n, ∀ z ∈ stateBox (X k), HasFDerivAt (F k) (stateMatrix (A k z)) z)
    (hU : ∀ k < n, ∀ z ∈ stateBox (X k), MatRel (U k) (matrixList (A k z)))
    (h0 : W 0 = FloquetV45.eye)
    (hs : ∀ k < n, W (k+1) = FloquetV45.mm (U k) (W k)) :
    ∃ M : RMat3, HasFDerivAt (flowChain F n) (stateMatrix M) x0 ∧
      MatRel (W n) (matrixList M) := by
  let V : ℕ → RMat3 := fun k => A k (flowChain F k x0)
  have hd : ∀ k < n, HasFDerivAt (F k) (stateMatrix (V k)) (flowChain F k x0) :=
    fun k hk => hF k hk _ (stateRel_mem_box (hx k hk))
  have hu : ∀ k < n, MatRel (U k) (matrixList (V k)) :=
    fun k hk => hU k hk _ (stateRel_mem_box (hx k hk))
  have he : ∀ k < n, flowChain F (k+1) x0 = F k (flowChain F k x0) := fun _ _ => rfl
  obtain ⟨hf, hm⟩ := flowChain_enclosed F V U (fun k => flowChain F k x0) he hd hu
  rw [integerChain_eq_ledger U W h0 hs] at hm
  exact ⟨realChain V n, hf, hm⟩

#print axioms integerChain_eq_ledger
#print axioms validated_flow_derivative
end
end FloquetBridge
end
