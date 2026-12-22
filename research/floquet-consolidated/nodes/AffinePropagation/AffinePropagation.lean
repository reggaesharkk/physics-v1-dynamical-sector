module
public import CanonicalWallFlow
public import AffineInteger

@[expose] public section


/-! Soundness of the integer affine representation and its one-step update. -/
namespace FloquetBridge

noncomputable section

theorem stateList_add (x y : State) :
    stateList (x+y) = List.zipWith (·+·) (stateList x) (stateList y) := rfl

theorem stateList_sub (x y : State) :
    stateList (x-y) = List.zipWith (·-·) (stateList x) (stateList y) := rfl

theorem vecRel_add {A B : FloquetV45.Vec} {x y : RVec}
    (ha : VecRel A x) (hb : VecRel B y) :
    VecRel (FloquetV45.va A B) (List.zipWith (·+·) x y) := by
  induction ha generalizing B y with
  | nil => exact .nil
  | cons h hs ih =>
    cases hb with
    | nil => exact .nil
    | cons h' hs' => exact .cons (addI_sound h h') (ih hs')

theorem vecRel_sub {A B : FloquetV45.Vec} {x y : RVec}
    (ha : VecRel A x) (hb : VecRel B y) :
    VecRel (List.zipWith FloquetV45.sub A B) (List.zipWith (·-·) x y) := by
  induction ha generalizing B y with
  | nil => exact .nil
  | cons h hs ih =>
    cases hb with
    | nil => exact .nil
    | cons h' hs' =>
      exact .cons (by simpa only [FloquetV45.sub, FloquetV45.add, FloquetV45.neg,
        addI, negI, sub_eq_add_neg] using
        (addI_sound h (negI_sound h'))) (ih hs')

theorem affine_flow_step_sound
    (F : State → State) (A : State → RMat3) {s : Set State} (hs : Convex ℝ s)
    (hF : ∀ z ∈ s, HasFDerivAt F (stateMatrix (A z)) z)
    {x c b d c' : State} {W : RMat3}
    (hc : c ∈ s) (hx : x ∈ s) (hrep : x = c + stateMatrix W b + d)
    {B C D X E NC ND : FloquetV45.Vec} {WI U NW : FloquetV45.Mat}
    (hcheck : FloquetAffine.check B C WI D X U E NC NW ND)
    (hB : VecRel B (stateList b)) (hC : VecRel C (stateList c))
    (hD : VecRel D (stateList d)) (hW : MatRel WI (matrixList W))
    (hU : ∀ z ∈ s, MatRel U (matrixList (A z)))
    (hE : VecRel E (stateList (F c))) (hNC : VecRel NC (stateList c')) :
    VecRel X (stateList x) ∧
      VecRel (FloquetV45.va (FloquetV45.va NC (FloquetAffine.mv NW B)) ND)
        (stateList (F x)) := by
  obtain ⟨hX, hmid, hNW, hND⟩ := hcheck
  have hi : VecRel (FloquetAffine.mv WI B) (stateList (stateMatrix W b)) :=
    intMatVec_sound hW hB
  have hxin : VecRel X (stateList x) := by
    rw [hX, hrep, stateList_add, stateList_add]
    exact vecRel_add (vecRel_add hC hi) hD
  obtain ⟨M, hM, hdiff⟩ := enclosed_mean_value F A hs hF U hU hc hx
  have hprod : MatRel NW (matrixList (product3 M W)) := by
    rw [hNW]
    exact intMatVec_product_sound hM hW
  have hnb : VecRel (FloquetAffine.mv NW B) (stateList (stateMatrix (product3 M W) b)) :=
    intMatVec_sound hprod hB
  have hmd : VecRel (FloquetAffine.mv U D) (stateList (stateMatrix M d)) :=
    intMatVec_sound hM hD
  have hnd : VecRel ND (stateList (stateMatrix M d + (F c - c'))) := by
    rw [hND, stateList_add, stateList_sub]
    exact vecRel_add hmd (vecRel_sub hE hNC)
  have he : F x = (c' + stateMatrix (product3 M W) b) +
      (stateMatrix M d + (F c - c')) := by
    rw [affine_step F x c b d M W hrep hdiff]
    abel
  refine ⟨hxin, ?_⟩
  rw [he, stateList_add, stateList_add]
  exact vecRel_add (vecRel_add hNC hnb) hnd

#print axioms vecRel_add
#print axioms vecRel_sub
#print axioms affine_flow_step_sound
end
end FloquetBridge
end
