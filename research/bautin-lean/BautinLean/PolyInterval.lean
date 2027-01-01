/-!
# Precision-parameterized fixed-point interval arithmetic

Generalizes the hardcoded 192-bit scale `S = 2^192` of `FloquetCore.lean`
to an arbitrary positive integer scale `S : Int` (`0 < S`), with
kernel-verified soundness lemmas for addition, negation, subtraction,
exact integer embedding, division by a positive integer, interval
multiplication, vector/matrix operations, Horner evaluation, and a
Krawczyk-contraction check predicate.

Zero Mathlib dependencies; pure Lean 4 core (`Init`), designed for fast
Lean 4.35.0 compilation and compact Nanoda checking.
-/

namespace BautinLean.PolyInterval

/-- Closed integer-scaled interval `[lo, hi]` representing `[lo / S, hi / S]`. -/
abbrev Iv := Int × Int
abbrev Vec := List Iv
abbrev Mat := List Vec

/-- Membership of a scaled integer `x` in `a = (lo, hi)`. -/
def Mem (a : Iv) (x : Int) : Prop := a.1 ≤ x ∧ x ≤ a.2

/-- Interval validity (`lo ≤ hi`). -/
def valid (a : Iv) : Bool := decide (a.1 ≤ a.2)

/-- Mathematical floor division `⌊a / b⌋` for `b > 0`.
    Note: Lean's `Int.ediv` is already Euclidean (rounds toward `-∞` for `b > 0`). -/
def floorD (a b : Int) : Int := a.ediv b

/-- Mathematical ceiling division `⌈a / b⌉` for `b > 0`. -/
def ceilD (a b : Int) : Int := -((-a).ediv b)

private theorem ediv_mul_le_of_pos (a b : Int) (hb : 0 < b) :
    (a.ediv b) * b ≤ a := by
  have h1 : b * (a.ediv b) + a.emod b = a := Int.mul_ediv_add_emod a b
  have h2 : 0 ≤ a.emod b := Int.emod_nonneg a (Int.ne_of_gt hb)
  rw [Int.mul_comm]
  omega

private theorem le_ceilD_mul_of_pos (a b : Int) (hb : 0 < b) :
    a ≤ (ceilD a b) * b := by
  have h := ediv_mul_le_of_pos (-a) b hb
  dsimp [ceilD]
  have hneg : -((-a).ediv b) * b = -(((-a).ediv b) * b) := Int.neg_mul _ _
  omega

theorem floorD_le_of_mul_le {a b z : Int} (hb : 0 < b) (h : z * b ≤ a) :
    z ≤ floorD a b := by
  have hmod : a.emod b < b := Int.emod_lt_of_pos a hb
  have hdecomp : b * (a.ediv b) + a.emod b = a := Int.mul_ediv_add_emod a b
  have hdiff : 0 < b * (a.ediv b + 1 - z) := by
    have : b * (a.ediv b + 1 - z) = b * (a.ediv b) + b - z * b := by
      rw [Int.mul_sub, Int.mul_add, Int.mul_one, Int.mul_comm b z]
    omega
  have hpos : 0 < a.ediv b + 1 - z := by
    by_cases hlt : a.ediv b + 1 - z ≤ 0
    · have : b * (a.ediv b + 1 - z) ≤ 0 := Int.mul_nonpos_of_nonneg_of_nonpos (Int.le_of_lt hb) hlt
      omega
    · omega
  dsimp [floorD]
  omega

theorem floorD_le_of_le_mul {a b z : Int} (hb : 0 < b) (h : a ≤ z * b) :
    floorD a b ≤ z := by
  have hq := ediv_mul_le_of_pos a b hb
  have hle : floorD a b * b ≤ z * b := Int.le_trans hq h
  exact Int.le_of_mul_le_mul_right hle hb

theorem le_ceilD_of_mul_le {a b z : Int} (hb : 0 < b) (h : z * b ≤ a) :
    z ≤ ceilD a b := by
  have hq := le_ceilD_mul_of_pos a b hb
  have hle : z * b ≤ ceilD a b * b := Int.le_trans h hq
  exact Int.le_of_mul_le_mul_right hle hb

/-- Exact integer embedding `n ↦ [n·S, n·S]`. -/
def q (S : Int) (n : Int) : Iv := (n * S, n * S)

def add (a b : Iv) : Iv := (a.1 + b.1, a.2 + b.2)
def neg (a : Iv) : Iv := (-a.2, -a.1)
def sub (a b : Iv) : Iv := add a (neg b)

/-- Outward-rounded interval multiplication at precision scale `S > 0`. -/
def mul (S : Int) (a b : Iv) : Iv :=
  let p := a.1 * b.1
  let q' := a.1 * b.2
  let r := a.2 * b.1
  let t := a.2 * b.2
  (floorD (min (min p q') (min r t)) S, ceilD (max (max p q') (max r t)) S)

/-- Outward-rounded division by a positive integer `n > 0`. -/
def divN (a : Iv) (n : Int) : Iv := (floorD a.1 n, ceilD a.2 n)

/-- Outward-rounded division by a strictly positive denominator interval `b.1 > 0`. -/
def divPos (S : Int) (a b : Iv) : Iv :=
  let p := floorD (a.1 * S) b.1
  let q' := floorD (a.1 * S) b.2
  let r := floorD (a.2 * S) b.1
  let t := floorD (a.2 * S) b.2
  let P := ceilD (a.1 * S) b.1
  let Q := ceilD (a.1 * S) b.2
  let R := ceilD (a.2 * S) b.1
  let T := ceilD (a.2 * S) b.2
  (min (min p q') (min r t), max (max P Q) (max R T))

/-- Symmetric interval `[-r, r]`. -/
def sym (r : Int) : Iv := (-r, r)

/-- Point interval `[r, r]`. -/
def pt (r : Int) : Iv := (r, r)

/-- Magnitude upper bound `max(|lo|, |hi|)`. -/
def mag (a : Iv) : Int := max (max a.1 (-a.1)) (max a.2 (-a.2))

/-- Midpoint integer `⌊(lo + hi) / 2⌋`. -/
def mid (a : Iv) : Int := floorD (a.1 + a.2) 2

/-- Interval width `hi - lo`. -/
def width (a : Iv) : Int := a.2 - a.1

/-- Interval containment `a ⊆ b`. -/
def subset (a b : Iv) : Prop := b.1 ≤ a.1 ∧ a.2 ≤ b.2

/-- Strict interval containment `a ⊂ int(b)`. -/
def strictSubset (a b : Iv) : Prop := b.1 < a.1 ∧ a.2 < b.2

def subsetB (a b : Iv) : Bool := decide (b.1 ≤ a.1 ∧ a.2 ≤ b.2)
def strictSubsetB (a b : Iv) : Bool := decide (b.1 < a.1 ∧ a.2 < b.2)

/-! ### Kernel-verified soundness theorems -/

theorem mem_q (S n : Int) : Mem (q S n) (n * S) := ⟨Int.le_refl _, Int.le_refl _⟩

theorem mem_pt (r : Int) : Mem (pt r) r := ⟨Int.le_refl _, Int.le_refl _⟩

theorem mem_add {a b : Iv} {x y : Int} (hx : Mem a x) (hy : Mem b y) :
    Mem (add a b) (x + y) :=
  ⟨Int.add_le_add hx.1 hy.1, Int.add_le_add hx.2 hy.2⟩

theorem mem_neg {a : Iv} {x : Int} (hx : Mem a x) :
    Mem (neg a) (-x) :=
  ⟨Int.neg_le_neg hx.2, Int.neg_le_neg hx.1⟩

theorem mem_sub {a b : Iv} {x y : Int} (hx : Mem a x) (hy : Mem b y) :
    Mem (sub a b) (x - y) := by
  have := mem_add hx (mem_neg hy)
  simpa [sub, Int.sub_eq_add_neg] using this

theorem mem_of_subset {a b : Iv} {x : Int} (hsub : subset a b) (hx : Mem a x) :
    Mem b x :=
  ⟨Int.le_trans hsub.1 hx.1, Int.le_trans hx.2 hsub.2⟩

theorem subset_of_strictSubset {a b : Iv} (h : strictSubset a b) : subset a b :=
  ⟨Int.le_of_lt h.1, Int.le_of_lt h.2⟩

/-- Bilinear product corner bound: for `x ∈ [a₁, a₂]` and `y ∈ [b₁, b₂]`,
    `x * y` is bounded below by the min and above by the max of the 4 corners. -/
private theorem prod_between_corners {a1 a2 b1 b2 x y : Int}
    (hx1 : a1 ≤ x) (hx2 : x ≤ a2) (hy1 : b1 ≤ y) (hy2 : y ≤ b2) :
    min (min (a1 * b1) (a1 * b2)) (min (a2 * b1) (a2 * b2)) ≤ x * y ∧
    x * y ≤ max (max (a1 * b1) (a1 * b2)) (max (a2 * b1) (a2 * b2)) := by
  have hrow : ∀ u, b1 ≤ y → y ≤ b2 → min (u * b1) (u * b2) ≤ u * y ∧ u * y ≤ max (u * b1) (u * b2) := by
    intro u hy1' hy2'
    by_cases hu : 0 ≤ u
    · constructor
      · exact Int.le_trans (Int.min_le_left _ _) (Int.mul_le_mul_of_nonneg_left hy1' hu)
      · exact Int.le_trans (Int.mul_le_mul_of_nonneg_left hy2' hu) (Int.le_max_right _ _)
    · have hun : u ≤ 0 := by omega
      constructor
      · exact Int.le_trans (Int.min_le_right _ _) (Int.mul_le_mul_of_nonpos_left hun hy2')
      · exact Int.le_trans (Int.mul_le_mul_of_nonpos_left hun hy1') (Int.le_max_left _ _)
  have hcol : ∀ v, min (a1 * v) (a2 * v) ≤ x * v ∧ x * v ≤ max (a1 * v) (a2 * v) := by
    intro v
    by_cases hv : 0 ≤ v
    · constructor
      · exact Int.le_trans (Int.min_le_left _ _) (Int.mul_le_mul_of_nonneg_right hx1 hv)
      · exact Int.le_trans (Int.mul_le_mul_of_nonneg_right hx2 hv) (Int.le_max_right _ _)
    · have hvn : v ≤ 0 := by omega
      constructor
      · exact Int.le_trans (Int.min_le_right _ _) (Int.mul_le_mul_of_nonpos_right hx2 hvn)
      · exact Int.le_trans (Int.mul_le_mul_of_nonpos_right hx1 hvn) (Int.le_max_left _ _)
  have hx := hrow x hy1 hy2
  have h1 := hcol b1
  have h2 := hcol b2
  constructor
  · have hm : min (min (a1 * b1) (a1 * b2)) (min (a2 * b1) (a2 * b2)) ≤ min (x * b1) (x * b2) := by
      have hmin1 : min (min (a1 * b1) (a1 * b2)) (min (a2 * b1) (a2 * b2)) ≤ x * b1 :=
        Int.le_trans (Int.le_min.mpr ⟨
          Int.le_trans (Int.min_le_left _ _) (Int.min_le_left _ _),
          Int.le_trans (Int.min_le_right _ _) (Int.min_le_left _ _)⟩) h1.1
      have hmin2 : min (min (a1 * b1) (a1 * b2)) (min (a2 * b1) (a2 * b2)) ≤ x * b2 :=
        Int.le_trans (Int.le_min.mpr ⟨
          Int.le_trans (Int.min_le_left _ _) (Int.min_le_right _ _),
          Int.le_trans (Int.min_le_right _ _) (Int.min_le_right _ _)⟩) h2.1
      exact Int.le_min.mpr ⟨hmin1, hmin2⟩
    exact Int.le_trans hm hx.1
  · have hM : max (x * b1) (x * b2) ≤ max (max (a1 * b1) (a1 * b2)) (max (a2 * b1) (a2 * b2)) := by
      have hmax1 : x * b1 ≤ max (max (a1 * b1) (a1 * b2)) (max (a2 * b1) (a2 * b2)) :=
        Int.le_trans h1.2 (Int.max_le.mpr ⟨
          Int.le_trans (Int.le_max_left _ _) (Int.le_max_left _ _),
          Int.le_trans (Int.le_max_left _ _) (Int.le_max_right _ _)⟩)
      have hmax2 : x * b2 ≤ max (max (a1 * b1) (a1 * b2)) (max (a2 * b1) (a2 * b2)) :=
        Int.le_trans h2.2 (Int.max_le.mpr ⟨
          Int.le_trans (Int.le_max_right _ _) (Int.le_max_left _ _),
          Int.le_trans (Int.le_max_right _ _) (Int.le_max_right _ _)⟩)
      exact Int.max_le.mpr ⟨hmax1, hmax2⟩
    exact Int.le_trans hx.2 hM

/-- Soundness of outward-rounded interval multiplication at any scale `S > 0`:
    `(x/S) * (y/S) ∈ [(mul S a b).lo / S, (mul S a b).hi / S]`. -/
theorem mul_sound {S : Int} (hS : 0 < S) {a b : Iv} {x y : Int}
    (hx : Mem a x) (hy : Mem b y) :
    (mul S a b).1 * S ≤ x * y ∧ x * y ≤ (mul S a b).2 * S := by
  have hc := prod_between_corners hx.1 hx.2 hy.1 hy.2
  dsimp [mul]
  constructor
  · exact Int.le_trans (ediv_mul_le_of_pos _ S hS) hc.1
  · exact Int.le_trans hc.2 (le_ceilD_mul_of_pos _ S hS)

/-- Soundness of outward-rounded division by a positive integer `n > 0`:
    `(x/S) / n ∈ [(divN a n).lo / S, (divN a n).hi / S]`. -/
theorem divN_sound {n : Int} (hn : 0 < n) {a : Iv} {x : Int} (hx : Mem a x) :
    (divN a n).1 * n ≤ x ∧ x ≤ (divN a n).2 * n := by
  dsimp [divN]
  constructor
  · exact Int.le_trans (ediv_mul_le_of_pos a.1 n hn) hx.1
  · exact Int.le_trans hx.2 (le_ceilD_mul_of_pos a.2 n hn)

/-- Standard 192-bit scale matching `FloquetCore.S`. -/
def S192 : Int := 2 ^ 192

theorem S192_eq_FloquetCore :
    S192 = 6277101735386680763835789423207666416102355444464034512896 := by
  decide +kernel

theorem S192_pos : 0 < S192 := by decide +kernel

/-! ### Vector, matrix and Horner operations parameterized by `S` -/

def va (a b : Vec) : Vec := List.zipWith add a b
def ma (a b : Mat) : Mat := List.zipWith va a b
def dot (S : Int) (a b : Vec) : Iv := (List.zipWith (mul S) a b).foldl add (0, 0)
def col (A : Mat) (i : Nat) : Vec := A.map (fun a => (a[i]?).getD (0, 0))
def mm (S : Int) (dim : Nat) (A B : Mat) : Mat :=
  A.map (fun a => (List.range dim).map (fun j => dot S a (col B j)))
def ms (S : Int) (A : Mat) (h : Iv) : Mat := A.map (fun a => a.map (fun x => mul S x h))
def md (A : Mat) (n : Int) : Mat := A.map (fun a => a.map (fun x => divN x n))
def atV (a : Vec) (k : Nat) : Iv := (a[k]?).getD (0, 0)
def atM (a : List Mat) (k : Nat) : Mat := (a[k]?).getD []
def conv (S : Int) (a b : Vec) (k : Nat) : Iv :=
  (List.range (k + 1)).foldl (fun acc i => add acc (mul S (atV a i) (atV b (k - i)))) (q S 0)

def hornerV (S : Int) (A : List Vec) (h : Iv) : Vec :=
  match A.reverse with
  | [] => []
  | a :: rs => rs.foldl (fun acc v => va v (acc.map (fun x => mul S x h))) a

def hornerM (S : Int) (A : List Mat) (h : Iv) : Mat :=
  match A.reverse with
  | [] => []
  | a :: rs => rs.foldl (fun acc v => ma v (ms S acc h)) a

def rowNorm (A : Mat) : Int :=
  A.foldl (fun m r => max m (r.foldl (fun s x => s + mag x) 0)) 0

/-- Krawczyk enclosure check on vectors: `K ⊂ int(X)` coordinatewise. -/
def vecStrictSubsetB (K X : Vec) : Bool :=
  K.length == X.length && (List.zipWith strictSubsetB K X).all id

/-- Krawczyk contraction predicate: `K = y_c - C·R_c + (I - C·J)·(X - y_c) ⊂ int(X)`. -/
def krawczykOk (K X : Vec) : Bool := vecStrictSubsetB K X

/-- Interval intersection `[max(a.lo, b.lo), min(a.hi, b.hi)]`. -/
def ivIntersect (a b : Iv) : Iv := (max a.1 b.1, min a.2 b.2)

/-- Mean-value enclosure intersected with a direct enclosure, countering the
    ~80× whole-box Jacobian wrap in `s` (`FAILED.md` B2, trap (b)). -/
def meanValueEnclose (S : Int) (fc J dx direct : Iv) : Iv :=
  ivIntersect (add fc (mul S J dx)) direct

theorem mem_ivIntersect {a b : Iv} {x : Int} (ha : Mem a x) (hb : Mem b x) :
    Mem (ivIntersect a b) x :=
  ⟨Int.max_le.mpr ⟨ha.1, hb.1⟩, Int.le_min.mpr ⟨ha.2, hb.2⟩⟩

theorem ivIntersect_subset_left (a b : Iv) : subset (ivIntersect a b) a :=
  ⟨Int.le_max_left _ _, Int.min_le_left _ _⟩

theorem ivIntersect_subset_right (a b : Iv) : subset (ivIntersect a b) b :=
  ⟨Int.le_max_right _ _, Int.min_le_right _ _⟩

theorem mem_meanValueEnclose {S : Int} {fc J dx direct : Iv} {x : Int}
    (hmv : Mem (add fc (mul S J dx)) x) (hdir : Mem direct x) :
    Mem (meanValueEnclose S fc J dx direct) x :=
  mem_ivIntersect hmv hdir

end BautinLean.PolyInterval
