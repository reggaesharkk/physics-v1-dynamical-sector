module
public import MatrixBridge
public import Mathlib.Algebra.BigOperators.Fin
public import Mathlib.Tactic.Ring

@[expose] public section


/-! The real list evaluator is ordinary multiplication and convolution of
three by three matrices. These lemmas connect the V45 update to that recurrence. -/
namespace FloquetBridge

noncomputable section
open scoped BigOperators

abbrev RMat3 := Fin 3 → Fin 3 → ℝ

def matrixList (m : RMat3) : RMat :=
  [[m 0 0, m 0 1, m 0 2], [m 1 0, m 1 1, m 1 2], [m 2 0, m 2 1, m 2 2]]

theorem rMul_matrixList (a b : RMat3) :
    rMul (matrixList a) (matrixList b) = matrixList (fun i j => ∑ k, a i k * b k j) := by
  simp [rMul, rDot, rCol, matrixList, Fin.sum_univ_three]

theorem rAdd_matrixList (a b : RMat3) :
    rAdd (matrixList a) (matrixList b) = matrixList (fun i j => a i j + b i j) := by
  rfl

theorem rDiv_matrixList (a : RMat3) (n : ℝ) :
    rDiv (matrixList a) n = matrixList (fun i j => a i j / n) := by
  rfl

private theorem fold_range_matrix (f : ℕ → RMat3) (n : ℕ) (a : RMat3) :
    (List.range n).foldl (fun acc i => rAdd acc (matrixList (f i))) (matrixList a) =
      matrixList (fun x y => a x y + ∑ i ∈ Finset.range n, f i x y) := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [List.range_succ, List.foldl_append, ih]
    simp only [List.foldl_cons, List.foldl_nil, rAdd_matrixList, Finset.sum_range_succ]
    congr 1
    funext i j
    ring

private theorem fold_replace (ks : List ℕ) (f g : ℕ → RMat) (a : RMat)
    (h : ∀ i ∈ ks, f i = g i) :
    (ks.foldl (fun acc i => rAdd acc (f i)) a) =
      (ks.foldl (fun acc i => rAdd acc (g i)) a) := by
  induction ks generalizing a with
  | nil => rfl
  | cons k ks ih =>
    simp only [List.foldl_cons]
    rw [h k (by simp)]
    exact ih _ (fun i hi => h i (by simp [hi]))

theorem rVarNext_matrixList (j v : List RMat) (J V : ℕ → RMat3) (k : ℕ)
    (hj : ∀ i ≤ k, rAt j i = matrixList (J i))
    (hv : ∀ i ≤ k, rAt v i = matrixList (V i)) :
    rVarNext j v k = matrixList (fun a b =>
      (∑ i ∈ Finset.range (k+1), ∑ l, J i a l * V (k-i) l b) / (k+1:ℕ)) := by
  have he := fold_replace (List.range (k+1))
    (fun i => rMul (rAt j i) (rAt v (k-i)))
    (fun i => matrixList (fun a b => ∑ l, J i a l * V (k-i) l b)) rZero (by
      intro i hi
      have hik : i ≤ k := Nat.lt_succ_iff.mp (List.mem_range.mp hi)
      rw [hj i hik, hv (k-i) (Nat.sub_le _ _), rMul_matrixList])
  unfold rVarNext
  rw [he]
  change rDiv ((List.range (k+1)).foldl _ (matrixList (fun _ _ => 0))) _ = _
  rw [fold_range_matrix, rDiv_matrixList]
  simp

theorem matrix_coeff_step (A J : Fin 3 → Fin 3 → ℝ → ℝ)
    {s : Set ℝ} (hs : IsOpen s) {t : ℝ} (ht : t ∈ s)
    (h : ∀ a b x, x ∈ s → HasDerivAt (A a b) (∑ l, J a l x * A l b x) x)
    {n : ℕ} (hA : ∀ a b, ContDiffAt ℝ n (A a b) t)
    (hJ : ∀ a b, ContDiffAt ℝ n (J a b) t) :
    (fun a b => coeff (A a b) (n+1) t) =
      (fun a b => (∑ k ∈ Finset.range (n+1), ∑ l,
        coeff (J a l) k t * coeff (A l b) (n-k) t) / (n+1:ℕ)) := by
  funext a b
  have hc := coeff_variation_on (fun l => A l b) J hs ht
    (fun i x hx => h i b x hx) (fun l => hA l b) hJ a
  rw [Finset.sum_comm] at hc
  apply (eq_div_iff (by positivity : ((n+1:ℕ):ℝ) ≠ 0)).2
  calc
    coeff (A a b) (n+1) t * ((n+1:ℕ):ℝ) = ((n+1:ℕ):ℝ) * coeff (A a b) (n+1) t :=
      mul_comm _ _
    _ = _ := hc

theorem rVarNext_of_variation (j v : List RMat) (A J : Fin 3 → Fin 3 → ℝ → ℝ)
    {s : Set ℝ} (hs : IsOpen s) {t : ℝ} (ht : t ∈ s)
    (h : ∀ a b x, x ∈ s → HasDerivAt (A a b) (∑ l, J a l x * A l b x) x)
    (n : ℕ) (hA : ∀ a b, ContDiffAt ℝ n (A a b) t)
    (hJ : ∀ a b, ContDiffAt ℝ n (J a b) t)
    (hj : ∀ k ≤ n, rAt j k = matrixList (fun a b => coeff (J a b) k t))
    (hv : ∀ k ≤ n, rAt v k = matrixList (fun a b => coeff (A a b) k t)) :
    rVarNext j v n = matrixList (fun a b => coeff (A a b) (n+1) t) := by
  rw [rVarNext_matrixList j v _ _ n hj hv, matrix_coeff_step A J hs ht h hA hJ]

theorem matrix_variation_contDiffOn (A J : Fin 3 → Fin 3 → ℝ → ℝ)
    {s : Set ℝ} (hs : IsOpen s)
    (h : ∀ a b x, x ∈ s → HasDerivAt (A a b) (∑ l, J a l x * A l b x) x) (n : ℕ) :
    (∀ a b, ContDiffOn ℝ n (J a b) s) → ∀ a b, ContDiffOn ℝ n (A a b) s := by
  induction n with
  | zero =>
    intro hJ a b
    exact contDiffOn_zero.mpr (fun t ht => (h a b t ht).continuousAt.continuousWithinAt)
  | succ n ih =>
    intro hJ a b
    have hle : (n : WithTop ℕ∞) ≤ ((n+1:ℕ) : WithTop ℕ∞) := by
      exact_mod_cast Nat.le_succ n
    have hAn := ih (fun a b => (hJ a b).of_le hle)
    rw [Nat.cast_succ]
    apply (contDiffOn_succ_iff_deriv_of_isOpen hs).2
    refine ⟨fun t ht => (h a b t ht).differentiableAt.differentiableWithinAt, ?_, ?_⟩
    · intro hn
      simp at hn
    · have he : Set.EqOn (deriv (A a b)) (fun x => ∑ l, J a l x * A l b x) s :=
        fun x hx => (h a b x hx).deriv
      have hd : ContDiffOn ℝ n (fun x => ∑ l, J a l x * A l b x) s :=
        ContDiffOn.sum (fun l _ => ((hJ a l).of_le hle).mul (hAn l b))
      exact hd.congr he

theorem varStep_real_enclosure {Ji Vi : List FloquetV45.Mat} {j v : List RMat}
    (A J : Fin 3 → Fin 3 → ℝ → ℝ) {s : Set ℝ} (hs : IsOpen s) {t : ℝ} (ht : t ∈ s)
    (h : ∀ a b x, x ∈ s → HasDerivAt (A a b) (∑ l, J a l x * A l b x) x)
    (n : ℕ) (hJ : ∀ a b, ContDiffOn ℝ n (J a b) s)
    (hj : ∀ k ≤ n, rAt j k = matrixList (fun a b => coeff (J a b) k t))
    (hv : ∀ k ≤ n, rAt v k = matrixList (fun a b => coeff (A a b) k t))
    (hji : List.Forall₂ MatRel Ji j) (hvi : List.Forall₂ MatRel Vi v)
    (hk : FloquetV45.varStep Ji Vi n = true) :
    MatRel (FloquetV45.atM Vi (n+1)) (matrixList (fun a b => coeff (A a b) (n+1) t)) := by
  have hA := matrix_variation_contDiffOn A J hs h n hJ
  have hAt : ∀ a b, ContDiffAt ℝ n (A a b) t :=
    fun a b => (hA a b).contDiffAt (hs.mem_nhds ht)
  have hJt : ∀ a b, ContDiffAt ℝ n (J a b) t :=
    fun a b => (hJ a b).contDiffAt (hs.mem_nhds ht)
  rw [← rVarNext_of_variation j v A J hs ht h n hAt hJt hj hv]
  exact varStep_rel hji hvi n hk

#print axioms rMul_matrixList
#print axioms rVarNext_matrixList
#print axioms matrix_coeff_step
#print axioms rVarNext_of_variation
#print axioms matrix_variation_contDiffOn
#print axioms varStep_real_enclosure
end
end FloquetBridge
end
