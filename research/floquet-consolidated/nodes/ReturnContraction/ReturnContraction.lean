module
public import SignedReturn
public import Mathlib.Topology.MetricSpace.Contracting
public import Mathlib.Analysis.Calculus.MeanValue

@[expose] public section


/-! A derivative and center residual certificate give a fixed point in a ball.
This lemma requires actual derivatives and leaves their verification to the flow proof. -/
namespace FloquetBridge
noncomputable section
open Set Metric
open scoped NNReal Topology

theorem certified_ball_fixed_point {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    [CompleteSpace E] (P : E → E) (D : E → E →L[ℝ] E) (c : E) {r : ℝ} (hr : 0 ≤ r)
    (q : ℝ≥0) (hq : q < 1)
    (hd : ∀ x ∈ closedBall c r, HasFDerivAt P (D x) x)
    (hb : ∀ x ∈ closedBall c r, ‖D x‖ ≤ (q:ℝ))
    (hc : ‖P c-c‖ ≤ (1-(q:ℝ))*r) :
    ∃ x ∈ closedBall c r, P x = x := by
  have hcc : c ∈ closedBall c r := mem_closedBall_self hr
  have hl (x y : E) (hx : x ∈ closedBall c r) (hy : y ∈ closedBall c r) :
      ‖P y-P x‖ ≤ (q:ℝ)*‖y-x‖ :=
    (convex_closedBall c r).norm_image_sub_le_of_norm_hasFDerivWithin_le
      (fun z hz => (hd z hz).hasFDerivWithinAt) hb hx hy
  have hm : MapsTo P (closedBall c r) (closedBall c r) := by
    intro x hx
    apply mem_closedBall.mpr
    rw [dist_eq_norm]
    calc
      ‖P x-c‖ = ‖(P x-P c)+(P c-c)‖ := by congr 1; abel
      _ ≤ ‖P x-P c‖ + ‖P c-c‖ := norm_add_le _ _
      _ ≤ (q:ℝ)*r + (1-(q:ℝ))*r := add_le_add
        ((hl c x hcc hx).trans (mul_le_mul_of_nonneg_left
          (by simpa only [mem_closedBall, dist_eq_norm] using hx) q.2)) hc
      _ = r := by ring
  have hL : LipschitzWith q (hm.restrict P _ _) := by
    apply LipschitzWith.of_dist_le_mul
    intro x y
    change dist (P (x:E)) (P (y:E)) ≤ (q:ℝ)*dist (x:E) (y:E)
    simpa only [dist_eq_norm] using hl (y:E) (x:E) y.2 x.2
  have hcon : ContractingWith q (hm.restrict P _ _) := ⟨hq, hL⟩
  obtain ⟨x, hx, hpx, _, _⟩ := hcon.exists_fixedPoint' isClosed_closedBall.isComplete hm hcc
    (by simp)
  exact ⟨x, hx, hpx⟩

#print axioms certified_ball_fixed_point
end
end FloquetBridge
end
