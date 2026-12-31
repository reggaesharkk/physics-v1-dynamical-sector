module
public import PeriodicTrajectory

@[expose] public section


/-! A periodic solution and its fixed-time monodromy from checked steps. -/
namespace FloquetReturnData
open FloquetBridge FloquetV45 Set Metric Filter
open scoped Topology
noncomputable section

theorem validated_floquet_periodic
    (B : Vec) (C D X E : ℕ → Vec) (W U : ℕ → Mat) (c : ℕ → State)
    {n : ℕ} {d : ℝ} (s : Set State) (hs : Convex ℝ s)
    (cert : (k : ℕ) → k < n → StepCertificate (X k) (C k) (E k) (U k) d)
    (hd : 0 ≤ d) (hB : ∀ x ∈ s, VecRel B (stateList (x-initialPoint)))
    (hC : ∀ k ≤ n, VecRel (C k) (stateList (c k)))
    (hM0 : MatRel (W 0) (matrixList one3)) (hd0 : VecRel (D 0) (stateList (initialPoint-c 0)))
    (hcheck : ∀ k < n, FloquetAffine.check B (C k) (W k) (D k) (X k) (U k)
      (E k) (C (k+1)) (W (k+1)) (D (k+1)))
    (hc : ∀ k < n, c k ∈ stateBox (X k)) (hEl : ∀ k < n, (E k).length = 3)
    (h0 : W 0 = eye) (hW : ∀ k < n, W (k+1) = mm (U k) (W k))
    (hEnd : endBox = va (va (C n) (FloquetAffine.mv (W n) B)) (D n))
    (hCenter : centerEndBox = va (C n) (D n)) (hFinal : W n = finalW)
    (hT : capD ≤ (n:ℝ)*d)
    (hinclude : ∀ u ∈ closedBall (sectionRead initialPoint) ((1:ℝ)/10^10), sectionEmbed u ∈ s)
    (hopen : ∀ u ∈ closedBall (sectionRead initialPoint) ((1:ℝ)/10^10), s ∈ 𝓝 (sectionEmbed u)) :
    ∃ (P : State → State) (u : SectionPlane) (M : RMat3),
      u ∈ closedBall (sectionRead initialPoint) ((1:ℝ)/10^10) ∧
      let x := sectionEmbed u
      let t := crossingTime (P x)
      s ∈ 𝓝 x ∧ 0 < (n:ℝ)*d+t ∧
      (∀ z ∈ s, ∃ β : ℝ → State, β 0 = z ∧ β ((n:ℝ)*d+t) = signedCap (P z) t ∧
        ∀ v ∈ Icc 0 ((n:ℝ)*d+t),
          HasDerivWithinAt β (stateField wall (β v)) (Icc 0 ((n:ℝ)*d+t)) v) ∧
      signedCap (P x) t = x ∧ t ∈ Ioo (-capD) capD ∧
      HasFDerivAt (fun z => signedCap (P z) t) (stateMatrix M) x ∧ MatRel capN (matrixList M) ∧
      stateField wall x ≠ 0 ∧ stateMatrix M (stateField wall x) = stateField wall x ∧
      ∀ {z : ℂ} {w : Fin 3 → ℂ}, (∃ i, w i ≠ 0) →
        (∀ i, (∑ j, (M i j:ℂ) * w j) = z * w i) → z = 1 ∨ ‖z‖ < 1 := by
  obtain ⟨P, hp, hbox, hcenter, hpath⟩ := certified_affine_endpoint B C D X E W U c s cert hd
    hB hC hM0 hd0 hcheck hc hEl h0 hW hEnd hCenter
  have hp' : ∀ x ∈ s, ∃ M : RMat3, HasFDerivAt P (stateMatrix M) x ∧ MatRel finalW (matrixList M) ∧
      stateMatrix M (stateField wall x) = stateField wall (P x) := by
    simpa only [hFinal] using hp
  have hi : initialPoint ∈ s := hinclude (sectionRead initialPoint)
    (mem_closedBall_self (by norm_num))
  obtain ⟨u, hu, M, hcl, ht, hder, hM, hne, hn, he⟩ :=
    section_spectrum hs hp' hbox (hcenter hi) hinclude
  have paths (z : State) (hz : z ∈ s) :
      ∃ β : ℝ → State, β 0 = z ∧ β ((n:ℝ)*d+crossingTime (P (sectionEmbed u))) =
        signedCap (P z) (crossingTime (P (sectionEmbed u))) ∧
        ∀ v ∈ Icc 0 ((n:ℝ)*d+crossingTime (P (sectionEmbed u))),
          HasDerivWithinAt β (stateField wall (β v)) (Icc 0 ((n:ℝ)*d+crossingTime (P (sectionEmbed u)))) v := by
    obtain ⟨α, ha, hb, hα⟩ := hpath z hz
    exact trajectory_to_signed_endpoint hT ht (hbox z hz) α ha hb hα
  exact ⟨P, u, M, hu, hopen u hu, by linarith [ht.1], paths, hcl, ht, hder, hM, hne, hn, he⟩

#print axioms validated_floquet_periodic
end
end FloquetReturnData
end
