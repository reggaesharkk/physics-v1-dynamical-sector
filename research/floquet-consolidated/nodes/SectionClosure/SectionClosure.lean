module
public import CenterReturn
public import Mathlib.Topology.MetricSpace.Contracting

@[expose] public section


/-! The actual signed crossing on the section and its fixed point. -/
namespace FloquetReturnData
open FloquetBridge FloquetV45 Set Metric
open scoped NNReal Topology
noncomputable section

def crossingTime (y : State) : ℝ := by
  classical
  exact if hy : StateRel endBox y then (signed_crossing hy).choose else 0

theorem crossingTime_spec {y : State} (hy : StateRel endBox y) :
    crossingTime y ∈ Ioo (-capD) capD ∧ (signedCap y (crossingTime y)).2.1 = 1 := by
  classical
  simpa only [crossingTime, dif_pos hy] using (signed_crossing hy).choose_spec.1

def sectionEmbed (u : SectionPlane) : State := (u.1, 1, u.2)

theorem sectionEmbed_distance (u v : SectionPlane) :
    ‖sectionEmbed v - sectionEmbed u‖ = ‖v-u‖ := by
  change max |v.1-u.1| (max |(1:ℝ)-1| |v.2-u.2|) = max |v.1-u.1| |v.2-u.2|
  simp

def returnOnSection (P : State → State) (u : SectionPlane) : SectionPlane :=
  sectionRead (signedCap (P (sectionEmbed u)) (crossingTime (P (sectionEmbed u))))

theorem section_return_bound {P : State → State} {s : Set State} (hs : Convex ℝ s)
    (hP : ∀ x ∈ s, ∃ M : RMat3, HasFDerivAt P (stateMatrix M) x ∧ MatRel finalW (matrixList M))
    (hbox : ∀ x ∈ s, StateRel endBox (P x)) {u v : SectionPlane}
    (hu : sectionEmbed u ∈ s) (hv : sectionEmbed v ∈ s) :
    ‖returnOnSection P v - returnOnSection P u‖ ≤ (1/10:ℝ)*‖v-u‖ := by
  have htu := crossingTime_spec (hbox _ hu)
  have htv := crossingTime_spec (hbox _ hv)
  have hh := certified_return_lipschitz hs hP hbox hu hv (show (sectionEmbed u).2.1 =
    (sectionEmbed v).2.1 from rfl) htu.1 htv.1 htu.2 htv.2
  simpa only [map_sub, sectionEmbed_distance, returnOnSection] using hh

theorem section_fixed_point {P : State → State} {s : Set State} (hs : Convex ℝ s)
    (hP : ∀ x ∈ s, ∃ M : RMat3, HasFDerivAt P (stateMatrix M) x ∧ MatRel finalW (matrixList M))
    (hbox : ∀ x ∈ s, StateRel endBox (P x))
    (hcenter : StateRel centerEndBox (P initialPoint))
    (hinclude : ∀ u ∈ closedBall (sectionRead initialPoint) ((1:ℝ)/10^10), sectionEmbed u ∈ s) :
    ∃ u ∈ closedBall (sectionRead initialPoint) ((1:ℝ)/10^10),
      signedCap (P (sectionEmbed u)) (crossingTime (P (sectionEmbed u))) = sectionEmbed u := by
  let c := sectionRead initialPoint
  let r : ℝ := 1/10^10
  let f := returnOnSection P
  have hr : 0 ≤ r := by dsimp [r]; norm_num
  have hcc : c ∈ closedBall c r := mem_closedBall_self hr
  have hctr : sectionEmbed c = initialPoint := rfl
  have hL (x y : SectionPlane) (hx : x ∈ closedBall c r) (hy : y ∈ closedBall c r) :
      ‖f y-f x‖ ≤ (1/10:ℝ)*‖y-x‖ :=
    section_return_bound hs hP hbox (hinclude x hx) (hinclude y hy)
  have hc : ‖f c-c‖ ≤ (9/10:ℝ)*r := by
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
  let q : ℝ≥0 := 1/10
  have hLip : LipschitzWith q (hm.restrict f _ _) := by
    apply LipschitzWith.of_dist_le_mul
    intro x y
    change dist (f (x:SectionPlane)) (f (y:SectionPlane)) ≤ (q:ℝ)*dist (x:SectionPlane) (y:SectionPlane)
    simpa only [dist_eq_norm, q, NNReal.coe_div, NNReal.coe_one, NNReal.coe_ofNat] using
      hL (y:SectionPlane) (x:SectionPlane) y.2 x.2
  have hcon : ContractingWith q (hm.restrict f _ _) := ⟨by dsimp [q]; norm_num, hLip⟩
  obtain ⟨u, hu, hfu, _, _⟩ := hcon.exists_fixedPoint' isClosed_closedBall.isComplete hm hcc (by simp)
  refine ⟨u, hu, ?_⟩
  have hb := hbox _ (hinclude u hu)
  have ht := (crossingTime_spec hb).2
  have he : sectionRead (signedCap (P (sectionEmbed u)) (crossingTime (P (sectionEmbed u)))) = u := hfu
  let z := signedCap (P (sectionEmbed u)) (crossingTime (P (sectionEmbed u)))
  have he' : (z.1, z.2.2) = u := he
  have he0' := congrArg (Prod.fst : ℝ × ℝ → ℝ) he'
  have he2' := congrArg (Prod.snd : ℝ × ℝ → ℝ) he'
  have he0 : z.1 = u.1 := he0'
  have he2 : z.2.2 = u.2 := he2'
  exact Prod.ext he0 (Prod.ext ht he2)

#print axioms crossingTime_spec
#print axioms sectionEmbed_distance
#print axioms section_return_bound
#print axioms section_fixed_point
end
end FloquetReturnData
end
