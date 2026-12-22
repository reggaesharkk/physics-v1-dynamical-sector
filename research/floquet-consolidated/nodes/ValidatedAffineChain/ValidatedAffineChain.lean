module
public import FlowChain

@[expose] public section


/-! Propagate affine integer certificates along real endpoint maps.  The
    hypotheses are local step certificates and exact integer equalities. -/
namespace FloquetBridge

noncomputable section
open Set

theorem stateRel_of_vecRel {X : FloquetV45.Vec} {z : State}
    (h : VecRel X (stateList z)) : StateRel X z := by
  change List.Forall₂ (Contains FloquetV45.S) X [z.1, z.2.1, z.2.2] at h
  cases h with
  | cons h0 ht =>
    cases ht with
    | cons h1 ht =>
      cases ht with
      | cons h2 ht =>
        cases ht
        exact ⟨h0, h1, h2⟩

theorem affine_frame_mem {B C D X : FloquetV45.Vec} {W : FloquetV45.Mat}
    {b c d x : State} {M : RMat3}
    (hX : X = FloquetV45.va (FloquetV45.va C (FloquetAffine.mv W B)) D)
    (hB : VecRel B (stateList b)) (hC : VecRel C (stateList c))
    (hD : VecRel D (stateList d)) (hW : MatRel W (matrixList M))
    (hx : x = c + stateMatrix M b + d) : StateRel X x := by
  apply stateRel_of_vecRel
  rw [hX, hx, stateList_add, stateList_add]
  exact vecRel_add (vecRel_add hC (intMatVec_sound hW hB)) hD

theorem affine_frame_next (F : State → State) (A : State → RMat3)
    {B C D X E NC ND : FloquetV45.Vec} {W U NW : FloquetV45.Mat}
    {b c d x nc : State} {M : RMat3}
    (hcheck : FloquetAffine.check B C W D X U E NC NW ND)
    (hB : VecRel B (stateList b)) (hC : VecRel C (stateList c))
    (hD : VecRel D (stateList d)) (hW : MatRel W (matrixList M))
    (hE : VecRel E (stateList (F c))) (hNC : VecRel NC (stateList nc))
    (hc : c ∈ stateBox X) (hx : x = c + stateMatrix M b + d)
    (hF : ∀ z ∈ stateBox X, HasFDerivAt F (stateMatrix (A z)) z)
    (hU : ∀ z ∈ stateBox X, MatRel U (matrixList (A z))) :
    StateRel X x ∧ ∃ M' d', MatRel NW (matrixList M') ∧ VecRel ND (stateList d') ∧
      F x = nc + stateMatrix M' b + d' := by
  obtain ⟨hX, _, hNW, hND⟩ := hcheck
  have hxin : StateRel X x := affine_frame_mem hX hB hC hD hW hx
  obtain ⟨N, hN, he⟩ := enclosed_mean_value F A (stateBox_convex X) hF U hU hc
    (stateRel_mem_box hxin)
  refine ⟨hxin, product3 N M, stateMatrix N d + (F c - nc), ?_, ?_, ?_⟩
  · rw [hNW]
    exact intMatVec_product_sound hN hW
  · rw [hND, stateList_add, stateList_sub]
    exact vecRel_add (intMatVec_sound hN hD) (vecRel_sub hE hNC)
  · rw [affine_step F x c b d N M hx he]
    abel

theorem validated_affine_chain (F : ℕ → State → State) (A : ℕ → State → RMat3)
    (B : FloquetV45.Vec) (C D X E : ℕ → FloquetV45.Vec) (W U : ℕ → FloquetV45.Mat)
    (b x0 : State) (c : ℕ → State) (M0 : RMat3) (d0 : State) {n : ℕ}
    (hB : VecRel B (stateList b))
    (hC : ∀ k ≤ n, VecRel (C k) (stateList (c k)))
    (hM0 : MatRel (W 0) (matrixList M0)) (hd0 : VecRel (D 0) (stateList d0))
    (hx0 : x0 = c 0 + stateMatrix M0 b + d0)
    (hcheck : ∀ k < n, FloquetAffine.check B (C k) (W k) (D k) (X k) (U k)
      (E k) (C (k+1)) (W (k+1)) (D (k+1)))
    (hc : ∀ k < n, c k ∈ stateBox (X k))
    (hE : ∀ k < n, VecRel (E k) (stateList (F k (c k))))
    (hF : ∀ k < n, ∀ z ∈ stateBox (X k), HasFDerivAt (F k) (stateMatrix (A k z)) z)
    (hU : ∀ k < n, ∀ z ∈ stateBox (X k), MatRel (U k) (matrixList (A k z))) :
    (∀ k ≤ n, ∃ M d, MatRel (W k) (matrixList M) ∧ VecRel (D k) (stateList d) ∧
      flowChain F k x0 = c k + stateMatrix M b + d) ∧
    (∀ k < n, StateRel (X k) (flowChain F k x0)) := by
  have frame (k : ℕ) (hk : k ≤ n) : ∃ M d, MatRel (W k) (matrixList M) ∧
      VecRel (D k) (stateList d) ∧ flowChain F k x0 = c k + stateMatrix M b + d := by
    induction k with
    | zero => exact ⟨M0, d0, hM0, hd0, hx0⟩
    | succ k ih =>
      obtain ⟨M, d, hM, hd, he⟩ := ih (by omega)
      obtain ⟨_, M', d', hM', hd', he'⟩ := affine_frame_next (F k) (A k)
        (hcheck k (by omega)) hB (hC k (by omega)) hd hM (hE k (by omega))
        (hC (k+1) (by omega)) (hc k (by omega)) he (hF k (by omega)) (hU k (by omega))
      exact ⟨M', d', hM', hd', he'⟩
  refine ⟨frame, ?_⟩
  intro k hk
  obtain ⟨M, d, hM, hd, he⟩ := frame k hk.le
  exact affine_frame_mem (hcheck k hk).1 hB (hC k hk.le) hd hM he

#print axioms stateRel_of_vecRel
#print axioms affine_frame_mem
#print axioms affine_frame_next
#print axioms validated_affine_chain
end
end FloquetBridge
end
