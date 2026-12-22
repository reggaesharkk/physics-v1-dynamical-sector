module
public import FloquetCore
public import FlowBridge

@[expose] public section


/-! Correspondence for the V45 integer field. The local tanh enclosures are
explicit premises. `FieldEnclosure` derives them from verified bounded evaluators. -/
namespace FloquetBridge

noncomputable section

private theorem vq (z : ℤ) : Contains FloquetV45.S (FloquetV45.q z) (z : ℝ) := by
  simp [Contains, FloquetV45.q]

private theorem vsub {a b : Iv} {x y : ℝ}
    (ha : Contains FloquetV45.S a x) (hb : Contains FloquetV45.S b y) :
    Contains FloquetV45.S (FloquetV45.sub a b) (x-y) := by
  change Contains FloquetV45.S (addI a (negI b)) (x-y)
  simpa only [sub_eq_add_neg] using addI_sound ha (negI_sound hb)

private theorem vmul {a b : Iv} {x y : ℝ}
    (ha : Contains FloquetV45.S a x) (hb : Contains FloquetV45.S b y) :
    Contains FloquetV45.S (FloquetV45.mul a b) (x*y) :=
  mulI_sound (by decide : 0 < FloquetV45.S) ha hb

private theorem vadd {a b : Iv} {x y : ℝ}
    (ha : Contains FloquetV45.S a x) (hb : Contains FloquetV45.S b y) :
    Contains FloquetV45.S (FloquetV45.add a b) (x+y) :=
  addI_sound ha hb

private theorem fold_contains (xs : List ℕ) (f : ℕ → Iv) (g : ℕ → ℝ)
    {u : Iv} {v : ℝ} (hu : Contains FloquetV45.S u v)
    (hf : ∀ n ∈ xs, Contains FloquetV45.S (f n) (g n)) :
    Contains FloquetV45.S (xs.foldl (fun a n => FloquetV45.add a (f n)) u)
      (xs.foldl (fun a n => a + g n) v) := by
  induction xs generalizing u v with
  | nil => exact hu
  | cons n ns ih =>
    exact ih (vadd hu (hf n (by simp))) (by
      intro m hm
      exact hf m (by simp [hm]))

private theorem fold_range_sum (f : ℕ → ℝ) (n : ℕ) :
    (List.range n).foldl (fun a i => a + f i) 0 = ∑ i ∈ Finset.range n, f i := by
  induction n with
  | zero => simp
  | succ n ih => simp [List.range_succ, List.foldl_append, Finset.sum_range_succ, ih]

theorem convolution_sound (a b : FloquetV45.Vec) (f g : ℕ → ℝ) (k : ℕ)
    (ha : ∀ i ≤ k, Contains FloquetV45.S (FloquetV45.atV a i) (f i))
    (hb : ∀ i ≤ k, Contains FloquetV45.S (FloquetV45.atV b i) (g i)) :
    Contains FloquetV45.S (FloquetV45.conv a b k)
      (∑ i ∈ Finset.range (k+1), f i * g (k-i)) := by
  rw [← fold_range_sum (fun i => f i * g (k-i)) (k+1)]
  change Contains FloquetV45.S
    ((List.range (k+1)).foldl (fun acc i => FloquetV45.add acc
      (FloquetV45.mul (FloquetV45.atV a i) (FloquetV45.atV b (k-i)))) (FloquetV45.q 0))
    ((List.range (k+1)).foldl (fun acc i => acc + f i * g (k-i)) 0)
  apply fold_contains _ _ _ (by simpa using vq 0)
  intro i hi
  have hi' : i ≤ k := Nat.lt_succ_iff.mp (List.mem_range.mp hi)
  exact vmul (ha i hi') (hb (k-i) (Nat.sub_le _ _))

theorem field_interval_sound (X : FloquetV45.Vec) (R : Iv) (g h i r : ℝ)
    (hg : Contains FloquetV45.S (FloquetV45.atV X 0) g)
    (hh : Contains FloquetV45.S (FloquetV45.atV X 1) h)
    (hi : Contains FloquetV45.S (FloquetV45.atV X 2) i)
    (hr : Contains FloquetV45.S R r)
    (hth : Contains FloquetV45.S (FloquetV45.tanhI (FloquetV45.atV X 1)) (Real.tanh h))
    (hti : Contains FloquetV45.S (FloquetV45.tanhI (FloquetV45.atV X 2)) (Real.tanh i)) :
    Contains FloquetV45.S (FloquetV45.atV (FloquetV45.field X R) 0) (f1 g i) ∧
    Contains FloquetV45.S (FloquetV45.atV (FloquetV45.field X R) 1) (hd r g h) ∧
    Contains FloquetV45.S (FloquetV45.atV (FloquetV45.field X R) 2) (f3 r g h i) := by
  have hhd : Contains FloquetV45.S
      (FloquetV45.sub (FloquetV45.mul (FloquetV45.atV X 0)
        (FloquetV45.sub (FloquetV45.q 2) (FloquetV45.atV X 1)))
        (FloquetV45.mul R (FloquetV45.tanhI (FloquetV45.atV X 1)))) (hd r g h) := by
    exact vsub (vmul hg (vsub (vq 2) hh)) (vmul hr hth)
  constructor
  · change Contains _ (FloquetV45.sub
      (FloquetV45.mul (FloquetV45.atV X 2)
        (FloquetV45.sub (FloquetV45.q 1) (FloquetV45.atV X 0)))
      (FloquetV45.atV X 0)) _
    exact vsub (vmul hi (vsub (by simpa using vq 1) hg)) hg
  constructor
  · exact hhd
  · change Contains _ (FloquetV45.sub (FloquetV45.add
      (FloquetV45.mul (FloquetV45.mul (FloquetV45.q 20)
        (FloquetV45.tanhI (FloquetV45.atV X 2))) _) (FloquetV45.q 1))
      (FloquetV45.atV X 2)) _
    exact vsub (vadd (vmul (vmul (vq 20) hti) hhd) (by simpa using vq 1)) hi

#print axioms field_interval_sound
#print axioms convolution_sound
end
end FloquetBridge
end
