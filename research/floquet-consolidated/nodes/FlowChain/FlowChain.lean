module
public import AffinePropagation

@[expose] public section


/-! Composition of certified real flow steps and their variational matrices. -/
namespace FloquetBridge

noncomputable section

def one3 : RMat3 := fun i j => if i = j then 1 else 0

def flowChain (F : ℕ → State → State) : ℕ → State → State
  | 0 => id
  | n+1 => F n ∘ flowChain F n

def realChain (A : ℕ → RMat3) : ℕ → RMat3
  | 0 => one3
  | n+1 => product3 (A n) (realChain A n)

def integerChain (U : ℕ → FloquetV45.Mat) : ℕ → FloquetV45.Mat
  | 0 => FloquetV45.eye
  | n+1 => FloquetV45.mm (U n) (integerChain U n)

theorem stateMatrix_one : stateMatrix one3 = ContinuousLinearMap.id ℝ State :=
  stateMatrix_identity (fun i j _ => one3 i j) (a := 0) (by intro i j; rfl)

theorem eye_encloses : MatRel FloquetV45.eye (matrixList one3) := by
  norm_num [MatRel, VecRel, FloquetV45.eye, FloquetV45.q, Contains, matrixList, one3,
    List.forall₂_cons, List.forall₂_nil_left_iff]

theorem flowChain_at (F : ℕ → State → State) (x : ℕ → State) {n : ℕ}
    (hx : ∀ k < n, x (k+1) = F k (x k)) : flowChain F n (x 0) = x n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [flowChain, Function.comp_apply, ih (fun k hk => hx k (by omega))]
    exact (hx n (by omega)).symm

theorem realChain_derivative (F : ℕ → State → State) (A : ℕ → RMat3)
    (x : ℕ → State) {n : ℕ}
    (hx : ∀ k < n, x (k+1) = F k (x k))
    (hd : ∀ k < n, HasFDerivAt (F k) (stateMatrix (A k)) (x k)) :
    HasFDerivAt (flowChain F n) (stateMatrix (realChain A n)) (x 0) := by
  induction n with
  | zero => simpa only [flowChain, realChain, stateMatrix_one] using
      (hasFDerivAt_id (x 0))
  | succ n ih =>
    have hx' : ∀ k < n, x (k+1) = F k (x k) := fun k hk => hx k (by omega)
    have hd' : ∀ k < n, HasFDerivAt (F k) (stateMatrix (A k)) (x k) :=
      fun k hk => hd k (by omega)
    have hn := flowChain_at F x hx'
    have hh : HasFDerivAt (F n) (stateMatrix (A n)) (flowChain F n (x 0)) := by
      rw [hn]
      exact hd n (by omega)
    simpa only [flowChain, realChain, stateMatrix_product] using (hh.comp (x 0) (ih hx' hd'))

theorem integerChain_encloses (U : ℕ → FloquetV45.Mat) (A : ℕ → RMat3) {n : ℕ}
    (h : ∀ k < n, MatRel (U k) (matrixList (A k))) :
    MatRel (integerChain U n) (matrixList (realChain A n)) := by
  induction n with
  | zero => exact eye_encloses
  | succ n ih =>
    exact intMatVec_product_sound (h n (by omega)) (ih (fun k hk => h k (by omega)))

theorem flowChain_enclosed (F : ℕ → State → State) (A : ℕ → RMat3)
    (U : ℕ → FloquetV45.Mat) (x : ℕ → State) {n : ℕ}
    (hx : ∀ k < n, x (k+1) = F k (x k))
    (hd : ∀ k < n, HasFDerivAt (F k) (stateMatrix (A k)) (x k))
    (hu : ∀ k < n, MatRel (U k) (matrixList (A k))) :
    HasFDerivAt (flowChain F n) (stateMatrix (realChain A n)) (x 0) ∧
      MatRel (integerChain U n) (matrixList (realChain A n)) :=
  ⟨realChain_derivative F A x hx hd, integerChain_encloses U A hu⟩

#print axioms stateMatrix_one
#print axioms eye_encloses
#print axioms flowChain_at
#print axioms realChain_derivative
#print axioms integerChain_encloses
#print axioms flowChain_enclosed
end
end FloquetBridge
end
