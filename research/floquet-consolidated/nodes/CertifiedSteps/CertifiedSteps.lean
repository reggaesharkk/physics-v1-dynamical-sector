module
public import AutonomousNeutral
public import ValidatedAffineChain
public import FlowGluing
public import PeriodicSpectrum

@[expose] public section


/-! Interface for independently checked real-flow steps and their composition. -/
namespace FloquetBridge
noncomputable section
open Set FloquetV45

def nominalTime : ℝ := (9302297677999547:ℝ)/10^15/2400

structure StepCertificate (X C E : FloquetV45.Vec) (U : FloquetV45.Mat) (d : ℝ) where
  F : State → State
  flow : ∀ x, StateRel X x → ∃ α : ℝ → State, α 0 = x ∧ α d = F x ∧
    ∀ t ∈ Icc 0 d, HasDerivAt α (stateField wall (α t)) t
  center : ∀ c, StateRel C c → StateRel E (F c)
  derivative : ∀ x, StateRel X x → ∃ M : RMat3, HasFDerivAt F (stateMatrix M) x ∧
    MatRel U (matrixList M) ∧ stateMatrix M (stateField wall x) = stateField wall (F x)

theorem vecRel_of_stateRel {X : FloquetV45.Vec} {x : State} (hx : StateRel X x)
    (hl : X.length = 3) : VecRel X (stateList x) := by
  rcases X with _ | ⟨a, X⟩
  · simp at hl
  rcases X with _ | ⟨b, X⟩
  · simp at hl
  rcases X with _ | ⟨c, X⟩
  · simp at hl
  cases X with
  | nil => exact .cons hx.1 (.cons hx.2.1 (.cons hx.2.2 .nil))
  | cons d ds => simp at hl

theorem certified_steps_compose
    (B : FloquetV45.Vec) (C D X E : ℕ → FloquetV45.Vec) (W U : ℕ → FloquetV45.Mat)
    (b x0 : State) (c : ℕ → State) (M0 : RMat3) (d0 : State) {n : ℕ} {d : ℝ}
    (s : (k : ℕ) → k < n → StepCertificate (X k) (C k) (E k) (U k) d)
    (hB : VecRel B (stateList b)) (hC : ∀ k ≤ n, VecRel (C k) (stateList (c k)))
    (hM0 : MatRel (W 0) (matrixList M0)) (hd0 : VecRel (D 0) (stateList d0))
    (hx0 : x0 = c 0 + stateMatrix M0 b + d0)
    (hcheck : ∀ k < n, FloquetAffine.check B (C k) (W k) (D k) (X k) (U k)
      (E k) (C (k+1)) (W (k+1)) (D (k+1)))
    (hc : ∀ k < n, c k ∈ stateBox (X k)) (hEl : ∀ k < n, (E k).length = 3)
    (h0 : W 0 = FloquetV45.eye)
    (hW : ∀ k < n, W (k+1) = FloquetV45.mm (U k) (W k)) :
    ∃ (F : ℕ → State → State) (M : RMat3),
      (∀ k (hk : k < n), F k = (s k hk).F) ∧
      HasFDerivAt (flowChain F n) (stateMatrix M) x0 ∧ MatRel (W n) (matrixList M) ∧
      stateMatrix M (stateField wall x0) = stateField wall (flowChain F n x0) ∧
      (∀ k < n, StateRel (X k) (flowChain F k x0)) ∧
      (∃ M' d', MatRel (W n) (matrixList M') ∧ VecRel (D n) (stateList d') ∧
        flowChain F n x0 = c n + stateMatrix M' b + d') := by
  classical
  let F : ℕ → State → State := fun k => if hk : k < n then (s k hk).F else id
  let A : ℕ → State → RMat3 := fun k z =>
    if hk : k < n then if hz : StateRel (X k) z then ((s k hk).derivative z hz).choose else 0 else 0
  have hF (k : ℕ) (hk : k < n) (z : State) (hz : z ∈ stateBox (X k)) :
      HasFDerivAt (F k) (stateMatrix (A k z)) z := by
    have hr := FloquetReturnData.stateRel_of_box hz
    simpa only [F, A, dif_pos hk, dif_pos hr] using ((s k hk).derivative z hr).choose_spec.1
  have hU (k : ℕ) (hk : k < n) (z : State) (hz : z ∈ stateBox (X k)) :
      MatRel (U k) (matrixList (A k z)) := by
    have hr := FloquetReturnData.stateRel_of_box hz
    simpa only [A, dif_pos hk, dif_pos hr] using ((s k hk).derivative z hr).choose_spec.2.1
  have hE (k : ℕ) (hk : k < n) : VecRel (E k) (stateList (F k (c k))) := by
    have hr : StateRel (C k) (c k) := stateRel_of_vecRel (hC k hk.le)
    have he : StateRel (E k) (F k (c k)) := by
      simpa only [F, dif_pos hk] using (s k hk).center (c k) hr
    exact vecRel_of_stateRel he (hEl k hk)
  obtain ⟨hf, hx⟩ := validated_affine_chain F A B C D X E W U b x0 c M0 d0 hB hC hM0 hd0 hx0
    hcheck hc hE hF hU
  let y : ℕ → State := fun k => flowChain F k x0
  let V : ℕ → RMat3 := fun k => A k (y k)
  have hd (k : ℕ) (hk : k < n) : HasFDerivAt (F k) (stateMatrix (V k)) (y k) :=
    hF k hk _ (stateRel_mem_box (hx k hk))
  have hu (k : ℕ) (hk : k < n) : MatRel (U k) (matrixList (V k)) :=
    hU k hk _ (stateRel_mem_box (hx k hk))
  have hn (k : ℕ) (hk : k < n) : stateMatrix (V k) (stateField wall (y k)) =
      stateField wall (y (k+1)) := by
    have hr := hx k hk
    have hp := ((s k hk).derivative (y k) hr).choose_spec.2.2
    simpa only [V, A, F, dif_pos hk, dif_pos hr, y, flowChain, Function.comp_apply] using hp
  have he : ∀ k < n, y (k+1) = F k (y k) := fun _ _ => rfl
  have hder := realChain_derivative F V y he hd
  have hmat := integerChain_encloses U V hu
  rw [integerChain_eq_ledger U W h0 hW] at hmat
  have htan := FloquetReturnData.flowChain_neutral F V x0 hn
  refine ⟨F, realChain V n, (fun k hk => by simp only [F, dif_pos hk]), ?_, hmat, htan, hx, hf n le_rfl⟩
  exact hder

#print axioms certified_steps_compose
end
end FloquetBridge
end
