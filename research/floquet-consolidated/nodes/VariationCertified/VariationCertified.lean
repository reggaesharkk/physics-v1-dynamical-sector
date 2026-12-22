module
public import JetSemantics

@[expose] public section


/-! The checked matrix update for a variational solution along the real flow. -/
namespace FloquetBridge

noncomputable section

private theorem fold_var_index {J V : List FloquetV45.Mat} {j v : List RMat}
    (k : ℕ)
    (hj : ∀ i ≤ k, MatRel (FloquetV45.atM J i) (rAt j i))
    (hv : ∀ i ≤ k, MatRel (FloquetV45.atM V i) (rAt v i))
    (is : List ℕ) (his : ∀ i ∈ is, i ≤ k)
    {a : FloquetV45.Mat} {x : RMat} (ha : MatRel a x) :
    MatRel (is.foldl (fun acc i => FloquetV45.ma acc
      (FloquetV45.mm (FloquetV45.atM J i) (FloquetV45.atM V (k-i)))) a)
      (is.foldl (fun acc i => rAdd acc (rMul (rAt j i) (rAt v (k-i)))) x) := by
  induction is generalizing a x with
  | nil => exact ha
  | cons i is ih =>
    exact ih (fun l hl => his l (by simp [hl]))
      (add_rel ha (mul_rel (hj i (his i (by simp))) (hv (k-i) (Nat.sub_le _ _))))

theorem varStep_index_rel {J V : List FloquetV45.Mat} {j v : List RMat} (k : ℕ)
    (hj : ∀ i ≤ k, MatRel (FloquetV45.atM J i) (rAt j i))
    (hv : ∀ i ≤ k, MatRel (FloquetV45.atM V i) (rAt v i))
    (hk : FloquetV45.varStep J V k = true) :
    MatRel (FloquetV45.atM V (k+1)) (rVarNext j v k) := by
  have he : FloquetV45.atM V (k+1) = FloquetV45.md
      ((List.range (k+1)).foldl (fun acc i => FloquetV45.ma acc
        (FloquetV45.mm (FloquetV45.atM J i) (FloquetV45.atM V (k-i)))) FloquetV45.zeroM)
      (Int.ofNat (k+1)) := eq_of_beq hk
  have hz : MatRel FloquetV45.zeroM rZero := by
    simp [MatRel, VecRel, FloquetV45.zeroM, rZero, Contains, FloquetV45.q]
  rw [he]
  exact div_rel (by
    change (0:ℤ) < ((k+1:ℕ):ℤ)
    exact_mod_cast Nat.zero_lt_succ k)
    (fold_var_index k hj hv _ (fun i hi => Nat.lt_succ_iff.mp (List.mem_range.mp hi)) hz)

theorem var_step_on_flow_sound (z : FloquetV45.Jet) (R : Iv) (r : ℝ)
    (α : ℝ → State) {s : Set ℝ} (hs : IsOpen s) {t : ℝ} (ht : t ∈ s)
    (hα : ∀ x ∈ s, HasDerivAt α (stateField r (α x)) x)
    (hr : Contains FloquetV45.S R r) (h0 : JetPrimary z α t 0)
    (N : ℕ) (hsteps : ∀ k < N, FloquetV45.jetStep z R true k = true)
    (A : Fin 3 → Fin 3 → ℝ → ℝ)
    (hA : ∀ a b x, x ∈ s → HasDerivAt (A a b)
      (∑ l, jac3 r (α x).1 (α x).2.1 (α x).2.2 a l * A l b x) x)
    (V : List FloquetV45.Mat) (k : ℕ) (hk : k < N)
    (hv : ∀ i ≤ k, MatRel (FloquetV45.atM V i)
      (matrixList (fun a b => coeff (A a b) i t)))
    (hstep : FloquetV45.varStep z.J V k = true) :
    MatRel (FloquetV45.atM V (k+1)) (matrixList (fun a b => coeff (A a b) (k+1) t)) := by
  let J : Fin 3 → Fin 3 → ℝ → ℝ := fun a b x => jac3 r (α x).1 (α x).2.1 (α x).2.2 a b
  let j : List RMat := (List.range (k+1)).map (fun i => matrixList (fun a b => coeff (J a b) i t))
  let v : List RMat := (List.range (k+1)).map (fun i => matrixList (fun a b => coeff (A a b) i t))
  have hj (i : ℕ) (hi : i ≤ k) : rAt j i = matrixList (fun a b => coeff (J a b) i t) := by
    simp [j, rAt, List.getElem?_map, List.getElem?_range (by omega : i < k+1)]
  have hv' (i : ℕ) (hi : i ≤ k) : rAt v i = matrixList (fun a b => coeff (A a b) i t) := by
    simp [v, rAt, List.getElem?_map, List.getElem?_range (by omega : i < k+1)]
  have hc := flow_contDiffOn hs hα k
  have hg : ContDiffOn ℝ k (fun x => (α x).1) s := hc.fst
  have hh : ContDiffOn ℝ k (fun x => (α x).2.1) s := hc.snd.fst
  have hi : ContDiffOn ℝ k (fun x => (α x).2.2) s := hc.snd.snd
  have hJ : ∀ a b, ContDiffOn ℝ k (J a b) s := jac3_contDiffOn r _ _ _ k hg hh hi
  have hj' := jac_checked_prefix_sound z R r α hs ht hα hr h0 N hsteps
  rw [← rVarNext_of_variation j v A J hs ht hA k
    (fun a b => ((matrix_variation_contDiffOn A J hs hA k hJ a b).contDiffAt
      (hs.mem_nhds ht)))
    (fun a b => (hJ a b).contDiffAt (hs.mem_nhds ht)) hj hv']
  apply varStep_index_rel k _ _ hstep
  · intro i hi'
    rw [hj i hi']
    exact hj' i (lt_of_le_of_lt hi' hk)
  · intro i hi'
    rw [hv' i hi']
    exact hv i hi'

theorem var_initial_sound (V : List FloquetV45.Mat)
    (A : Fin 3 → Fin 3 → ℝ → ℝ) (t : ℝ)
    (hV : FloquetV45.atM V 0 = FloquetV45.eye)
    (hA : ∀ a b, A a b t = if a = b then 1 else 0) :
    MatRel (FloquetV45.atM V 0) (matrixList (fun a b => coeff (A a b) 0 t)) := by
  have he : (fun a b => coeff (A a b) 0 t) =
      (fun a b : Fin 3 => if a = b then (1:ℝ) else 0) := by
    funext a b
    simpa [coeff] using hA a b
  rw [hV, he]
  simp [MatRel, VecRel, matrixList, FloquetV45.eye, FloquetV45.q, Contains, FloquetV45.S]

theorem var_prefix_on_flow_sound (z : FloquetV45.Jet) (R : Iv) (r : ℝ)
    (α : ℝ → State) {s : Set ℝ} (hs : IsOpen s) {t : ℝ} (ht : t ∈ s)
    (hα : ∀ x ∈ s, HasDerivAt α (stateField r (α x)) x)
    (hr : Contains FloquetV45.S R r) (h0 : JetPrimary z α t 0)
    (N : ℕ) (hsteps : ∀ k < N, FloquetV45.jetStep z R true k = true)
    (A : Fin 3 → Fin 3 → ℝ → ℝ)
    (hA : ∀ a b x, x ∈ s → HasDerivAt (A a b)
      (∑ l, jac3 r (α x).1 (α x).2.1 (α x).2.2 a l * A l b x) x)
    (V : List FloquetV45.Mat) (hV : FloquetV45.atM V 0 = FloquetV45.eye)
    (hAt : ∀ a b, A a b t = if a = b then 1 else 0)
    (hvars : ∀ k < N, FloquetV45.varStep z.J V k = true) :
    ∀ k ≤ N, MatRel (FloquetV45.atM V k) (matrixList (fun a b => coeff (A a b) k t)) := by
  have aux (m : ℕ) (hm : m ≤ N) :
      ∀ k ≤ m, MatRel (FloquetV45.atM V k) (matrixList (fun a b => coeff (A a b) k t)) := by
    induction m with
    | zero =>
      intro k hk
      have he : k = 0 := Nat.le_zero.mp hk
      subst k
      exact var_initial_sound V A t hV hAt
    | succ m ih =>
      have prev := ih (by omega)
      have next := var_step_on_flow_sound z R r α hs ht hα hr h0 N hsteps A hA V m
        (by omega) prev (hvars m (by omega))
      intro k hk
      by_cases he : k = m+1
      · simpa only [he] using next
      · exact prev k (by omega)
  exact aux N le_rfl

#print axioms varStep_index_rel
#print axioms var_step_on_flow_sound
#print axioms var_initial_sound
#print axioms var_prefix_on_flow_sound
end
end FloquetBridge
end
