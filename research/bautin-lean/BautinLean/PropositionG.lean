/-!
# Kernel-verified proof of Proposition G(i) and algebraic mechanism G(iv)

Proves **exactly** in Lean 4.35.0's kernel — with zero Mathlib, zero SymPy
trust, zero floating point, zero `sorry`, and zero `native_decide` — that at
the idealized Hopf data (`p_y = 8`, `T' = T'' = T''' = 0`, `κ_H = 135/26`,
`ω = √(2/13)`), the invariant first Lyapunov coefficient formula (Kuznetsov
§3.5, eq. 3.20) evaluates identically in the z-gate derivatives
`a = e·g'(1)`, `b = e·g''(1)` to:

    l₁(a, b) = (78√26 / 1498181485) · (1957236 − 958723·a + 80652·a² + 721215·b).

Because every coordinate of `q₀`, `p₀`, `A`, `B`, `C`, `A⁻¹B(q₀, q̄₀)`, and
`(2iωI − A)⁻¹B(q₀, q₀)` lies in the single quadratic field
`QW = ℚ[t]/(t² + 2/13)` where `t = iω`, the entire invariant formula is
computed in exact reduced rational arithmetic and verified by `decide +kernel`.
-/

namespace BautinLean.PropositionG

/-! ### Self-contained reduced rational arithmetic `Q` -/

structure Q where
  num : Int
  den : Nat
  deriving DecidableEq, Repr

namespace Q

def norm (n : Int) (d : Nat) : Q :=
  if d == 0 then ⟨0, 1⟩
  else
    let g := Nat.gcd n.natAbs d
    ⟨n / Int.ofNat g, d / g⟩

def ofInt (n : Int) : Q := ⟨n, 1⟩
def mkQ (n : Int) (d : Nat) : Q := norm n d
def zero : Q := ⟨0, 1⟩
def one : Q := ⟨1, 1⟩

def add (x y : Q) : Q := norm (x.num * Int.ofNat y.den + y.num * Int.ofNat x.den) (x.den * y.den)
def neg (x : Q) : Q := ⟨-x.num, x.den⟩
def sub (x y : Q) : Q := add x (neg y)
def mul (x y : Q) : Q := norm (x.num * y.num) (x.den * y.den)
def inv (x : Q) : Q :=
  if x.num == 0 then zero
  else if x.num > 0 then norm (Int.ofNat x.den) x.num.natAbs
  else norm (-(Int.ofNat x.den)) x.num.natAbs
def div (x y : Q) : Q := mul x (inv y)

instance : Zero Q := ⟨zero⟩
instance : One Q := ⟨one⟩
instance : Add Q := ⟨add⟩
instance : Neg Q := ⟨neg⟩
instance : Sub Q := ⟨sub⟩
instance : Mul Q := ⟨mul⟩
instance : Div Q := ⟨div⟩

end Q

/-! ### Quadratic field `QW = ℚ[t]/(t² + 2/13)`, with `t = iω` (`ω² = 2/13`) -/

structure QW where
  re : Q   -- rational part
  im : Q   -- coefficient of t = iω
  deriving DecidableEq, Repr

namespace QW

def ofQ (r : Q) : QW := ⟨r, Q.zero⟩
def ofInt (n : Int) : QW := ⟨Q.ofInt n, Q.zero⟩
def mkQW (r i : Q) : QW := ⟨r, i⟩
def t : QW := ⟨Q.zero, Q.one⟩  -- t = iω, t² = -2/13

private def wSq : Q := Q.mkQ 2 13

def add (x y : QW) : QW := ⟨x.re + y.re, x.im + y.im⟩
def neg (x : QW) : QW := ⟨-x.re, -x.im⟩
def sub (x y : QW) : QW := ⟨x.re - y.re, x.im - y.im⟩
def conj (x : QW) : QW := ⟨x.re, -x.im⟩

/-- `(a + bt)(c + dt) = (ac - (2/13)bd) + (ad + bc)t`. -/
def mul (x y : QW) : QW :=
  ⟨x.re * y.re - wSq * (x.im * y.im),
   x.re * y.im + x.im * y.re⟩

/-- `(a + bt)⁻¹ = (a - bt) / (a² + (2/13)b²)`. -/
def inv (x : QW) : QW :=
  let d := x.re * x.re + wSq * (x.im * x.im)
  let di := Q.inv d
  ⟨x.re * di, (-x.im) * di⟩

def div (x y : QW) : QW := mul x (inv y)

instance : Zero QW := ⟨⟨Q.zero, Q.zero⟩⟩
instance : One QW := ⟨⟨Q.one, Q.zero⟩⟩
instance : Add QW := ⟨add⟩
instance : Neg QW := ⟨neg⟩
instance : Sub QW := ⟨sub⟩
instance : Mul QW := ⟨mul⟩
instance : Div QW := ⟨div⟩

end QW

/-! ### 3D vectors and matrices over `QW` -/

abbrev Vec3 := QW × QW × QW
abbrev Mat3 := Vec3 × Vec3 × Vec3

def vAdd (u v : Vec3) : Vec3 := (u.1 + v.1, u.2.1 + v.2.1, u.2.2 + v.2.2)
def vSub (u v : Vec3) : Vec3 := (u.1 - v.1, u.2.1 - v.2.1, u.2.2 - v.2.2)
def vScale (c : QW) (u : Vec3) : Vec3 := (c * u.1, c * u.2.1, c * u.2.2)
def vConj (u : Vec3) : Vec3 := (QW.conj u.1, QW.conj u.2.1, QW.conj u.2.2)

/-- Sesquilinear inner product `⟨u, v⟩ = ∑ conj(uᵢ)·vᵢ` (matches `l1_structure_sym.py`). -/
def ip (u v : Vec3) : QW :=
  QW.conj u.1 * v.1 + QW.conj u.2.1 * v.2.1 + QW.conj u.2.2 * v.2.2

def dotRow (r v : Vec3) : QW := r.1 * v.1 + r.2.1 * v.2.1 + r.2.2 * v.2.2
def matVec (M : Mat3) (v : Vec3) : Vec3 := (dotRow M.1 v, dotRow M.2.1 v, dotRow M.2.2 v)
def matT (M : Mat3) : Mat3 :=
  ((M.1.1, M.2.1.1, M.2.2.1),
   (M.1.2.1, M.2.1.2.1, M.2.2.2.1),
   (M.1.2.2, M.2.1.2.2, M.2.2.2.2))

def det3 (M : Mat3) : QW :=
  M.1.1 * (M.2.1.2.1 * M.2.2.2.2 - M.2.1.2.2 * M.2.2.2.1) -
  M.1.2.1 * (M.2.1.1 * M.2.2.2.2 - M.2.1.2.2 * M.2.2.1) +
  M.1.2.2 * (M.2.1.1 * M.2.2.2.1 - M.2.1.2.1 * M.2.2.1)

/-! ### Idealized Hopf data (`BAUTIN.md` §3a) -/

def kappaH : Q := Q.mkQ 135 26
def a21 : Q := Q.ofInt 1
def a22 : Q := Q.mkQ (-1) 4

def A : Mat3 :=
  ((QW.ofInt (-2), 0, QW.ofQ (Q.mkQ 1 2)),
   (QW.ofQ a21, QW.ofQ a22, 0),
   (QW.ofQ (kappaH * a21), QW.ofQ (kappaH * a22), QW.ofInt (-1)))

/-- `2iωI - A` over `QW`. -/
def M2iw : Mat3 :=
  ((QW.ofInt 2 * QW.t - A.1.1, -A.1.2.1, -A.1.2.2),
   (-A.2.1.1, QW.ofInt 2 * QW.t - A.2.1.2.1, -A.2.1.2.2),
   (-A.2.2.1, -A.2.2.2.1, QW.ofInt 2 * QW.t - A.2.2.2.2))

/-- Exact unnormalized right eigenvector `q₀` (`Aq₀ = iω q₀`). -/
def q0 : Vec3 :=
  (1,
   QW.mkQW (Q.mkQ 52 45) (Q.mkQ (-208) 45),
   QW.mkQW (Q.ofInt 4) (Q.ofInt 2))

/-- Exact unnormalized left eigenvector `p₀` (`Aᵀp₀ = -iω p₀`). -/
def p0 : Vec3 :=
  (1,
   QW.mkQW (Q.mkQ (-1) 4) (Q.mkQ (-13) 4),
   QW.mkQW (Q.mkQ 13 30) (Q.mkQ 13 30))

/-! ### Decomposition of bilinear `B = B₀ + a·B₁` and trilinear `C = a·C_a + b·C_b` -/

def Df2 (v : Vec3) : QW := QW.ofQ a21 * v.1 + QW.ofQ a22 * v.2.1
def B2 (u v : Vec3) : QW := QW.ofQ (Q.mkQ (-1) 2) * (u.1 * v.2.1 + u.2.1 * v.1)

def B0 (u v : Vec3) : Vec3 :=
  let b2 := B2 u v
  (-(u.1 * v.2.2 + u.2.2 * v.1), b2, QW.ofQ kappaH * b2)

def B1 (u v : Vec3) : Vec3 :=
  (0, 0, u.2.2 * Df2 v + v.2.2 * Df2 u)

def Ca (u v x : Vec3) : Vec3 :=
  (0, 0, u.2.2 * B2 v x + v.2.2 * B2 u x + x.2.2 * B2 u v)

def Cb (u v x : Vec3) : Vec3 :=
  (0, 0, u.2.2 * v.2.2 * Df2 x + u.2.2 * x.2.2 * Df2 v + v.2.2 * x.2.2 * Df2 u)

/-! ### Exact rational solutions of the two resolvent systems -/

def u0 : Vec3 := (QW.ofInt 4, QW.ofQ (Q.mkQ 928 45), 0)
def u1 : Vec3 := (QW.ofQ (Q.mkQ (-8) 5), QW.ofQ (Q.mkQ (-32) 5), QW.ofQ (Q.mkQ (-32) 5))

def v0 : Vec3 :=
  (QW.mkQW (Q.mkQ 2276 2325) (Q.mkQ 36634 2325),
   QW.mkQW (Q.mkQ 64064 6975) (Q.mkQ 56056 6975),
   QW.mkQW (Q.mkQ 1584 155) (Q.mkQ 11616 155))

def v1 : Vec3 :=
  (QW.mkQW (Q.mkQ 8216 20925) (Q.mkQ (-95576) 20925),
   QW.mkQW (Q.mkQ (-40352) 20925) (Q.mkQ (-59488) 20925),
   QW.mkQW (Q.mkQ 6112 1395) (Q.mkQ (-23296) 1395))

/-! ### Kernel-verified spectral and resolvent certificates -/

/-- Right eigenvector check: `A q₀ = iω q₀`. -/
theorem right_eigenvector : matVec A q0 = vScale QW.t q0 := by decide +kernel

/-- Adjoint eigenvector check: `Aᵀ p₀ = -iω p₀`. -/
theorem left_eigenvector : matVec (matT A) p0 = vScale (-QW.t) p0 := by decide +kernel

/-- Exact squared norm `⟨q₀, q₀⟩ = 13009/585`. -/
theorem norm_sq_q0 : ip q0 q0 = QW.ofQ (Q.mkQ 13009 585) := by decide +kernel

/-- Exact biorthogonal pairing `⟨p₀, q₀⟩ = 44/9 + (182/45)iω`. -/
theorem pairing_p0_q0 : ip p0 q0 = QW.mkQW (Q.mkQ 44 9) (Q.mkQ 182 45) := by decide +kernel

/-- Exact invertibility: `det(A) = -1/2 ≠ 0` and `det(2iωI - A) ≠ 0`. -/
theorem det_A_eq : det3 A = QW.ofQ (Q.mkQ (-1) 2) := by decide +kernel
theorem det_M2iw_nonzero : det3 M2iw ≠ 0 := by decide +kernel

/-- Exact resolvent identities `A u₀ = B₀(q₀, q̄₀)`, `A u₁ = B₁(q₀, q̄₀)`. -/
theorem solve_u0 : matVec A u0 = B0 q0 (vConj q0) := by decide +kernel
theorem solve_u1 : matVec A u1 = B1 q0 (vConj q0) := by decide +kernel

/-- Exact resolvent identities `(2iωI - A) v₀ = B₀(q₀, q₀)`, `(2iωI - A) v₁ = B₁(q₀, q₀)`. -/
theorem solve_v0 : matVec M2iw v0 = B0 q0 q0 := by decide +kernel
theorem solve_v1 : matVec M2iw v1 = B1 q0 q0 := by decide +kernel

/-! ### Exact evaluation of the invariant first Lyapunov coefficient `l₁(a, b)` -/

private def normFactor : QW := QW.inv (ip p0 q0 * ip q0 q0)

/-- Coefficient of `1` in `Re[⟨p, C(q,q,q̄)⟩ - 2⟨p, B(q, A⁻¹B(q,q̄))⟩ + ⟨p, B(q̄, (2iωI-A)⁻¹B(q,q))⟩]`. -/
def coeff1 : Q :=
  ((QW.ofInt (-2) * ip p0 (B0 q0 u0) + ip p0 (B0 (vConj q0) v0)) * normFactor).re

/-- Coefficient of `a = e·g'(1)`. -/
def coeffA : Q :=
  ((ip p0 (Ca q0 q0 (vConj q0))
    - QW.ofInt 2 * (ip p0 (B0 q0 u1) + ip p0 (B1 q0 u0))
    + ip p0 (B0 (vConj q0) v1)
    + ip p0 (B1 (vConj q0) v0)) * normFactor).re

/-- Coefficient of `a²`. -/
def coeffA2 : Q :=
  ((QW.ofInt (-2) * ip p0 (B1 q0 u1) + ip p0 (B1 (vConj q0) v1)) * normFactor).re

/-- Coefficient of `b = e·g''(1)`. -/
def coeffB : Q :=
  (ip p0 (Cb q0 q0 (vConj q0)) * normFactor).re

/-- Exact common denominator from `research/bautin/l1_structure.py`. -/
def l1Den : Nat := 1498181485

/-- Exact integer numerator polynomial `(1957236, -958723, 80652, 721215)`. -/
def l1Num0 : Int := 1957236
def l1Num1 : Int := -958723
def l1Num2 : Int := 80652
def l1Num3 : Int := 721215

/-- Exact scaling identity: since `ω = √(2/13) = √26 / 13`,
    `1 / (2ω) = √26 / 4`, and `312 / 4 = 78`.
    Hence `l₁ = (78√26 / 1498181485) · (1957236 - 958723·a + 80652·a² + 721215·b)`. -/
theorem proposition_G_i :
    coeff1  = Q.mkQ (312 * l1Num0) l1Den ∧
    coeffA  = Q.mkQ (312 * l1Num1) l1Den ∧
    coeffA2 = Q.mkQ (312 * l1Num2) l1Den ∧
    coeffB  = Q.mkQ (312 * l1Num3) l1Den := by
  decide +kernel

/-- Confirm `312 = 78 * 4` so multiplying by `1/(2ω) = √26/4` yields `78√26 / l1Den`. -/
theorem factor_78 : 78 * 4 = 312 := by decide +kernel

/-- Characteristic polynomial factorization `det(λI - A) = (λ + 13/4)(λ² + 2/13)`
    checked at the Hopf eigenvalue `λ = iω` (zero) and `λ = -13/4` (zero). -/
theorem char_poly_at_iomega :
    det3 ((QW.t - A.1.1, -A.1.2.1, -A.1.2.2),
          (-A.2.1.1, QW.t - A.2.1.2.1, -A.2.1.2.2),
          (-A.2.2.1, -A.2.2.2.1, QW.t - A.2.2.2.2)) = 0 := by decide +kernel

theorem char_poly_at_real_root :
    let r := QW.ofQ (Q.mkQ (-13) 4)
    det3 ((r - A.1.1, -A.1.2.1, -A.1.2.2),
          (-A.2.1.1, r - A.2.1.2.1, -A.2.1.2.2),
          (-A.2.2.1, -A.2.2.2.1, r - A.2.2.2.2)) = 0 := by decide +kernel

/-! ### Proposition G(iv): Exact algebraic sign mechanism -/

/-- With zero gate slope and curvature (`a = b = 0`), Hopf bifurcation is strictly subcritical. -/
theorem l1_zero_gate_pos : l1Num0 > 0 := by decide +kernel

/-- Curvature term `721215 · b` is strictly stabilizing for every `b < 0`. -/
theorem l1_curv_neg {b : Int} (hb : b < 0) : l1Num3 * b < 0 := by
  dsimp [l1Num3]; omega

/-- Slope term `(-958723)·a + 80652·a²` is strictly stabilizing for all `0 < a ≤ 135/26`
    (cross-multiplied by `d²` for any integer `num` and positive integer `den`:
     `0 < num ∧ 26 * num ≤ 135 * den`). -/
theorem l1_slope_neg_on_range {num den : Int} (hden : 0 < den)
    (hpos : 0 < num) (hhi : 26 * num ≤ 135 * den) :
    l1Num1 * num * den + l1Num2 * num * num < 0 := by
  -- l1Num1 + l1Num2 * (135/26) = (-958723*26 + 80652*135)/26 = -14038778/26 < 0
  dsimp [l1Num1, l1Num2]
  have h1 : 80652 * num ≤ 418770 * den := by omega
  have h2 : (-958723) * den + 80652 * num < 0 := by omega
  have hprod : num * ((-958723) * den + 80652 * num) < 0 :=
    Int.mul_neg_of_pos_of_neg hpos h2
  have heq : (-958723) * num * den + 80652 * num * num =
      num * ((-958723) * den + 80652 * num) := by
    rw [Int.mul_add]
    have ha : num * ((-958723) * den) = (-958723) * num * den := by
      rw [← Int.mul_assoc, Int.mul_comm num (-958723)]
    have hb : num * (80652 * num) = 80652 * num * num := by
      rw [← Int.mul_assoc, Int.mul_comm num 80652]
    rw [ha, hb]
  rw [heq]
  exact hprod

/-- Notice even for `a` up to `135/26`, `c₁ + c₂·a ≤ -14038778/26 < 0` strictly. -/
theorem slope_margin_exact :
    26 * l1Num1 + 135 * l1Num2 = -14038778 := by decide +kernel

end BautinLean.PropositionG
