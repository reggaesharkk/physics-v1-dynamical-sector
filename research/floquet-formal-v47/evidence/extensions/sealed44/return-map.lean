module
public import ReturnTime
public import SectionClosure

public section
namespace FloquetBridge
open FloquetV45 FloquetReturnData Set Filter
open scoped Topology
noncomputable section

/-! The implicit crossing agrees locally with the signed crossing used by the
validated return map. Joint C¹ regularity is an explicit analytical premise. -/
theorem returnOnSection_hasFDerivAt (P : State → State) (H : (ℝ × SectionPlane) → State)
    {u : SectionPlane} {t : ℝ} {L : (ℝ × SectionPlane) →L[ℝ] State}
    {M : State →L[ℝ] State}
    (hC : ContDiffAt ℝ 1 H (t,u)) (hH : HasFDerivAt H L (t,u))
    (ht : L (1,0) = stateField wall (H (t,u)))
    (hz : ∀ w, L (0,w) = M (sectionLift w))
    (hv : (stateField wall (H (t,u))).2.1 ≠ 0)
    (hs : sectionCoord (H (t,u)) = 1) (htcap : t ∈ Ioo (-capD) capD)
    (hbox : ∀ᶠ v in 𝓝 u, StateRel endBox (P (sectionEmbed v)))
    (heq : ∀ᶠ p in 𝓝 (t,u), H p = signedCap (P (sectionEmbed p.2)) p.1) :
    HasFDerivAt (returnOnSection P)
      ((alongProjection (stateField wall (H (t,u)))).comp (M.comp sectionLift)) u := by
  obtain ⟨τ, hτ, hd, hsec, hder⟩ := exists_section_return H hC hH ht hz hv
  have hc : ContinuousAt (fun v => (τ v,v)) u := hd.continuousAt.prodMk continuousAt_id
  have heq' : ∀ᶠ v in 𝓝 u, H (τ v,v) = signedCap (P (sectionEmbed v)) (τ v) := by
    have heq₁ : ∀ᶠ p in 𝓝 (τ u,u), H p = signedCap (P (sectionEmbed p.2)) p.1 := by
      simpa only [hτ] using heq
    exact hc.eventually heq₁
  have ht' : ∀ᶠ v in 𝓝 u, τ v ∈ Ioo (-capD) capD := by
    have h : ∀ᶠ s in 𝓝 (τ u), s ∈ Ioo (-capD) capD := by
      rw [hτ]
      exact isOpen_Ioo.mem_nhds htcap
    exact hd.continuousAt.eventually h
  have hevent : returnOnSection P =ᶠ[𝓝 u] (fun v => sectionRead (H (τ v,v))) := by
    filter_upwards [hbox, heq', ht', hsec] with v hb he hv' hs'
    rw [hs] at hs'
    have hc' : (signedCap (P (sectionEmbed v)) (τ v)).2.1 = 1 := by
      rw [he] at hs'
      exact hs'
    have ht'' : τ v = crossingTime (P (sectionEmbed v)) :=
      (signed_crossing hb).unique ⟨hv', hc'⟩ (crossingTime_spec hb)
    unfold returnOnSection
    rw [← ht'', ← he]
  exact hder.congr_of_eventuallyEq hevent

#print axioms returnOnSection_hasFDerivAt
end
end FloquetBridge
end
