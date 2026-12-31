import ReturnTime
import SectionClosure
import SignedCapDerivative

/-! A local return derivative for the canonical signed cap. The implicit time
is constructed in ambient state space, so the preceding endpoint map needs
only a derivative at the point. Joint C¹ regularity of the cap remains an
explicit analytical premise. -/
namespace FloquetBridge
open FloquetReturnData Set Filter
open scoped Topology
noncomputable section
set_option maxHeartbeats 400000

private theorem sectionEmbed_hasFDerivAt (u : SectionPlane) :
    HasFDerivAt sectionEmbed sectionLift u := by
  have he : sectionEmbed = fun v => sectionLift v + (0, 1, 0) := by
    funext v
    change (v.1, 1, v.2) = (v.1 + 0, 0 + 1, v.2 + 0)
    simp
  rw [he]
  exact sectionLift.hasFDerivAt.add_const _

private theorem exists_state_return_time (g : State × ℝ → ℝ) {x : State} {t : ℝ}
    (hg : ContDiffAt ℝ 1 g (x,t)) (hv : fderiv ℝ g (x,t) (0,1) ≠ 0) :
    ∃ τ : State → ℝ, τ x = t ∧ DifferentiableAt ℝ τ x ∧
      ∀ᶠ y in 𝓝 x, g (y,τ y) = g (x,t) := by
  have hi : (fderiv ℝ g (x,t) ∘L ContinuousLinearMap.inr ℝ State ℝ).IsInvertible := by
    apply real_map_invertible
    exact hv
  let τ := hg.implicitFunction (by norm_num) hi
  exact ⟨τ, hg.implicitFunction_apply_self (by norm_num) hi,
    (hg.hasStrictFDerivAt_implicitFunction (by norm_num) hi).hasFDerivAt.differentiableAt,
    hg.eventually_apply_implicitFunction (by norm_num) hi⟩

theorem returnOnSection_hasFDerivAt_of_cap (P : State → State) {u : SectionPlane} {t : ℝ}
    {M A : State →L[ℝ] State}
    (hP : HasFDerivAt P M (sectionEmbed u))
    (hy : StateRel endBox (P (sectionEmbed u)))
    (ht : t ∈ Ioo (-capD) capD)
    (hs : sectionCoord (signedCap (P (sectionEmbed u)) t) = 1)
    (hv : sectionCoord (stateField wall (signedCap (P (sectionEmbed u)) t)) ≠ 0)
    (hC : ContDiffAt ℝ 1 (fun p : State × ℝ => signedCap p.1 p.2) (P (sectionEmbed u),t))
    (hA : HasFDerivAt (fun z => signedCap z t) A (P (sectionEmbed u)))
    (hbox : ∀ᶠ v in 𝓝 u, StateRel endBox (P (sectionEmbed v))) :
    HasFDerivAt (returnOnSection P)
      ((alongProjection (stateField wall (signedCap (P (sectionEmbed u)) t))).comp
        ((A.comp M).comp sectionLift)) u := by
  let y := P (sectionEmbed u)
  let K := fderiv ℝ (fun p : State × ℝ => signedCap p.1 p.2) (y,t)
  have hk : HasFDerivAt (fun p : State × ℝ => signedCap p.1 p.2) K (y,t) :=
    (hC.differentiableAt (by norm_num)).hasFDerivAt
  have hkt' : HasDerivAt (signedCap y) (K (0,1)) t := by
    have hp : HasDerivAt (fun s : ℝ => (y,s)) (0,1) t :=
      (hasDerivAt_const t y).prodMk (hasDerivAt_id t)
    exact hk.comp_hasDerivAt t hp
  have hkt : K (0,1) = stateField wall (signedCap y t) :=
    hkt'.unique ((signedCap_spec hy).2.2 t ⟨ht.1.le, ht.2.le⟩)
  have hsp : HasFDerivAt (fun z : State => (z,t))
      ((ContinuousLinearMap.id ℝ State).prod (0 : State →L[ℝ] ℝ)) y :=
    (hasFDerivAt_id y).prodMk (hasFDerivAt_const t y)
  have hKsp := hk.comp y hsp
  have hkz (w : State) : K (w,0) = A w := DFunLike.congr_fun (hKsp.unique hA) w
  let g : State × ℝ → ℝ := fun p => sectionCoord (signedCap p.1 p.2)
  have hg : ContDiffAt ℝ 1 g (y,t) := sectionCoord.contDiff.contDiffAt.comp (y,t) hC
  have hdg : HasFDerivAt g (sectionCoord.comp K) (y,t) :=
    sectionCoord.hasFDerivAt.comp (y,t) hk
  have hv' : fderiv ℝ g (y,t) (0,1) ≠ 0 := by
    rw [hdg.fderiv]
    change sectionCoord (K (0,1)) ≠ 0
    rw [hkt]
    exact hv
  obtain ⟨ρ, hρ, hdρ, heρ⟩ := exists_state_return_time g hg hv'
  have hbase : g (y,t) = 1 := hs
  have htime : ∀ᶠ z in 𝓝 y, ρ z ∈ Ioo (-capD) capD := by
    have h : ∀ᶠ s in 𝓝 (ρ y), s ∈ Ioo (-capD) capD := by
      rw [hρ]
      exact isOpen_Ioo.mem_nhds ht
    exact hdρ.continuousAt.eventually h
  have hemb : HasFDerivAt (fun v : SectionPlane => P (sectionEmbed v))
      (M.comp sectionLift) u := hP.comp u (sectionEmbed_hasFDerivAt u)
  have hc' : ContinuousAt (fun v : SectionPlane => P (sectionEmbed v)) u := hemb.continuousAt
  let τ : SectionPlane → ℝ := fun v => ρ (P (sectionEmbed v))
  have hτ : τ u = t := hρ
  have hτd : DifferentiableAt ℝ τ u := hdρ.comp u hemb.differentiableAt
  have hτsec : ∀ᶠ v in 𝓝 u, sectionCoord (signedCap (P (sectionEmbed v)) (τ v)) = 1 :=
    (hc'.eventually heρ).mono fun v hv => hv.trans hbase
  have heq : τ =ᶠ[𝓝 u] (fun v => crossingTime (P (sectionEmbed v))) := by
    filter_upwards [hbox, hc'.eventually htime, hτsec] with v hb ht' hs'
    exact (signed_crossing hb).unique ⟨ht', hs'⟩ (crossingTime_spec hb)
  let H : ℝ × SectionPlane → State := fun p => signedCap (P (sectionEmbed p.2)) p.1
  let D : (ℝ × SectionPlane) →L[ℝ] (State × ℝ) :=
    ((M.comp sectionLift).comp (ContinuousLinearMap.snd ℝ ℝ SectionPlane)).prod
      (ContinuousLinearMap.fst ℝ ℝ SectionPlane)
  let L := K.comp D
  have hsnd : HasFDerivAt (fun p : ℝ × SectionPlane => p.2)
      (ContinuousLinearMap.snd ℝ ℝ SectionPlane) (t,u) := hasFDerivAt_snd
  have hfst : HasFDerivAt (fun p : ℝ × SectionPlane => p.1)
      (ContinuousLinearMap.fst ℝ ℝ SectionPlane) (t,u) := hasFDerivAt_fst
  have hp' : HasFDerivAt (fun p : ℝ × SectionPlane => P (sectionEmbed p.2))
      ((M.comp sectionLift).comp (ContinuousLinearMap.snd ℝ ℝ SectionPlane)) (t,u) :=
    hemb.comp (f := fun p : ℝ × SectionPlane => p.2) (t,u) hsnd
  have hp : HasFDerivAt (fun p : ℝ × SectionPlane => (P (sectionEmbed p.2),p.1)) D (t,u) :=
    hp'.prodMk hfst
  have hH : HasFDerivAt H L (τ u,u) := by
    rw [hτ]
    exact hk.comp (t,u) hp
  have hLt : L (1,0) = stateField wall (signedCap y t) := by
    change K (M (sectionLift 0),1) = _
    simpa only [map_zero] using hkt
  have hLz : ∀ w, L (0,w) = (A.comp M) (sectionLift w) := by
    intro w
    change K (M (sectionLift w),0) = A (M (sectionLift w))
    exact hkz _
  have hder := section_projection_derivative H τ hH hτd.hasFDerivAt hLt hLz hv hτsec
  have hevent : returnOnSection P =ᶠ[𝓝 u] (fun v => sectionRead (H (τ v,v))) := by
    filter_upwards [heq] with v hv
    change sectionRead (signedCap (P (sectionEmbed v)) (crossingTime (P (sectionEmbed v)))) = _
    rw [← hv]
  exact hder.congr_of_eventuallyEq hevent

/-! The spatial derivative and its interval enclosure come from the checked
signed-cap theorem. The only extra regularity premise is joint C¹ of the cap. -/
theorem returnOnSection_certified_cap (P : State → State) {u : SectionPlane}
    {M : State →L[ℝ] State}
    (hP : HasFDerivAt P M (sectionEmbed u))
    (hy : StateRel endBox (P (sectionEmbed u)))
    (hbox : ∀ᶠ v in 𝓝 u, StateRel endBox (P (sectionEmbed v)))
    (hC : ContDiffAt ℝ 1 (fun p : State × ℝ => signedCap p.1 p.2)
      (P (sectionEmbed u), crossingTime (P (sectionEmbed u)))) :
    ∃ A : RMat3, MatRel (remainderMatrix capE) (matrixList A) ∧
      HasFDerivAt (returnOnSection P)
        ((alongProjection (stateField wall
          (signedCap (P (sectionEmbed u)) (crossingTime (P (sectionEmbed u)))))).comp
          (((stateMatrix A).comp M).comp sectionLift)) u := by
  let t := crossingTime (P (sectionEmbed u))
  have ht : t ∈ Ioo (-capD) capD := (crossingTime_spec hy).1
  have hs : sectionCoord (signedCap (P (sectionEmbed u)) t) = 1 := (crossingTime_spec hy).2
  have hv : sectionCoord (stateField wall (signedCap (P (sectionEmbed u)) t)) ≠ 0 := by
    change (stateField wall (signedCap (P (sectionEmbed u)) t)).2.1 ≠ 0
    have h := cap_speed ((signedCap_spec hy).2.1 t)
    linarith
  by_cases h : 0 ≤ t
  · obtain ⟨A, ha, hA, _⟩ := signed_cap_spatial_derivative hy (σ := 1) (t := t) (Or.inl rfl) h ht.2
    have ha' : HasFDerivAt (fun z => signedCap z t) (stateMatrix A) (P (sectionEmbed u)) := by
      simpa only [one_mul] using ha
    exact ⟨A, hA, returnOnSection_hasFDerivAt_of_cap P hP hy ht hs hv hC ha' hbox⟩
  · have hn : 0 ≤ -t := by linarith
    have hn' : -t < capD := by linarith [ht.1]
    obtain ⟨A, ha, hA, _⟩ := signed_cap_spatial_derivative hy (σ := -1) (t := -t)
      (Or.inr rfl) hn hn'
    have he : (-1:ℝ)*(-t) = t := by ring
    rw [he] at ha
    exact ⟨A, hA, returnOnSection_hasFDerivAt_of_cap P hP hy ht hs hv hC ha hbox⟩

#print axioms returnOnSection_hasFDerivAt_of_cap
#print axioms returnOnSection_certified_cap
end
end FloquetBridge
