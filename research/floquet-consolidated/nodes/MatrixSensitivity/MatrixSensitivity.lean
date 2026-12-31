module
public import StateJacobian
public import InflatedFlow

@[expose] public section


/-! Transfer the certified coordinate variational equation to the actual
Fréchet derivative of the wall flow endpoint. -/
namespace FloquetBridge

noncomputable section
open Set Filter
open scoped Topology BigOperators

theorem vecState_stateVec (z : State) : vecState (stateVec z) = z := rfl

theorem stateVec_vecState (v : Vec3) : stateVec (vecState v) = v := by
  funext i
  fin_cases i <;> rfl

theorem stateMatrix_action (M : RMat3) (v : State) :
    stateMatrix M v = vecState (jacMap M (stateVec v)) := rfl

theorem stateMatrix_transport (A : Fin 3 → Fin 3 → ℝ → ℝ) (v : State) (t : ℝ) :
    stateMatrix (fun i j => A i j t) v = vecState (transportVec A (stateVec v) t) := by
  rfl

theorem stateMatrix_variation_deriv (A : Fin 3 → Fin 3 → ℝ → ℝ) (J : ℝ → RMat3)
    {s : Set ℝ} (hA : ∀ i j t, t ∈ s → HasDerivAt (A i j)
      (∑ l, J t i l * A l j t) t) {t : ℝ} (ht : t ∈ s) (v : State) :
    HasDerivAt (fun u => stateMatrix (fun i j => A i j u) v)
      (stateMatrix (J t) (stateMatrix (fun i j => A i j t) v)) t := by
  have hd := (vecState.hasFDerivAt).comp_hasDerivAt t
    (transportVec_deriv A J (stateVec v) hA ht)
  have he : (fun u => stateMatrix (fun i j => A i j u) v) =
      (fun u => vecState (transportVec A (stateVec v) u)) := by
    funext u
    exact stateMatrix_transport A v u
  rw [he]
  have hv : jacMap (J t) (transportVec A (stateVec v) t) =
      jacMap (J t) (stateVec (stateMatrix (fun i j => A i j t) v)) := by
    rw [stateMatrix_transport, stateVec_vecState]
  change HasDerivAt _ (vecState (jacMap (J t) (stateVec
    (stateMatrix (fun i j => A i j t) v)))) t
  rw [← hv]
  exact hd

theorem stateMatrix_identity (A : Fin 3 → Fin 3 → ℝ → ℝ) {a : ℝ}
    (hA : ∀ i j, A i j a = if i = j then 1 else 0) :
    stateMatrix (fun i j => A i j a) = ContinuousLinearMap.id ℝ State := by
  apply ContinuousLinearMap.ext
  intro v
  have he : jacMap (fun i j => A i j a) (stateVec v) = stateVec v := by
    funext i
    rw [jacMap_apply]
    simp [hA, ite_mul]
  change vecState (jacMap (fun i j => A i j a) (stateVec v)) = v
  rw [he, vecState_stateVec]

theorem wall_endpoint_derivative_of_matrix (T : FloquetV45.Vec) (φ : State → ℝ → State)
    (A : Fin 3 → Fin 3 → ℝ → ℝ) {a b : ℝ} {x : State} (hab : a ≤ b)
    (ha : φ x a = x)
    (hx : ∀ t ∈ Icc a b, φ x t ∈ stateBox T ∧
      HasDerivAt (φ x) (stateField wall (φ x t)) t)
    (hy : ∀ᶠ y in 𝓝 x, φ y a = y ∧ ∀ t ∈ Icc a b,
      φ y t ∈ stateBox T ∧ HasDerivAt (φ y) (stateField wall (φ y t)) t)
    (hAa : ∀ i j, A i j a = if i = j then 1 else 0)
    (hA : ∀ i j t, t ∈ Icc a b → HasDerivAt (A i j)
      (∑ l, jac3 wall (φ x t).1 (φ x t).2.1 (φ x t).2.2 i l * A l j t) t) :
    HasFDerivAt (fun y => φ y b) (stateMatrix (fun i j => A i j b)) x := by
  apply smooth_flow_endpoint_hasFDerivAt (stateField wall) φ
    (fun t => stateMatrix (fun i j => A i j t)) hab (stateBox_convex T) (stateBox_compact T)
    (stateField_contDiff wall) ha hx hy (stateMatrix_identity A hAa)
  intro t ht v
  rw [stateField_fderiv]
  exact stateMatrix_variation_deriv A _ hA ht v

#print axioms vecState_stateVec
#print axioms stateVec_vecState
#print axioms stateMatrix_transport
#print axioms stateMatrix_variation_deriv
#print axioms stateMatrix_identity
#print axioms wall_endpoint_derivative_of_matrix
end
end FloquetBridge
end
