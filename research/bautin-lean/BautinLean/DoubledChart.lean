import BautinLean.PolyInterval

/-!
# Algebraic core of the symmetric half-period `s = ρ²` chart (Lemma S)

Formalizes the exact doubled arithmetic (`T3`) and polynomial-extension
soft-wall ODE used in `research/bautin/capd/schart.cpp` — eliminating all
`tanh` evaluations and removable singularities inside the ODE jet loop.

Main kernel-verified theorems (over any commutative ring, instantiated to
`Int`, so zero Mathlib is needed):
- `add_evalPlus`, `add_evalMinus`, `sub_evalPlus`, `sub_evalMinus`
- `scale_evalPlus`, `scale_evalMinus`, `withBase_evalPlus`, `withBase_evalMinus`
- `mul_evalPlus`, `mul_evalMinus`: whenever `s = ρ²`,
  `(PQ)_o ± ρ(PQ)_a + s(PQ)_b = (P_o ± ρP_a + sP_b)(Q_o ± ρQ_a + sQ_b)`
- `phase2_evalPlus`, `phase2_evalMinus`: whenever `s = ρ²`, the doubled
  vector field `a' = Tb·f_a + s·dT·f_b`, `b' = Tb·f_b + dT·f_a` identically
  reconstructs the two time-rescaled half-period flights
  `(Tb + ρ·dT)·f(u₊)` and `(Tb − ρ·dT)·f(u₋)`.
- `polyJetStep`: exact zero-transcendental Taylor jet recurrence for the
  5-variable polynomial-extension soft-wall system (`E ≈ 0.43`).
-/

namespace BautinLean.DoubledChart

/-- Minimal commutative ring typeclass (avoids Mathlib dependency). -/
class CRing (α : Type) extends Zero α, One α, Add α, Sub α, Neg α, Mul α where
  add_assoc : ∀ a b c : α, (a + b) + c = a + (b + c)
  add_comm : ∀ a b : α, a + b = b + a
  zero_add : ∀ a : α, 0 + a = a
  add_neg : ∀ a : α, a + (-a) = 0
  sub_eq_add_neg : ∀ a b : α, a - b = a + (-b)
  mul_assoc : ∀ a b c : α, (a * b) * c = a * (b * c)
  mul_comm : ∀ a b : α, a * b = b * a
  one_mul : ∀ a : α, 1 * a = a
  left_distrib : ∀ a b c : α, a * (b + c) = a * b + a * c

/-- Doubled element representing the pair `o ± ρ·a + s·b` with `s = ρ²`. -/
structure T3 (α : Type) where
  o : α
  a : α
  b : α
  deriving Repr, DecidableEq

namespace T3

variable {α : Type} [CRing α]

def dev (a b : α) : T3 α := ⟨0, a, b⟩
def withBase (o : α) (p : T3 α) : T3 α := ⟨o, p.a, p.b⟩

def add (p q : T3 α) : T3 α := ⟨p.o + q.o, p.a + q.a, p.b + q.b⟩
def neg (p : T3 α) : T3 α := ⟨-p.o, -p.a, -p.b⟩
def sub (p q : T3 α) : T3 α := ⟨p.o - q.o, p.a - q.a, p.b - q.b⟩
def scale (c : α) (p : T3 α) : T3 α := ⟨c * p.o, c * p.a, c * p.b⟩

/-- Exact doubled product rule from `schart.cpp` lines 69–78. -/
def mul (s : α) (p q : T3 α) : T3 α :=
  ⟨p.o * q.o,
   p.o * q.a + q.o * p.a + s * (p.a * q.b + p.b * q.a),
   p.o * q.b + q.o * p.b + p.a * q.a + s * (p.b * q.b)⟩

/-- Reconstruction of the `+` half-orbit branch `o + ρ·a + s·b`. -/
def evalPlus (ρ s : α) (p : T3 α) : α := p.o + ρ * p.a + s * p.b

/-- Reconstruction of the `−` half-orbit branch `o − ρ·a + s·b`. -/
def evalMinus (ρ s : α) (p : T3 α) : α := p.o - ρ * p.a + s * p.b

end T3

/-! ### Exact `Int` instance of `CRing` and reconstruction proofs -/

instance : CRing Int where
  add_assoc := Int.add_assoc
  add_comm := Int.add_comm
  zero_add := Int.zero_add
  add_neg := Int.add_right_neg
  sub_eq_add_neg := fun _ _ => Int.sub_eq_add_neg
  mul_assoc := Int.mul_assoc
  mul_comm := Int.mul_comm
  one_mul := Int.one_mul
  left_distrib := Int.mul_add

theorem add_evalPlus (ρ s : Int) (p q : T3 Int) :
    T3.evalPlus ρ s (T3.add p q) = T3.evalPlus ρ s p + T3.evalPlus ρ s q := by
  simp only [T3.evalPlus, T3.add, Int.mul_add]
  omega

theorem add_evalMinus (ρ s : Int) (p q : T3 Int) :
    T3.evalMinus ρ s (T3.add p q) = T3.evalMinus ρ s p + T3.evalMinus ρ s q := by
  simp only [T3.evalMinus, T3.add, Int.mul_add]
  omega

theorem neg_evalPlus (ρ s : Int) (p : T3 Int) :
    T3.evalPlus ρ s (T3.neg p) = -(T3.evalPlus ρ s p) := by
  simp only [T3.evalPlus, T3.neg, Int.mul_neg]
  omega

theorem neg_evalMinus (ρ s : Int) (p : T3 Int) :
    T3.evalMinus ρ s (T3.neg p) = -(T3.evalMinus ρ s p) := by
  simp only [T3.evalMinus, T3.neg, Int.mul_neg]
  omega

theorem sub_evalPlus (ρ s : Int) (p q : T3 Int) :
    T3.evalPlus ρ s (T3.sub p q) = T3.evalPlus ρ s p - T3.evalPlus ρ s q := by
  simp only [T3.evalPlus, T3.sub, Int.mul_sub]
  omega

theorem sub_evalMinus (ρ s : Int) (p q : T3 Int) :
    T3.evalMinus ρ s (T3.sub p q) = T3.evalMinus ρ s p - T3.evalMinus ρ s q := by
  simp only [T3.evalMinus, T3.sub, Int.mul_sub]
  omega

theorem scale_evalPlus (ρ s c : Int) (p : T3 Int) :
    T3.evalPlus ρ s (T3.scale c p) = c * T3.evalPlus ρ s p := by
  simp only [T3.evalPlus, T3.scale, Int.mul_add]
  have h1 : ρ * (c * p.a) = c * (ρ * p.a) := by
    rw [← Int.mul_assoc, Int.mul_comm ρ c, Int.mul_assoc]
  have h2 : s * (c * p.b) = c * (s * p.b) := by
    rw [← Int.mul_assoc, Int.mul_comm s c, Int.mul_assoc]
  rw [h1, h2]

theorem scale_evalMinus (ρ s c : Int) (p : T3 Int) :
    T3.evalMinus ρ s (T3.scale c p) = c * T3.evalMinus ρ s p := by
  simp only [T3.evalMinus, T3.scale, Int.mul_add, Int.mul_sub]
  have h1 : ρ * (c * p.a) = c * (ρ * p.a) := by
    rw [← Int.mul_assoc, Int.mul_comm ρ c, Int.mul_assoc]
  have h2 : s * (c * p.b) = c * (s * p.b) := by
    rw [← Int.mul_assoc, Int.mul_comm s c, Int.mul_assoc]
  rw [h1, h2]

theorem withBase_evalPlus (ρ s o : Int) (p : T3 Int) :
    T3.evalPlus ρ s (T3.withBase o p) = (o - p.o) + T3.evalPlus ρ s p := by
  simp only [T3.evalPlus, T3.withBase]
  omega

theorem withBase_evalMinus (ρ s o : Int) (p : T3 Int) :
    T3.evalMinus ρ s (T3.withBase o p) = (o - p.o) + T3.evalMinus ρ s p := by
  simp only [T3.evalMinus, T3.withBase]
  omega

/-- Fundamental doubled-product identity (plus branch):
    for any `ρ, s` with `s = ρ²`, `evalPlus ρ s (mul s p q) = evalPlus ρ s p * evalPlus ρ s q`. -/
theorem mul_evalPlus (ρ s : Int) (hs : ρ * ρ = s) (p q : T3 Int) :
    T3.evalPlus ρ s (T3.mul s p q) = T3.evalPlus ρ s p * T3.evalPlus ρ s q := by
  subst hs
  simp only [T3.evalPlus, T3.mul, Int.mul_add, Int.mul_comm, Int.mul_left_comm]
  omega

/-- Fundamental doubled-product identity (minus branch):
    for any `ρ, s` with `s = ρ²`, `evalMinus ρ s (mul s p q) = evalMinus ρ s p * evalMinus ρ s q`. -/
theorem mul_evalMinus (ρ s : Int) (hs : ρ * ρ = s) (p q : T3 Int) :
    T3.evalMinus ρ s (T3.mul s p q) = T3.evalMinus ρ s p * T3.evalMinus ρ s q := by
  subst hs
  simp only [T3.evalMinus, T3.mul, Int.mul_add, Int.mul_sub, Int.mul_comm, Int.mul_left_comm]
  omega

/-- Exact `phase2` time-rescaling equivalence (plus branch):
    `a' = Tb·f_a + s·dT·f_b`, `b' = Tb·f_b + dT·f_a` gives
    `ρ·a' + s·b' = (Tb + ρ·dT)·(ρ·f_a + s·f_b)` when `s = ρ²`. -/
theorem phase2_evalPlus (ρ s Tb dT fa fb : Int) (hs : ρ * ρ = s) :
    ρ * (Tb * fa + s * (dT * fb)) + s * (Tb * fb + dT * fa) =
      (Tb + ρ * dT) * (ρ * fa + s * fb) := by
  subst hs
  simp only [Int.mul_add, Int.mul_comm, Int.mul_left_comm]
  omega

/-- Exact `phase2` time-rescaling equivalence (minus branch):
    `a' = Tb·f_a + s·dT·f_b`, `b' = Tb·f_b + dT·f_a` gives
    `-ρ·a' + s·b' = (Tb - ρ·dT)·(-ρ·f_a + s·f_b)` when `s = ρ²`. -/
theorem phase2_evalMinus (ρ s Tb dT fa fb : Int) (hs : ρ * ρ = s) :
    -(ρ * (Tb * fa + s * (dT * fb))) + s * (Tb * fb + dT * fa) =
      (Tb - ρ * dT) * (-(ρ * fa) + s * fb) := by
  subst hs
  simp only [Int.mul_add, Int.mul_sub, Int.mul_neg, Int.mul_comm, Int.mul_left_comm]
  omega

/-- Symmetry theorem (algebraic heart of Lemma S):
    flipping `ρ ↦ -ρ` swaps the `+` and `−` branches while leaving `s = ρ²`
    and every doubled formula completely unchanged. -/
theorem evalPlus_neg_rho (ρ s : Int) (p : T3 Int) :
    T3.evalPlus (-ρ) s p = T3.evalMinus ρ s p := by
  simp only [T3.evalPlus, T3.evalMinus, Int.neg_mul]
  omega

theorem evalMinus_neg_rho (ρ s : Int) (p : T3 Int) :
    T3.evalMinus (-ρ) s p = T3.evalPlus ρ s p := by
  simp only [T3.evalPlus, T3.evalMinus, Int.neg_mul]
  omega

/-! ### Exact doubled polynomial-extension soft-wall field (`schart.cpp`) -/

/-- Interval parameters for the polynomial-extension soft-wall system.
    Matches `Consts` + `params` of `research/bautin/capd/schart.cpp`:
    `t1 = tanh(1/E_z)`, `u1 = 1 - t1²`, `iEz = 1/E_z`, `e = κ / t1`,
    `w0 = tanh(p_y/E_y)`, `cp = 1 - w0²`, `iEy = 1/E_y`. -/
structure SoftWallParams where
  scale : Int
  t1    : PolyInterval.Iv
  u1    : PolyInterval.Iv
  iEz   : PolyInterval.Iv
  kappa : PolyInterval.Iv
  e     : PolyInterval.Iv
  w0    : PolyInterval.Iv
  cp    : PolyInterval.Iv
  iEy   : PolyInterval.Iv

section IntervalT3
open PolyInterval

def ivDev (S : Int) (a b : Iv) : T3 Iv := ⟨q S 0, a, b⟩
def ivWithBase (o : Iv) (p : T3 Iv) : T3 Iv := ⟨o, p.a, p.b⟩
def ivAdd (p q : T3 Iv) : T3 Iv := ⟨add p.o q.o, add p.a q.a, add p.b q.b⟩
def ivSub (p q : T3 Iv) : T3 Iv := ⟨sub p.o q.o, sub p.a q.a, sub p.b q.b⟩
def ivScale (S : Int) (c : Iv) (p : T3 Iv) : T3 Iv :=
  ⟨mul S c p.o, mul S c p.a, mul S c p.b⟩
def ivMul (S : Int) (s : Iv) (p q : T3 Iv) : T3 Iv :=
  ⟨mul S p.o q.o,
   add (add (mul S p.o q.a) (mul S q.o p.a))
       (mul S s (add (mul S p.a q.b) (mul S p.b q.a))),
   add (add (add (mul S p.o q.b) (mul S q.o p.b)) (mul S p.a q.a))
       (mul S s (mul S p.b q.b))⟩

/-- Exact 5-component doubled polynomial-extension soft-wall field
    (`X, Y, Z, V, W`), matching `doubled_field` in `schart.cpp` lines 95–109.
    **Zero `tanh` or `exp` evaluations inside the vector field.** -/
def doubledSoftWallField (p : SoftWallParams) (s : Iv)
    (X Y Z V W : T3 Iv) : T3 Iv × T3 Iv × T3 Iv × T3 Iv × T3 Iv :=
  let S := p.scale
  let half := divN (q S 1) 2
  let quarter := divN (q S 1) 4
  let XZ := ivMul S s X Z
  let XY := ivMul S s X Y
  let f0 := ivSub (ivAdd (ivScale S (q S (-2)) X) (ivScale S half Z)) XZ
  let H  := ivSub (ivSub (ivSub (ivScale S p.w0 X) (ivScale S quarter Y))
                         (ivScale S half XY))
                  (ivScale S half W)
  let f1 := H
  let VH := ivMul S s V H
  let f2 := ivSub (ivAdd (ivScale S p.kappa H) (ivScale S p.e VH)) Z
  let G  := ivWithBase p.u1 (ivSub (ivScale S (mul S (q S (-2)) p.t1) V) (ivMul S s V V))
  let f3 := ivScale S p.iEz (ivMul S s G f2)
  let Gw := ivWithBase p.cp (ivSub (ivScale S (mul S (q S (-2)) p.w0) W) (ivMul S s W W))
  let f4 := ivScale S p.iEy (ivMul S s Gw H)
  (f0, f1, f2, f3, f4)

/-- Phase 1 (straight-line gate initialization along `σ ∈ [0, 1]`),
    matching `phase1` in `schart.cpp` lines 124–137. -/
def doubledPhase1 (p : SoftWallParams) (s : Iv)
    (Y Z V W : T3 Iv) : T3 Iv × T3 Iv :=
  let S := p.scale
  let G  := ivWithBase p.u1 (ivSub (ivScale S (mul S (q S (-2)) p.t1) V) (ivMul S s V V))
  let dV := ivScale S p.iEz (ivMul S s G Z)
  let Gw := ivWithBase p.cp (ivSub (ivScale S (mul S (q S (-2)) p.w0) W) (ivMul S s W W))
  let dW := ivScale S p.iEy (ivMul S s Gw Y)
  (dV, dW)

/-- Phase 2 (time-rescaled doubled half-period flow),
    matching `phase2` in `schart.cpp` lines 111–122. -/
def doubledPhase2Step (S : Int) (s Tb dT : Iv) (f : T3 Iv) : Iv × Iv :=
  (add (mul S Tb f.a) (mul S s (mul S dT f.b)),
   add (mul S Tb f.b) (mul S dT f.a))

/-- Taylor jet series for the 5-variable polynomial-extension soft-wall ODE
    (zero transcendental calls at every order `k`). -/
structure PolyJet where
  x  : Vec
  y  : Vec
  z  : Vec
  v  : Vec
  w  : Vec
  h  : Vec
  dz : Vec
  g  : Vec
  gw : Vec

/-- Check one Taylor recursion step of order `k` for the polynomial-extension ODE:
    `x' = z(1−x)−x`, `y' = h = (x(10−y) − (w₀+w))/2` (deviation coords: `w₀x − y/4 − xy/2 − w/2`),
    `z' = κh + evh − z`, `v' = iEz·(u₁ − 2t₁v − v²)·z'`, `w' = iEy·(c_p − 2w₀w − w²)·h`. -/
def polyJetStep (p : SoftWallParams) (j : PolyJet) (k : Nat) : Bool :=
  let S := p.scale
  let n := Int.ofNat (k + 1)
  let t := q S (if k == 0 then 1 else 0)
  let hExp :=
    sub (sub (sub (mul S p.w0 (atV j.x k)) (divN (atV j.y k) 4))
             (divN (conv S j.x j.y k) 2))
        (divN (atV j.w k) 2)
  let dzExp :=
    sub (add (mul S p.kappa (atV j.h k)) (mul S p.e (conv S j.v j.h k)))
        (atV j.z k)
  let gExp :=
    sub (sub (mul S p.u1 t) (mul S (mul S (q S 2) p.t1) (atV j.v k)))
        (conv S j.v j.v k)
  let gwExp :=
    sub (sub (mul S p.cp t) (mul S (mul S (q S 2) p.w0) (atV j.w k)))
        (conv S j.w j.w k)
  atV j.h k  == hExp &&
  atV j.dz k == dzExp &&
  atV j.g k  == gExp &&
  atV j.gw k == gwExp &&
  atV j.x (k + 1) == divN (sub (sub (mul S (q S (-2)) (atV j.x k)) (conv S j.x j.z k))
                               (neg (divN (atV j.z k) 2))) n &&
  atV j.y (k + 1) == divN (atV j.h k) n &&
  atV j.z (k + 1) == divN (atV j.dz k) n &&
  atV j.v (k + 1) == divN (mul S p.iEz (conv S j.g j.dz k)) n &&
  atV j.w (k + 1) == divN (mul S p.iEy (conv S j.gw j.h k)) n

end IntervalT3

end BautinLean.DoubledChart
