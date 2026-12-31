module
public import IntervalCorrespondence
public import TaylorBridge
public import Mathlib.Data.List.Forall2

@[expose] public section


/-! Real interpretations of the V45 list matrix operations. Relations preserve
list shapes, including the defaults used by the integer column evaluator. -/
namespace FloquetBridge

noncomputable section
open Filter
open scoped Topology BigOperators

abbrev RVec := List ℝ
abbrev RMat := List RVec
abbrev VecRel := List.Forall₂ (Contains FloquetV45.S)
abbrev MatRel := List.Forall₂ VecRel

def rDot (a b : RVec) : ℝ := (List.zipWith (·*·) a b).foldl (·+·) 0
def rCol (a : RMat) (j : ℕ) : RVec := a.map (fun row => (row[j]?).getD 0)
def rMul (a b : RMat) : RMat :=
  a.map (fun row => [rDot row (rCol b 0), rDot row (rCol b 1), rDot row (rCol b 2)])
def rAdd (a b : RMat) : RMat := List.zipWith (List.zipWith (·+·)) a b
def rScale (a : RMat) (h : ℝ) : RMat := a.map (fun row => row.map (·*h))
def rDiv (a : RMat) (n : ℝ) : RMat := a.map (fun row => row.map (·/n))

private theorem zip_rel {α β γ δ ε ζ : Type*} {R : α → β → Prop}
    {S : γ → δ → Prop} {T : ε → ζ → Prop}
    (f : α → γ → ε) (g : β → δ → ζ)
    (h : ∀ {a b c d}, R a b → S c d → T (f a c) (g b d))
    {a : List α} {b : List β} {c : List γ} {d : List δ}
    (hab : List.Forall₂ R a b) (hcd : List.Forall₂ S c d) :
    List.Forall₂ T (List.zipWith f a c) (List.zipWith g b d) := by
  induction hab generalizing c d with
  | nil => exact .nil
  | cons hx hxs ih =>
    cases hcd with
    | nil => exact .nil
    | cons hy hys => exact .cons (h hx hy) (ih hys)

private theorem map_rel {α β γ δ : Type*} {R : α → β → Prop} {S : γ → δ → Prop}
    (f : α → γ) (g : β → δ) (h : ∀ {a b}, R a b → S (f a) (g b))
    {a : List α} {b : List β} (hab : List.Forall₂ R a b) :
    List.Forall₂ S (a.map f) (b.map g) := by
  induction hab with
  | nil => exact .nil
  | cons hx hxs ih => exact .cons (h hx) ih

private theorem fold_add_rel {a : Iv} {x : ℝ} {as : List Iv} {xs : List ℝ}
    (ha : Contains FloquetV45.S a x) (hs : VecRel as xs) :
    Contains FloquetV45.S (as.foldl FloquetV45.add a) (xs.foldl (·+·) x) := by
  induction hs generalizing a x with
  | nil => exact ha
  | cons hy hys ih => exact ih (addI_sound ha hy)

theorem dot_rel {a b : FloquetV45.Vec} {x y : RVec}
    (ha : VecRel a x) (hb : VecRel b y) : Contains FloquetV45.S (FloquetV45.dot a b) (rDot x y) := by
  have hm : List.Forall₂ (Contains FloquetV45.S)
      (List.zipWith FloquetV45.mul a b) (List.zipWith (·*·) x y) :=
    zip_rel (R := Contains FloquetV45.S) (S := Contains FloquetV45.S)
      (T := Contains FloquetV45.S) FloquetV45.mul (·*·)
      (fun h₁ h₂ => mulI_sound (by decide : 0 < FloquetV45.S) h₁ h₂) ha hb
  have hz : Contains FloquetV45.S (0,0) 0 := by simp [Contains]
  exact fold_add_rel hz hm

private theorem at_rel {a : FloquetV45.Vec} {x : RVec} (ha : VecRel a x) (i : ℕ) :
    Contains FloquetV45.S (FloquetV45.atV a i) ((x[i]?).getD 0) := by
  induction ha generalizing i with
  | nil => simp [FloquetV45.atV, Contains]
  | cons hx hxs ih =>
    cases i with
    | zero => exact hx
    | succ i => exact ih i

theorem col_rel {a : FloquetV45.Mat} {x : RMat} (ha : MatRel a x) (j : ℕ) :
    VecRel (FloquetV45.col a j) (rCol x j) := by
  exact map_rel (R := VecRel) (S := Contains FloquetV45.S)
    (fun row => FloquetV45.atV row j) (fun row => (row[j]?).getD 0) (fun h => at_rel h j) ha

theorem mul_rel {a b : FloquetV45.Mat} {x y : RMat} (ha : MatRel a x) (hb : MatRel b y) :
    MatRel (FloquetV45.mm a b) (rMul x y) := by
  apply map_rel _ _ _ ha
  intro row xs hr
  exact .cons (dot_rel hr (col_rel hb 0))
    (.cons (dot_rel hr (col_rel hb 1)) (.cons (dot_rel hr (col_rel hb 2)) .nil))

theorem add_rel {a b : FloquetV45.Mat} {x y : RMat} (ha : MatRel a x) (hb : MatRel b y) :
    MatRel (FloquetV45.ma a b) (rAdd x y) := by
  exact zip_rel (R := VecRel) (S := VecRel) (T := VecRel)
    (List.zipWith FloquetV45.add) (List.zipWith (·+·))
    (fun hab hcd => zip_rel (R := Contains FloquetV45.S) (S := Contains FloquetV45.S)
      (T := Contains FloquetV45.S) FloquetV45.add (·+·) (fun h₁ h₂ => addI_sound h₁ h₂) hab hcd)
    ha hb

theorem scale_rel {a : FloquetV45.Mat} {x : RMat} {h : Iv} {z : ℝ}
    (ha : MatRel a x) (hh : Contains FloquetV45.S h z) :
    MatRel (FloquetV45.ms a h) (rScale x z) := by
  apply map_rel _ _ _ ha
  intro row xs hr
  exact map_rel _ _ (fun hx => mulI_sound (by decide : 0 < FloquetV45.S) hx hh) hr

theorem div_rel {a : FloquetV45.Mat} {x : RMat} {n : ℤ} (hn : 0 < n)
    (ha : MatRel a x) : MatRel (FloquetV45.md a n) (rDiv x (n:ℝ)) := by
  apply map_rel _ _ _ ha
  intro row xs hr
  exact map_rel _ _ (fun hx => divN_sound hn hx) hr

def rHorner (a : List RMat) (h : ℝ) : RMat :=
  match a.reverse with
  | [] => []
  | x :: xs => xs.foldl (fun acc v => rAdd v (rScale acc h)) x

private theorem fold_horner_rel {a : FloquetV45.Mat} {x : RMat} {as : List FloquetV45.Mat}
    {xs : List RMat} {h : Iv} {z : ℝ} (ha : MatRel a x)
    (hs : List.Forall₂ MatRel as xs) (hh : Contains FloquetV45.S h z) :
    MatRel (as.foldl (fun acc v => FloquetV45.ma v (FloquetV45.ms acc h)) a)
      (xs.foldl (fun acc v => rAdd v (rScale acc z)) x) := by
  induction hs generalizing a x with
  | nil => exact ha
  | cons hy hys ih => exact ih (add_rel hy (scale_rel ha hh))

theorem hornerM_rel {a : List FloquetV45.Mat} {x : List RMat} {h : Iv} {z : ℝ}
    (ha : List.Forall₂ MatRel a x) (hh : Contains FloquetV45.S h z) :
    MatRel (FloquetV45.hornerM a h) (rHorner x z) := by
  have hr := List.rel_reverse ha
  unfold FloquetV45.hornerM rHorner
  cases he : a.reverse with
  | nil =>
    have hx : x.reverse = [] := by simpa [he] using (List.Forall₂.length_eq hr).symm
    simp [hx, MatRel]
  | cons v vs =>
    cases hx : x.reverse with
    | nil => simp [he, hx] at hr
    | cons y ys =>
      rw [he, hx] at hr
      cases hr with
      | cons hv hvs => exact fold_horner_rel hv hvs hh

def rZero : RMat := [[0,0,0],[0,0,0],[0,0,0]]
def rAt (a : List RMat) (i : ℕ) : RMat := (a[i]?).getD rZero

private theorem zero_rel : MatRel FloquetV45.zeroM rZero := by
  simp [MatRel, VecRel, FloquetV45.zeroM, rZero, Contains, FloquetV45.q]

private theorem get_rel {α β : Type*} {R : α → β → Prop} {a : List α} {b : List β}
    {x : α} {y : β} (hab : List.Forall₂ R a b) (hxy : R x y) (i : ℕ) :
    R ((a[i]?).getD x) ((b[i]?).getD y) := by
  induction hab generalizing i with
  | nil => exact hxy
  | cons h hs ih =>
    cases i with
    | zero => exact h
    | succ i => exact ih i

private theorem fold_var_rel {J V : List FloquetV45.Mat} {j v : List RMat}
    (hj : List.Forall₂ MatRel J j) (hv : List.Forall₂ MatRel V v)
    (k : ℕ) (ks : List ℕ) {a : FloquetV45.Mat} {x : RMat} (ha : MatRel a x) :
    MatRel (ks.foldl (fun acc i => FloquetV45.ma acc
      (FloquetV45.mm (FloquetV45.atM J i) (FloquetV45.atM V (k-i)))) a)
      (ks.foldl (fun acc i => rAdd acc (rMul (rAt j i) (rAt v (k-i)))) x) := by
  induction ks generalizing a x with
  | nil => exact ha
  | cons i is ih =>
    exact ih (add_rel ha (mul_rel (get_rel hj zero_rel i) (get_rel hv zero_rel (k-i))))

def rVarNext (j v : List RMat) (k : ℕ) : RMat :=
  rDiv ((List.range (k+1)).foldl (fun acc i =>
    rAdd acc (rMul (rAt j i) (rAt v (k-i)))) rZero) (Int.ofNat (k+1) : ℝ)

theorem varStep_rel {J V : List FloquetV45.Mat} {j v : List RMat}
    (hj : List.Forall₂ MatRel J j) (hv : List.Forall₂ MatRel V v) (k : ℕ)
    (hk : FloquetV45.varStep J V k = true) :
    MatRel (FloquetV45.atM V (k+1)) (rVarNext j v k) := by
  have he : FloquetV45.atM V (k+1) = FloquetV45.md
      ((List.range (k+1)).foldl (fun acc i => FloquetV45.ma acc
        (FloquetV45.mm (FloquetV45.atM J i) (FloquetV45.atM V (k-i)))) FloquetV45.zeroM)
      (Int.ofNat (k+1)) := by
    exact eq_of_beq hk
  rw [he]
  exact div_rel (by
    change (0:ℤ) < ((k+1:ℕ):ℤ)
    exact_mod_cast Nat.zero_lt_succ k)
    (fold_var_rel hj hv k (List.range (k+1)) zero_rel)

private theorem coeff_ode_local {f f' : ℝ → ℝ} {s : Set ℝ} (hs : IsOpen s)
    {t : ℝ} (ht : t ∈ s) (h : ∀ x ∈ s, HasDerivAt f (f' x) x) (n : ℕ) :
    coeff f' n t = (n+1:ℕ) * coeff f (n+1) t := by
  have he : deriv f =ᶠ[𝓝 t] f' := (hs.eventually_mem ht).mono fun x hx => (h x hx).deriv
  have hc : coeff (deriv f) n t = coeff f' n t := by
    unfold coeff
    rw [he.iteratedDeriv_eq n]
  exact hc.symm.trans (coeff_deriv f n t)

theorem coeff_variation_on {ι : Type*} [Fintype ι] (f : ι → ℝ → ℝ)
    (J : ι → ι → ℝ → ℝ) {s : Set ℝ} (hs : IsOpen s) {t : ℝ} (ht : t ∈ s)
    (h : ∀ i x, x ∈ s → HasDerivAt (f i) (∑ j, J i j x * f j x) x)
    {n : ℕ} (hf : ∀ j, ContDiffAt ℝ n (f j) t)
    (hJ : ∀ i j, ContDiffAt ℝ n (J i j) t) (i : ι) :
    ((n+1:ℕ):ℝ) * coeff (f i) (n+1) t =
      ∑ j, ∑ k ∈ Finset.range (n+1), coeff (J i j) k t * coeff (f j) (n-k) t := by
  classical
  calc
    _ = coeff (fun x => ∑ j, J i j x * f j x) n t :=
      (coeff_ode_local hs ht (h i) n).symm
    _ = ∑ j, coeff (fun x => J i j x * f j x) n t :=
      coeff_sum Finset.univ _ (by intro j _; exact (hJ i j).mul (hf j))
    _ = _ := by
      apply Finset.sum_congr rfl
      intro j _
      exact coeff_mul (hJ i j) (hf j)

#print axioms dot_rel
#print axioms mul_rel
#print axioms add_rel
#print axioms scale_rel
#print axioms div_rel
#print axioms hornerM_rel
#print axioms varStep_rel
#print axioms coeff_variation_on
end
end FloquetBridge
end
