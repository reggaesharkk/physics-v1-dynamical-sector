import ReturnInterior55

/-! Iteration of the validated section map on its invariant disk. -/
namespace FloquetReturnData
open FloquetBridge FloquetV45 Set Metric Filter Function
open scoped Topology NNReal
noncomputable section
set_option maxHeartbeats 3000000
set_option linter.style.haveILetI false

theorem section_return_attracts {P : State → State} {s : Set State} (hs : Convex ℝ s)
    (hP : ∀ x ∈ s, ∃ M : RMat3, HasFDerivAt P (stateMatrix M) x ∧
      MatRel finalW (matrixList M))
    (hbox : ∀ x ∈ s, StateRel endBox (P x))
    (hcenter : StateRel centerEndBox (P initialPoint))
    (hinclude : ∀ u ∈ closedBall (sectionRead initialPoint) ((1:ℝ)/10^10),
      sectionEmbed u ∈ s) :
    ∃ u ∈ closedBall (sectionRead initialPoint) ((1:ℝ)/10^10),
      signedCap (P (sectionEmbed u)) (crossingTime (P (sectionEmbed u))) = sectionEmbed u ∧
      ∀ v ∈ closedBall (sectionRead initialPoint) ((1:ℝ)/10^10),
        Tendsto (fun n : ℕ => ((returnOnSection P)^[n]) v) atTop (𝓝 u) := by
  let c := sectionRead initialPoint
  let r : ℝ := 1/10^10
  let f := returnOnSection P
  let D := closedBall c r
  have hc : c ∈ D := mem_closedBall_self (by dsimp [r]; positivity)
  have hctr : sectionEmbed c = initialPoint := rfl
  have hL (x y : SectionPlane) (hx : x ∈ D) (hy : y ∈ D) :
      ‖f y-f x‖ ≤ (1/10:ℝ)*‖y-x‖ :=
    section_return_bound hs hP hbox (hinclude x hx) (hinclude y hy)
  have hres : ‖f c-c‖ ≤ (1/2:ℝ)*r := by
    have hb : StateRel endBox (P initialPoint) := by
      rw [← hctr]
      exact hbox _ (hinclude c hc)
    have ht := crossingTime_spec hb
    dsimp only [f, returnOnSection]
    rw [hctr]
    exact center_crossing_residual_half hb hcenter ht.1 ht.2
  have hm : MapsTo f D D := by
    intro x hx
    apply mem_closedBall.mpr
    rw [dist_eq_norm]
    calc
      ‖f x-c‖ = ‖(f x-f c)+(f c-c)‖ := by congr 1; abel
      _ ≤ ‖f x-f c‖ + ‖f c-c‖ := norm_add_le _ _
      _ ≤ (1/10:ℝ)*r + (1/2:ℝ)*r := add_le_add
        ((hL c x hc hx).trans (mul_le_mul_of_nonneg_left
          (by simpa only [D, mem_closedBall, dist_eq_norm] using hx) (by norm_num))) hres
      _ ≤ r := by dsimp [r]; norm_num
  let q : ℝ≥0 := 1/10
  let g := hm.restrict f _ _
  letI : Nonempty D := ⟨⟨c, hc⟩⟩
  have hLip : LipschitzWith q g := by
    apply LipschitzWith.of_dist_le_mul
    intro x y
    change dist (f (x:SectionPlane)) (f (y:SectionPlane)) ≤ (q:ℝ)*dist (x:SectionPlane) (y:SectionPlane)
    simpa only [dist_eq_norm, q, NNReal.coe_div, NNReal.coe_one, NNReal.coe_ofNat] using
      hL (y:SectionPlane) (x:SectionPlane) y.2 x.2
  have hcon : ContractingWith q g := ⟨by dsimp [q]; norm_num, hLip⟩
  obtain ⟨u, hu, hfix⟩ := section_fixed_point hs hP hbox hcenter hinclude
  have hfu : f u = u := by
    change sectionRead (signedCap (P (sectionEmbed u))
      (crossingTime (P (sectionEmbed u)))) = u
    rw [hfix]
    rfl
  have hgu : IsFixedPt g (⟨u, hu⟩ : D) := Subtype.ext hfu
  refine ⟨u, hu, hfix, ?_⟩
  intro v hv
  have ht := hcon.tendsto_iterate_fixedPoint (⟨v, hv⟩ : D)
  rw [← hcon.fixedPoint_unique hgu] at ht
  have he (n : ℕ) : (((g^[n]) (⟨v, hv⟩ : D) : D) : SectionPlane) = (f^[n]) v := by
    induction n with
    | zero => rfl
    | succ n ih =>
      simp only [Function.iterate_succ_apply']
      change f (((g^[n]) (⟨v, hv⟩ : D) : D) : SectionPlane) = f ((f^[n]) v)
      rw [ih]
  simpa only [Function.comp_def, he] using
    (continuous_subtype_val.tendsto (⟨u, hu⟩ : D)).comp ht

#print axioms section_return_attracts
end
end FloquetReturnData
