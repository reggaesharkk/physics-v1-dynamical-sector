module
public import ShardedAssembly

@[expose] public section


/-! Assemble the local kernel certificates without a 2,400-way reduction. -/
namespace FloquetReturnData
open FloquetBridge FloquetV45 Set Metric
noncomputable section

def sectionPeriodicConclusion (T : ℝ) : Prop :=
    ∃ (P : State → State) (u : SectionPlane) (M : RMat3),
      u ∈ closedBall (sectionRead initialPoint) ((1:ℝ)/10^10) ∧
      let x := sectionEmbed u
      let t := crossingTime (P x)
      0 < T+t ∧
      (∀ z ∈ sectionDomain, ∃ β : ℝ → State, β 0 = z ∧ β (T+t) = signedCap (P z) t ∧
        ∀ v ∈ Icc 0 (T+t), HasDerivWithinAt β (stateField wall (β v)) (Icc 0 (T+t)) v) ∧
      signedCap (P x) t = x ∧ t ∈ Ioo (-capD) capD ∧
      HasFDerivAt (fun z => signedCap (P z) t) (stateMatrix M) x ∧ MatRel capN (matrixList M) ∧
      stateField wall x ≠ 0 ∧ stateMatrix M (stateField wall x) = stateField wall x ∧
      ∀ {z : ℂ} {w : Fin 3 → ℂ}, (∃ i, w i ≠ 0) →
        (∀ i, (∑ j, (M i j:ℂ) * w j) = z * w i) → z = 1 ∨ ‖z‖ < 1

theorem sharded_floquet_periodic
    (frames : ℕ → ℕ → LedgerFrame) (steps : ℕ → ℕ → LedgerStep) (last : LedgerFrame)
    (centers : ℕ → ℕ → State) (lastCenter : State) {d : ℝ}
    (join : ∀ b < 47, frames b 50 = frames (b+1) 0) (finish : frames 47 50 = last)
    (checked : ∀ b < 48, ∀ i < 50,
      frameCheck sectionOffsets (frames b i) (steps b i) (frames b (i+1)))
    (certs : ∀ b < 48, ∀ i < 50,
      StepCertificate (steps b i).X (frames b i).C (steps b i).E (steps b i).U d)
    (centerRel : ∀ b < 48, ∀ i < 50, VecRel (frames b i).C (stateList (centers b i)))
    (lastRel : VecRel last.C (stateList lastCenter))
    (inside : ∀ b < 48, ∀ i < 50, centers b i ∈ stateBox (steps b i).X)
    (lengths : ∀ b < 48, ∀ i < 50, (steps b i).E.length = 3)
    (identity : (frames 0 0).W = eye)
    (initialOffset : VecRel (frames 0 0).D (stateList (initialPoint-centers 0 0)))
    (terminalEnd : endBox = va (va last.C (FloquetAffine.mv last.W sectionOffsets)) last.D)
    (terminalCenter : centerEndBox = va last.C last.D) (terminalMatrix : last.W = finalW)
    (hd : 0 ≤ d) (hT : capD ≤ (2400:ℝ)*d) : sectionPeriodicConclusion ((2400:ℝ)*d) := by
  let f := blockAt frames last
  let s := stepAt steps
  let c := blockAt centers lastCenter
  have hcheck : ∀ k < 2400, FloquetAffine.check sectionOffsets (f k).C (f k).W (f k).D
      (s k).X (s k).U (s k).E (f (k+1)).C (f (k+1)).W (f (k+1)).D :=
    sharded_checks sectionOffsets frames steps last join finish checked
  have hcert : (k : ℕ) → k < 2400 → StepCertificate (s k).X (f k).C (s k).E (s k).U d := by
    intro k hk
    simpa only [s, f, stepAt, blockAt_lt _ _ hk] using certs (k/50) (by omega) (k%50) (by omega)
  have hC : ∀ k ≤ 2400, VecRel (f k).C (stateList (c k)) := by
    intro k hk
    by_cases h : k < 2400
    · simpa only [f, c, blockAt_lt _ _ h] using centerRel (k/50) (by omega) (k%50) (by omega)
    · have he : k = 2400 := by omega
      subst k
      simpa only [f, c, blockAt_end] using lastRel
  have hc : ∀ k < 2400, c k ∈ stateBox (s k).X := by
    intro k hk
    simpa only [c, s, blockAt_lt _ _ hk, stepAt] using inside (k/50) (by omega) (k%50) (by omega)
  have hlen : ∀ k < 2400, (s k).E.length = 3 := by
    intro k hk
    exact lengths (k/50) (by omega) (k%50) (by omega)
  have h0 : (f 0).W = eye := identity
  have hm : MatRel (f 0).W (matrixList one3) := by rw [h0]; exact eye_encloses
  have hW : ∀ k < 2400, (f (k+1)).W = mm (s k).U (f k).W := fun k hk => (hcheck k hk).2.2.1
  have he : endBox = va (va (f 2400).C (FloquetAffine.mv (f 2400).W sectionOffsets)) (f 2400).D := by
    simpa only [f, blockAt_end] using terminalEnd
  have hce : centerEndBox = va (f 2400).C (f 2400).D := by
    simpa only [f, blockAt_end] using terminalCenter
  have hwf : (f 2400).W = finalW := by simpa only [f, blockAt_end] using terminalMatrix
  change sectionPeriodicConclusion ((2400:ℝ)*d)
  exact validated_floquet_section_periodic (fun k => (f k).C) (fun k => (f k).D)
    (fun k => (s k).X) (fun k => (s k).E) (fun k => (f k).W) (fun k => (s k).U) c
    hcert hd hC hm initialOffset hcheck hc hlen h0 hW he hce hwf hT

#print axioms sharded_floquet_periodic
end
end FloquetReturnData
end
