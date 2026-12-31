module
public import SectionClosure
public import CertifiedSteps

@[expose] public section


/-! Combine checked integer frames and real step certificates into a single
endpoint map on a set of initial states. -/
namespace FloquetReturnData
open FloquetBridge FloquetV45 Set
noncomputable section

theorem flowChain_congr {F G : ℕ → State → State} {n : ℕ}
    (h : ∀ k < n, F k = G k) : flowChain F n = flowChain G n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    change F n ∘ flowChain F n = G n ∘ flowChain G n
    rw [h n (by omega), ih (fun k hk => h k (by omega))]

theorem certified_chain_trajectory {X C E : ℕ → Vec} {U : ℕ → Mat} {d : ℝ} {n : ℕ}
    (cert : (k : ℕ) → k < n → StepCertificate (X k) (C k) (E k) (U k) d)
    (F : ℕ → State → State) (hF : ∀ k (hk : k < n), F k = (cert k hk).F)
    (hd : 0 ≤ d) (x : State) (hx : ∀ k < n, StateRel (X k) (flowChain F k x)) :
    ∃ α : ℝ → State, α 0 = x ∧ α ((n:ℝ)*d) = flowChain F n x ∧
      ∀ t ∈ Icc 0 ((n:ℝ)*d),
        HasDerivWithinAt α (stateField wall (α t)) (Icc 0 ((n:ℝ)*d)) t := by
  apply chain_has_trajectory (stateField wall) F d hd x n
  intro k hk
  obtain ⟨β, h0, h1, hβ⟩ := (cert k hk).flow _ (hx k hk)
  let a : ℝ := (k:ℝ)*d
  let γ : ℝ → State := fun t => β (t-a)
  have hg0 : γ ((k:ℝ)*d) = flowChain F k x := by simpa [γ, a] using h0
  have hg1 : γ (((k:ℝ)+1)*d) = flowChain F (k+1) x := by
    have he : ((k:ℝ)+1)*d-a = d := by dsimp [a]; ring
    change β (((k:ℝ)+1)*d-a) = _
    rw [he, h1, flowChain, Function.comp_apply, hF k hk]
  refine ⟨γ, hg0, hg1, ?_⟩
  intro t ht
  have ht' : t-a ∈ Icc 0 d := by
    dsimp only [a]
    constructor <;> nlinarith only [ht.1, ht.2]
  have ha : HasDerivAt (fun r : ℝ => r-a) 1 t := (hasDerivAt_id t).sub_const a
  have h := (hβ (t-a) ht').scomp t ha
  have h' : HasDerivAt γ (stateField wall (γ t)) t := by
    simpa only [γ, Function.comp_def, id_eq, one_smul] using h
  exact h'.hasDerivWithinAt

theorem certified_affine_endpoint
    (B : Vec) (C D X E : ℕ → Vec) (W U : ℕ → Mat) (c : ℕ → State)
    {n : ℕ} {d : ℝ} (s : Set State)
    (cert : (k : ℕ) → k < n → StepCertificate (X k) (C k) (E k) (U k) d)
    (hd : 0 ≤ d) (hB : ∀ x ∈ s, VecRel B (stateList (x-initialPoint)))
    (hC : ∀ k ≤ n, VecRel (C k) (stateList (c k)))
    (hM0 : MatRel (W 0) (matrixList one3))
    (hd0 : VecRel (D 0) (stateList (initialPoint-c 0)))
    (hcheck : ∀ k < n, FloquetAffine.check B (C k) (W k) (D k) (X k) (U k)
      (E k) (C (k+1)) (W (k+1)) (D (k+1)))
    (hc : ∀ k < n, c k ∈ stateBox (X k)) (hEl : ∀ k < n, (E k).length = 3)
    (h0 : W 0 = eye) (hW : ∀ k < n, W (k+1) = mm (U k) (W k))
    (hend : endBox = va (va (C n) (FloquetAffine.mv (W n) B)) (D n))
    (hcenter : centerEndBox = va (C n) (D n)) :
    ∃ P : State → State,
      (∀ x ∈ s, ∃ M : RMat3, HasFDerivAt P (stateMatrix M) x ∧
        MatRel (W n) (matrixList M) ∧
        stateMatrix M (stateField wall x) = stateField wall (P x)) ∧
      (∀ x ∈ s, StateRel endBox (P x)) ∧
      (initialPoint ∈ s → StateRel centerEndBox (P initialPoint)) ∧
      (∀ x ∈ s, ∃ α : ℝ → State, α 0 = x ∧ α ((n:ℝ)*d) = P x ∧
        ∀ t ∈ Icc 0 ((n:ℝ)*d),
          HasDerivWithinAt α (stateField wall (α t)) (Icc 0 ((n:ℝ)*d)) t) := by
  classical
  let F : ℕ → State → State := fun k => if hk : k < n then (cert k hk).F else id
  let P := flowChain F n
  have frame (x : State) (hx : x ∈ s) : ∃ (M M' : RMat3) (d' : State),
      HasFDerivAt P (stateMatrix M) x ∧ MatRel (W n) (matrixList M) ∧
      stateMatrix M (stateField wall x) = stateField wall (P x) ∧
      MatRel (W n) (matrixList M') ∧ VecRel (D n) (stateList d') ∧
      (∀ k < n, StateRel (X k) (flowChain F k x)) ∧
      P x = c n + stateMatrix M' (x-initialPoint) + d' := by
    have hx0 : x = c 0 + stateMatrix one3 (x-initialPoint) + (initialPoint-c 0) := by
      rw [stateMatrix_one, ContinuousLinearMap.id_apply]
      abel
    obtain ⟨F', M, hF', hd, hM, ht, hX, M', d', hM', hd', he⟩ :=
      certified_steps_compose B C D X E W U (x-initialPoint) x c one3 (initialPoint-c 0)
        cert (hB x hx) hC hM0 hd0 hx0 hcheck hc hEl h0 hW
    have heq : flowChain F' n = P := flowChain_congr (fun k hk =>
      (hF' k hk).trans (by simp only [F, dif_pos hk]))
    have hX' : ∀ k < n, StateRel (X k) (flowChain F k x) := by
      intro k hk
      have heqk : flowChain F' k = flowChain F k := flowChain_congr (fun j hj =>
        (hF' j (hj.trans hk)).trans (by simp only [F, dif_pos (hj.trans hk)]))
      rw [← heqk]
      exact hX k hk
    rw [heq] at hd ht he
    exact ⟨M, M', d', hd, hM, ht, hM', hd', hX', he⟩
  refine ⟨P, ?_, ?_, ?_, ?_⟩
  · intro x hx
    obtain ⟨M, _, _, hd, hM, ht, _⟩ := frame x hx
    exact ⟨M, hd, hM, ht⟩
  · intro x hx
    obtain ⟨_, M', d', _, _, _, hM', hd', _, he⟩ := frame x hx
    exact affine_frame_mem hend (hB x hx) (hC n le_rfl) hd' hM' he
  · intro hx
    obtain ⟨_, M', d', _, _, _, _, hd', _, he⟩ := frame initialPoint hx
    have he' : P initialPoint = c n + d' := by simpa using he
    rw [hcenter]
    apply stateRel_of_vecRel
    rw [he', stateList_add]
    exact vecRel_add (hC n le_rfl) hd'
  · intro x hx
    obtain ⟨_, _, _, _, _, _, _, _, hX, _⟩ := frame x hx
    exact certified_chain_trajectory cert F (fun k hk => by simp only [F, dif_pos hk]) hd x hX

#print axioms flowChain_congr
#print axioms certified_chain_trajectory
#print axioms certified_affine_endpoint
end
end FloquetReturnData
end
