module
public import AffineMeanValue
public import VariationStep

@[expose] public section


/-! Transfer a uniform variational enclosure through an affine step. -/
namespace FloquetBridge

noncomputable section
open scoped BigOperators

def product3 (M N : RMat3) : RMat3 := fun i j => ∑ k, M i k * N k j

theorem stateMatrix_product (M N : RMat3) :
    stateMatrix (product3 M N) = (stateMatrix M).comp (stateMatrix N) := by
  apply ContinuousLinearMap.ext
  intro v
  have he : stateVec (stateMatrix (product3 M N) v) =
      stateVec (stateMatrix M (stateMatrix N v)) := by
    funext i
    simp only [stateVec_stateMatrix]
    simp only [product3, Fin.sum_univ_three]
    ring
  exact (Function.LeftInverse.injective vecState_stateVec) he

theorem enclosed_mean_value (F : State → State) (A : State → RMat3)
    {s : Set State} (hs : Convex ℝ s)
    (hF : ∀ z ∈ s, HasFDerivAt F (stateMatrix (A z)) z)
    (U : FloquetV45.Mat) (hU : ∀ z ∈ s, MatRel U (matrixList (A z)))
    {x y : State} (hx : x ∈ s) (hy : y ∈ s) :
    ∃ M : RMat3, MatRel U (matrixList M) ∧ F y - F x = stateMatrix M (y-x) := by
  obtain ⟨z, hz, he⟩ := coordinate_mean_value F A hs hF hx hy
  refine ⟨fun i j => A (z i) i j, ?_, he⟩
  exact matRel_mix U (fun i _ => A (z i)) (fun i _ => hU (z i) (hz i))

theorem affine_step (F : State → State) (x c b d : State) (M W : RMat3)
    (hx : x = c + stateMatrix W b + d)
    (hd : F x - F c = stateMatrix M (x-c)) :
    F x = F c + stateMatrix (product3 M W) b + stateMatrix M d := by
  have he : x-c = stateMatrix W b + d := by rw [hx]; abel
  rw [he, map_add] at hd
  rw [stateMatrix_product, ContinuousLinearMap.comp_apply]
  calc
    F x = (F x - F c) + F c := by abel
    _ = _ := by rw [hd]; abel

def stateList (z : State) : RVec := [z.1, z.2.1, z.2.2]

def intMatVec (M : FloquetV45.Mat) (v : FloquetV45.Vec) : FloquetV45.Vec :=
  M.map (fun row => FloquetV45.dot row v)

theorem stateList_matrix (M : RMat3) (v : State) :
    stateList (stateMatrix M v) = (matrixList M).map (fun row => rDot row (stateList v)) := by
  simp [stateList, stateMatrix_action, vecState, jacMap_apply, stateVec_apply,
    matrixList, rDot, Fin.sum_univ_three, add_assoc]

theorem intMatVec_sound {U : FloquetV45.Mat} {M : RMat3}
    {D : FloquetV45.Vec} {v : State}
    (hU : MatRel U (matrixList M)) (hD : VecRel D (stateList v)) :
    VecRel (intMatVec U D) (stateList (stateMatrix M v)) := by
  have aux {Q : FloquetV45.Mat} {R : RMat} (h : MatRel Q R) :
      VecRel (intMatVec Q D) (R.map (fun row => rDot row (stateList v))) := by
    unfold intMatVec
    induction h with
    | nil => exact .nil
    | @cons a b as bs hab hrest ih => exact .cons (dot_rel hab hD) ih
  rw [stateList_matrix]
  exact aux hU

theorem intMatVec_product_sound {U W : FloquetV45.Mat} {M N : RMat3}
    (hU : MatRel U (matrixList M)) (hW : MatRel W (matrixList N)) :
    MatRel (FloquetV45.mm U W) (matrixList (product3 M N)) := by
  have h := mul_rel hU hW
  rw [rMul_matrixList] at h
  exact h

#print axioms stateMatrix_product
#print axioms enclosed_mean_value
#print axioms affine_step
#print axioms stateList_matrix
#print axioms intMatVec_sound
#print axioms intMatVec_product_sound
end
end FloquetBridge
end
