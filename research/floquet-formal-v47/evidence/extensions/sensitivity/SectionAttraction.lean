import SectionFloquet

/-! Quantitative convergence of actual section returns to the certified orbit. -/
namespace FloquetReturnData
open FloquetBridge FloquetV45 Set Metric
noncomputable section
open scoped Function

theorem section_attraction {P : State → State} {s : Set State} (hs : Convex ℝ s)
    (hP : ∀ x ∈ s, ∃ M : RMat3, HasFDerivAt P (stateMatrix M) x ∧ MatRel finalW (matrixList M))
    (hbox : ∀ x ∈ s, StateRel endBox (P x))
    (hcenter : StateRel centerEndBox (P initialPoint))
    (hinclude : ∀ u ∈ closedBall (sectionRead initialPoint) ((1:ℝ)/10^10), sectionEmbed u ∈ s) :
    ∃ u ∈ closedBall (sectionRead initialPoint) ((1:ℝ)/10^10),
      returnOnSection P u = u ∧
      (∀ v ∈ closedBall (sectionRead initialPoint) ((1:ℝ)/10^10),
        ∀ n : ℕ, (returnOnSection P)^[n] v ∈ closedBall (sectionRead initialPoint) ((1:ℝ)/10^10) ∧
          ‖(returnOnSection P)^[n] v-u‖ ≤ (1/10:ℝ)^n * ‖v-u‖) := by
  let c := sectionRead initialPoint
  let r : ℝ := 1/10^10
  let f := returnOnSection P
  have hr : 0 ≤ r := by dsimp [r]; norm_num
  have hcc : c ∈ closedBall c r := mem_closedBall_self hr
  have hL (x y : SectionPlane) (hx : x ∈ closedBall c r) (hy : y ∈ closedBall c r) :
      ‖f y-f x‖ ≤ (1/10:ℝ)*‖y-x‖ :=
    section_return_bound hs hP hbox (hinclude x hx) (hinclude y hy)
  have hc : ‖f c-c‖ ≤ (9/10:ℝ)*r := by
    have hctr : sectionEmbed c = initialPoint := rfl
    have hb : StateRel endBox (P initialPoint) := by
      rw [← hctr]
      exact hbox _ (hinclude c hcc)
    have ht := crossingTime_spec hb
    dsimp only [f, returnOnSection]
    rw [hctr]
    exact center_crossing_residual hb hcenter ht.1 ht.2
  have hm : MapsTo f (closedBall c r) (closedBall c r) := by
    intro x hx
    apply mem_closedBall.mpr
    rw [dist_eq_norm]
    calc
      ‖f x-c‖ = ‖(f x-f c)+(f c-c)‖ := by congr 1; abel
      _ ≤ ‖f x-f c‖ + ‖f c-c‖ := norm_add_le _ _
      _ ≤ (1/10:ℝ)*r + (9/10:ℝ)*r := add_le_add
        ((hL c x hcc hx).trans (mul_le_mul_of_nonneg_left
          (by simpa only [mem_closedBall, dist_eq_norm] using hx) (by norm_num))) hc
      _ = r := by ring
  obtain ⟨u, hu, huc⟩ := section_fixed_point hs hP hbox hcenter hinclude
  have huf : f u = u := by
    change sectionRead (signedCap (P (sectionEmbed u)) (crossingTime (P (sectionEmbed u)))) = u
    rw [huc]
    rfl
  refine ⟨u, hu, huf, ?_⟩
  intro v hv n
  change f^[n] v ∈ closedBall c r ∧ ‖f^[n] v-u‖ ≤ (1/10:ℝ)^n * ‖v-u‖
  induction n with
  | zero => exact ⟨hv, by simp⟩
  | succ n ih =>
    rw [Function.iterate_succ_apply']
    refine ⟨hm ih.1, ?_⟩
    calc
      ‖f (f^[n] v)-u‖ = ‖f (f^[n] v)-f u‖ := by rw [huf]
      _ ≤ (1/10:ℝ)*‖f^[n] v-u‖ := hL u _ hu ih.1
      _ ≤ (1/10:ℝ)*((1/10:ℝ)^n * ‖v-u‖) := mul_le_mul_of_nonneg_left ih.2 (by norm_num)
      _ = (1/10:ℝ)^(n+1) * ‖v-u‖ := by rw [pow_succ]; ring

#print axioms section_attraction
end
end FloquetReturnData
