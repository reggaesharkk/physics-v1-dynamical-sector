module
public import ReturnFloquet72
public import SectionSimplicity

@[expose] public section


/-! The certified fixed point is interior to the section disk. This permits
    differentiating the actual crossing map at that same fixed point. -/
namespace FloquetReturnData
open FloquetBridge FloquetV45 Set Metric Filter
open scoped Topology
noncomputable section
set_option maxHeartbeats 2000000

private theorem contraction_interior (a r : ℝ) (hr : 0 < r)
    (h : a ≤ (1/10:ℝ)*a + (1/2:ℝ)*r) : a < r := by
  linarith only [h, hr]

theorem center_crossing_residual_half {y : State} (hy : StateRel endBox y)
    (hc : StateRel centerEndBox y) {t : ℝ} (ht : t ∈ Ioo (-capD) capD)
    (he : (signedCap y t).2.1 = 1) :
    ‖sectionRead (signedCap y t)-sectionRead initialPoint‖ ≤
      (1/2:ℝ)*(1/10^10) := by
  obtain ⟨h0, h1⟩ := center_end_distance hc
  calc
    _ = ‖sectionRead (signedCap y t-initialPoint)‖ := by rw [map_sub]
    _ ≤ ‖signedCap y t-initialPoint‖ := sectionRead_bound _
    _ = ‖(signedCap y t-y)+(y-initialPoint)‖ := by congr 1; abel
    _ ≤ ‖signedCap y t-y‖ + ‖y-initialPoint‖ := norm_add_le _ _
    _ ≤ _ := by linarith [signed_crossing_displacement hy ht he]

theorem section_fixed_point_interior {P : State → State} {s : Set State}
    (hs : Convex ℝ s)
    (hP : ∀ x ∈ s, ∃ M : RMat3, HasFDerivAt P (stateMatrix M) x ∧
      MatRel finalW (matrixList M))
    (hbox : ∀ x ∈ s, StateRel endBox (P x))
    (hcenter : StateRel centerEndBox (P initialPoint))
    (hinclude : ∀ u ∈ closedBall (sectionRead initialPoint) ((1:ℝ)/10^10),
      sectionEmbed u ∈ s) :
    ∃ u ∈ closedBall (sectionRead initialPoint) ((1:ℝ)/10^10),
      signedCap (P (sectionEmbed u)) (crossingTime (P (sectionEmbed u))) = sectionEmbed u ∧
      ∀ᶠ v in 𝓝 u, StateRel endBox (P (sectionEmbed v)) := by
  obtain ⟨u, hu, hfix⟩ := section_fixed_point hs hP hbox hcenter hinclude
  let c := sectionRead initialPoint
  let r : ℝ := 1/10^10
  have hc : c ∈ closedBall c r := mem_closedBall_self (by dsimp [r]; positivity)
  have hctr : sectionEmbed c = initialPoint := rfl
  have hi : initialPoint ∈ s := hctr ▸ hinclude c hc
  have hy := hbox initialPoint hi
  have ht := crossingTime_spec hy
  have hres : ‖returnOnSection P c-c‖ ≤ (1/2:ℝ)*r := by
    change ‖sectionRead (signedCap (P (sectionEmbed c))
      (crossingTime (P (sectionEmbed c))))-c‖ ≤ _
    rw [hctr]
    exact center_crossing_residual_half hy hcenter ht.1 ht.2
  have hf : returnOnSection P u = u := by
    change sectionRead (signedCap (P (sectionEmbed u))
      (crossingTime (P (sectionEmbed u)))) = u
    rw [hfix]
    rfl
  have hl : ‖returnOnSection P u-returnOnSection P c‖ ≤ (1/10:ℝ)*‖u-c‖ :=
    section_return_bound hs hP hbox (hinclude c hc) (hinclude u hu)
  have hd : ‖u-c‖ ≤ (1/10:ℝ)*‖u-c‖ + (1/2:ℝ)*r := by
    calc
      _ = ‖(returnOnSection P u-returnOnSection P c)+(returnOnSection P c-c)‖ := by
        rw [hf]
        congr 1
        abel
      _ ≤ _ := (norm_add_le _ _).trans (add_le_add hl hres)
  have hlt : ‖u-c‖ < r := by
    have hr : 0 < r := by dsimp [r]; positivity
    exact contraction_interior _ _ hr hd
  have hu' : u ∈ ball c r := mem_ball.mpr (by simpa only [dist_eq_norm] using hlt)
  have hn : ∀ᶠ v in 𝓝 u, v ∈ closedBall c r := by
    filter_upwards [isOpen_ball.mem_nhds hu'] with v hv
    exact ball_subset_closedBall hv
  exact ⟨u, hu, hfix, hn.mono fun v hv => hbox _ (hinclude v hv)⟩

theorem returnOnSection_fixed_derivative (P : State → State) {u : SectionPlane}
    {W M : RMat3} (hP : HasFDerivAt P (stateMatrix W) (sectionEmbed u))
    (hy : StateRel endBox (P (sectionEmbed u)))
    (hbox : ∀ᶠ v in 𝓝 u, StateRel endBox (P (sectionEmbed v)))
    (hM : HasFDerivAt (fun z => signedCap (P z) (crossingTime (P (sectionEmbed u))))
      (stateMatrix M) (sectionEmbed u)) :
    HasFDerivAt (returnOnSection P)
      ((alongProjection (stateField wall
        (signedCap (P (sectionEmbed u)) (crossingTime (P (sectionEmbed u)))))).comp
          ((stateMatrix M).comp sectionLift)) u := by
  let x := sectionEmbed u
  let t := crossingTime (P x)
  let V := stateField wall (signedCap (P x) t)
  have ht : t ∈ Ioo (-capD) capD := (crossingTime_spec hy).1
  have hv : V.2.1 ≠ 0 := by
    have hh := cap_speed ((signedCap_spec hy).2.1 t)
    change (stateField wall (signedCap (P x) t)).2.1 ≠ 0
    linarith
  obtain ⟨N, hN, _⟩ := signedCap_joint_hasFDerivAt hy ht
  have hp0 : HasFDerivAt (fun z : State => (z,t))
      ((ContinuousLinearMap.id ℝ State).prod (0 : State →L[ℝ] ℝ)) (P x) :=
    (hasFDerivAt_id _).prodMk (hasFDerivAt_const t _)
  have hn0 : HasFDerivAt (fun z => signedCap z t) (stateMatrix N) (P x) := by
    have hd := hN.comp (P x) hp0
    have he : (((stateMatrix N).coprod
        (ContinuousLinearMap.toSpanSingleton ℝ (stateField wall (signedCap (P x) t)))).comp
        ((ContinuousLinearMap.id ℝ State).prod (0 : State →L[ℝ] ℝ))) = stateMatrix N := by
      apply ContinuousLinearMap.ext
      intro z
      simp
    rw [he] at hd
    exact hd
  have hNM : (stateMatrix N).comp (stateMatrix W) = stateMatrix M :=
    (hn0.comp x hP).unique hM
  let H : ℝ × SectionPlane → State := fun p => signedCap (P (sectionEmbed p.2)) p.1
  let K := (stateMatrix N).coprod (ContinuousLinearMap.toSpanSingleton ℝ V)
  let D : (ℝ × SectionPlane) →L[ℝ] (State × ℝ) :=
    (((stateMatrix W).comp sectionLift).comp (ContinuousLinearMap.snd ℝ ℝ SectionPlane)).prod
      (ContinuousLinearMap.fst ℝ ℝ SectionPlane)
  let L := K.comp D
  have hemb : HasFDerivAt sectionEmbed sectionLift u := by
    have he : sectionEmbed = fun v => sectionLift v + (0, 1, 0) := by
      funext v
      change (v.1, 1, v.2) = (v.1 + 0, 0 + 1, v.2 + 0)
      simp
    rw [he]
    exact sectionLift.hasFDerivAt.add_const _
  have hsnd : HasFDerivAt (fun p : ℝ × SectionPlane => p.2)
      (ContinuousLinearMap.snd ℝ ℝ SectionPlane) (t,u) := hasFDerivAt_snd
  have hfst : HasFDerivAt (fun p : ℝ × SectionPlane => p.1)
      (ContinuousLinearMap.fst ℝ ℝ SectionPlane) (t,u) := hasFDerivAt_fst
  have hp' : HasFDerivAt (fun p : ℝ × SectionPlane => P (sectionEmbed p.2))
      (((stateMatrix W).comp sectionLift).comp (ContinuousLinearMap.snd ℝ ℝ SectionPlane))
      (t,u) := (hP.comp u hemb).comp (f := fun p : ℝ × SectionPlane => p.2) (t,u) hsnd
  have hp : HasFDerivAt (fun p : ℝ × SectionPlane => (P (sectionEmbed p.2),p.1))
      D (t,u) := hp'.prodMk hfst
  have hH : HasFDerivAt H L (t,u) :=
    hN.comp (f := fun p : ℝ × SectionPlane => (P (sectionEmbed p.2),p.1)) (t,u) hp
  have hLt : L (1,0) = V := by
    change stateMatrix N (stateMatrix W (sectionLift 0)) + (1:ℝ) • V = V
    simp
  have hLz : ∀ w, L (0,w) = stateMatrix M (sectionLift w) := by
    intro w
    change stateMatrix N (stateMatrix W (sectionLift w)) + (0:ℝ) • V = _
    simpa only [zero_smul, add_zero, ContinuousLinearMap.comp_apply] using
      DFunLike.congr_fun hNM (sectionLift w)
  let τ := fun v => crossingTime (P (sectionEmbed v))
  have hτ : HasFDerivAt τ (fderiv ℝ τ u) u :=
    (crossingTime_hasFDerivAt P hP hy hbox).hasFDerivAt
  have hsec : ∀ᶠ v in 𝓝 u, sectionCoord (H (τ v,v)) = 1 := by
    filter_upwards [hbox] with v hv'
    exact (crossingTime_spec hv').2
  exact section_projection_derivative H τ hH hτ hLt hLz hv hsec

theorem section_floquet_return_simple {P : State → State} {s : Set State}
    (hs : Convex ℝ s)
    (hP : ∀ x ∈ s, ∃ M : RMat3, HasFDerivAt P (stateMatrix M) x ∧
      MatRel finalW (matrixList M) ∧
      stateMatrix M (stateField wall x) = stateField wall (P x))
    (hbox : ∀ x ∈ s, StateRel endBox (P x))
    (hcenter : StateRel centerEndBox (P initialPoint))
    (hinclude : ∀ u ∈ closedBall (sectionRead initialPoint) ((1:ℝ)/10^10),
      sectionEmbed u ∈ s) :
    ∃ u ∈ closedBall (sectionRead initialPoint) ((1:ℝ)/10^10), ∃ M : RMat3,
      let x := sectionEmbed u
      let t := crossingTime (P x)
      signedCap (P x) t = x ∧ t ∈ Ioo (-capD) capD ∧
      HasFDerivAt (fun z => signedCap (P z) t) (stateMatrix M) x ∧ MatRel capN (matrixList M) ∧
      stateField wall x ≠ 0 ∧ stateMatrix M (stateField wall x) = stateField wall x ∧
      (∀ {z : ℂ} {w : Fin 3 → ℂ}, (∃ i, w i ≠ 0) →
        (∀ i, (∑ j, (M i j:ℂ) * w j) = z * w i) → z = 1 ∨ ‖z‖ < 1) ∧
      (∀ {z : ℂ} {w : Fin 3 → ℂ},
        (∀ i, (∑ j, (M i j:ℂ) * w j) = w i + z*(stateVec (stateField wall x) i : ℂ)) →
        z = 0 ∧ ∃ q : ℂ, ∀ i, w i = q*(stateVec (stateField wall x) i : ℂ)) ∧
      HasFDerivAt (returnOnSection P)
        ((alongProjection (stateField wall x)).comp ((stateMatrix M).comp sectionLift)) u ∧
      ‖(alongProjection (stateField wall x)).comp ((stateMatrix M).comp sectionLift)‖ ≤
        (1:ℝ)/10 := by
  have hp' : ∀ x ∈ s, ∃ M : RMat3, HasFDerivAt P (stateMatrix M) x ∧
      MatRel finalW (matrixList M) :=
    fun x hx => let ⟨M, hd, hm, _⟩ := hP x hx; ⟨M, hd, hm⟩
  obtain ⟨u, hu, hfix, hloc⟩ := section_fixed_point_interior hs hp' hbox hcenter hinclude
  have hx := hinclude u hu
  have hy := hbox _ hx
  have ht := crossingTime_spec hy
  obtain ⟨W, hW, hWI, hT⟩ := hP _ hx
  obtain ⟨M, hd, hM, hn, hv, he⟩ := signed_wall_spectrum_time ht.1 hy rfl hfix hW hWI hT
  have hxT : sectionEmbed u ∈ stateBox capTube := by
    rw [← hfix]
    exact (signedCap_spec hy).2.1 _
  have hV : VecRel capG (stateList (stateField wall (sectionEmbed u))) :=
    cap_field_vec_rel (stateRel_of_box hxT)
  have hT' : ∀ i, (∑ j, M i j * stateVec (stateField wall (sectionEmbed u)) j) =
      stateVec (stateField wall (sectionEmbed u)) i := by
    have hh := congrArg stateVec hv
    intro i
    simpa only [stateMatrix_action, stateVec_vecState, jacMap_apply] using congrFun hh i
  have hd' := returnOnSection_fixed_derivative P hW hy hloc hd
  have hd'' : HasFDerivAt (returnOnSection P)
      ((alongProjection (stateField wall (sectionEmbed u))).comp
        ((stateMatrix M).comp sectionLift)) u := by
    simpa only [hfix] using hd'
  have hn' := projected_matrix_norm hM hxT
  exact ⟨u, hu, M, hfix, ht.1, hd, hM, hn, hv, he,
    (fun hw => certified_neutral_chain hM hV cap_transverse_check hT' hw), hd'', hn'⟩

#print axioms center_crossing_residual_half
#print axioms section_fixed_point_interior
#print axioms returnOnSection_fixed_derivative
#print axioms section_floquet_return_simple
end
end FloquetReturnData
end
