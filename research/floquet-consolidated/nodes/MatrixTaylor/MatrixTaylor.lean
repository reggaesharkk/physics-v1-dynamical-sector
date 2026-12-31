module
public import TubeCertification

@[expose] public section


/-! Matrix Horner evaluation with componentwise Taylor remainders. -/
namespace FloquetBridge

noncomputable section

private theorem rScale_matrixList (a : RMat3) (h : ℝ) :
    rScale (matrixList a) h = matrixList (fun i j => a i j * h) := rfl

private theorem rHorner_cons (a : RMat) (as : List RMat) (h : ℝ) (hn : as ≠ []) :
    rHorner (a::as) h = rAdd a (rScale (rHorner as h) h) := by
  unfold rHorner
  rw [List.reverse_cons]
  cases he : as.reverse with
  | nil => exact (hn (List.reverse_eq_nil_iff.mp he)).elim
  | cons x xs => simp [List.foldl_append]

private theorem hornerReal_cons (a : ℝ) (as : List ℝ) (h : ℝ) (hn : as ≠ []) :
    hornerReal (a::as) h = a + hornerReal as h * h := by
  unfold hornerReal
  rw [List.reverse_cons]
  cases he : as.reverse with
  | nil => exact (hn (List.reverse_eq_nil_iff.mp he)).elim
  | cons x xs => simp [List.foldl_append]

private theorem map_related_matrix {α β γ : Type*} (R : β → γ → Prop)
    (xs : List α) (f : α → β) (g : α → γ)
    (h : ∀ x ∈ xs, R (f x) (g x)) : List.Forall₂ R (xs.map f) (xs.map g) := by
  induction xs with
  | nil => exact .nil
  | cons x xs ih =>
    exact .cons (h x (by simp)) (ih (fun y hy => h y (by simp [hy])))

theorem rHorner_matrixList (xs : List RMat3) (m : RMat3) (h : ℝ) :
    rHorner ((xs.map matrixList) ++ [matrixList m]) h =
      matrixList (fun a b => hornerReal ((xs.map (fun v => v a b)) ++ [m a b]) h) := by
  induction xs with
  | nil => simp [rHorner, hornerReal]
  | cons x xs ih =>
    simp only [List.map_cons, List.cons_append]
    rw [rHorner_cons _ _ _ (by simp), ih, rScale_matrixList, rAdd_matrixList]
    congr 1
    funext a b
    rw [hornerReal_cons _ _ _ (by simp)]

theorem hornerM_taylor_on (A : Fin 3 → Fin 3 → ℝ → ℝ) {s : Set ℝ}
    (hs : IsOpen s) {a b : ℝ} (hab : a ≠ b) (hsub : Set.uIcc a b ⊆ s)
    (n : ℕ) (hA : ∀ i j, ContDiffOn ℝ (n+1) (A i j) s)
    (C : ℕ → FloquetV45.Mat) (D : FloquetV45.Mat) (H : Iv)
    (hh : Contains FloquetV45.S H (b-a))
    (hc : ∀ k ≤ n, MatRel (C k) (matrixList (fun i j => coeff (A i j) k a)))
    (hd : ∀ y : Fin 3 → Fin 3 → ℝ, (∀ i j, y i j ∈ Set.uIcc a b) →
      MatRel D (matrixList (fun i j => coeff (A i j) (n+1) (y i j)))) :
    MatRel (FloquetV45.hornerM (((List.range (n+1)).map C) ++ [D]) H)
      (matrixList (fun i j => A i j b)) := by
  classical
  choose y hy he using fun i j => horner_taylor_on hs hab hsub n (hA i j)
  let M : RMat3 := fun i j => coeff (A i j) (n+1) (y i j)
  have hrel : List.Forall₂ MatRel (((List.range (n+1)).map C) ++ [D])
      ((((List.range (n+1)).map (fun k => fun i j => coeff (A i j) k a)).map matrixList)
        ++ [matrixList M]) := by
    apply List.rel_append
    · rw [List.map_map]
      apply map_related_matrix
      intro k hk
      exact hc k (Nat.lt_succ_iff.mp (List.mem_range.mp hk))
    · exact .cons (hd y hy) .nil
  have hx := hornerM_rel hrel hh
  have hr : rHorner
      ((((List.range (n+1)).map (fun k => fun i j => coeff (A i j) k a)).map matrixList)
        ++ [matrixList M]) (b-a) = matrixList (fun i j => A i j b) := by
    rw [rHorner_matrixList]
    congr 1
    funext i j
    simpa [M, List.map_map, Function.comp_def] using he i j
  rw [hr] at hx
  exact hx

#print axioms rHorner_matrixList
#print axioms hornerM_taylor_on
end
end FloquetBridge
end
