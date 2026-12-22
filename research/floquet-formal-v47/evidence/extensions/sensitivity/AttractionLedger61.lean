import SectionAttraction60
import ReturnLedger56

/-! Transfer attraction of the section iterates to trajectories of the wall ODE. -/
namespace FloquetReturnData
open FloquetBridge FloquetV45 Set Metric Filter
open scoped Topology
noncomputable section
set_option maxHeartbeats 20000000

def sectionAttractionConclusion (T : ℝ) : Prop :=
    ∃ (P : State → State) (u : SectionPlane),
      u ∈ closedBall (sectionRead initialPoint) ((1:ℝ)/10^10) ∧
      let x := sectionEmbed u
      let t := crossingTime (P x)
      0 < T+t ∧ signedCap (P x) t = x ∧
      (∀ z ∈ sectionDomain, ∃ β : ℝ → State, β 0 = z ∧
        β (T + crossingTime (P z)) = signedCap (P z) (crossingTime (P z)) ∧
        ∀ v ∈ Icc 0 (T + crossingTime (P z)),
          HasDerivWithinAt β (stateField wall (β v)) (Icc 0 (T + crossingTime (P z))) v) ∧
      ∀ v ∈ closedBall (sectionRead initialPoint) ((1:ℝ)/10^10),
        Tendsto (fun n : ℕ => ((returnOnSection P)^[n]) v) atTop (𝓝 u)

theorem validated_section_attracts
    (C D X E : ℕ → Vec) (W U : ℕ → Mat) (c : ℕ → State)
    {n : ℕ} {d : ℝ} (cert : (k : ℕ) → k < n → StepCertificate (X k) (C k) (E k) (U k) d)
    (hd : 0 ≤ d) (hC : ∀ k ≤ n, VecRel (C k) (stateList (c k)))
    (hM0 : MatRel (W 0) (matrixList one3)) (hd0 : VecRel (D 0) (stateList (initialPoint-c 0)))
    (hcheck : ∀ k < n, FloquetAffine.check sectionOffsets (C k) (W k) (D k) (X k) (U k)
      (E k) (C (k+1)) (W (k+1)) (D (k+1)))
    (hc : ∀ k < n, c k ∈ stateBox (X k)) (hEl : ∀ k < n, (E k).length = 3)
    (h0 : W 0 = eye) (hW : ∀ k < n, W (k+1) = mm (U k) (W k))
    (hEnd : endBox = va (va (C n) (FloquetAffine.mv (W n) sectionOffsets)) (D n))
    (hCenter : centerEndBox = va (C n) (D n)) (hFinal : W n = finalW)
    (hT : capD ≤ (n:ℝ)*d) : sectionAttractionConclusion ((n:ℝ)*d) := by
  have hinclude : ∀ u ∈ closedBall (sectionRead initialPoint) ((1:ℝ)/10^10),
      sectionEmbed u ∈ sectionDomain := sectionEmbed_mem_domain
  obtain ⟨P, hp, hbox, hcenter, hpath⟩ := certified_affine_endpoint sectionOffsets C D X E W U c
    sectionDomain cert hd (fun x hx => sectionDomain_enclosed hx) hC hM0 hd0 hcheck hc hEl h0 hW hEnd hCenter
  have hp' : ∀ x ∈ sectionDomain, ∃ M : RMat3, HasFDerivAt P (stateMatrix M) x ∧
      MatRel finalW (matrixList M) ∧ stateMatrix M (stateField wall x) = stateField wall (P x) := by
    simpa only [hFinal] using hp
  have hi : initialPoint ∈ sectionDomain := hinclude (sectionRead initialPoint)
    (mem_closedBall_self (by norm_num))
  obtain ⟨u, hu, hfix, hlim⟩ := section_return_attracts sectionDomain_convex
    (fun x hx => let ⟨M, hM, hR, _⟩ := hp' x hx; ⟨M, hM, hR⟩) hbox (hcenter hi) hinclude
  have ht := (crossingTime_spec (hbox _ (hinclude u hu))).1
  refine ⟨P, u, hu, by linarith [ht.1], hfix, ?_, hlim⟩
  intro z hz
  obtain ⟨α, ha, hb, hα⟩ := hpath z hz
  exact trajectory_to_signed_endpoint hT (crossingTime_spec (hbox z hz)).1 (hbox z hz) α ha hb hα

#print axioms validated_section_attracts
end
end FloquetReturnData
