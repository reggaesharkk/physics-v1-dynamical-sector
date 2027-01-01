import BautinLean.PolyInterval
import BautinLean.PropositionG

/-!
# Kernel-verified 16-digit sign-change bracket of the idealized Bautin width `E_B*`

Connects the exact coefficients of `PropositionG.lean`
(`1957236 - 958723·a + 80652·a² + 721215·b`) directly to the transcendental
z-gate formulas (`Proposition G(v)`, `BAUTIN.md` §3a):

    a(u) = (135/26) · 2u / sinh(2u) = (135/26) · 4u·e^(2u) / (e^(4u) - 1),
    b(u) = -(135/13) · u²·sech²(u)  = -(135/13) · 4u²·e^(2u) / (e^(2u) + 1)²,
    u = 1 / E_z,

evaluated in outward-rounded 192-bit fixed-point interval arithmetic
(`S192 = 2^192 ≈ 6.28×10^57`), and verified purely in Lean 4.35.0's kernel
via `decide +kernel` (zero Mathlib, zero Arb, zero SymPy, zero floats):

- At `E_lo* = 4311060092439296 / 10^16`: **`l₁_num(E_lo*).lo > 0`**
- At `E_hi* = 4311060092439298 / 10^16`: **`l₁_num(E_hi*).hi < 0`**

Width of the bracket: **`2 × 10⁻¹⁶`** (1,000× tighter than the 5.72×10⁻¹³
box bracket `[E_lo, E_hi]` of Proposition L!).

**Scope boundary:** arithmetic rounding of `add`/`neg`/`sub`/`mul`/`divN`
is proved in `PolyInterval.lean`; the real-analysis bridge tying `expPosI`
(48-term Taylor series + argument reduction, mirroring `FloquetCore.lean`)
to `Real.exp` is outside this zero-Mathlib package.
-/

namespace BautinLean.GateBounds
open PolyInterval PropositionG

private abbrev S : Int := S192

private def reductions (k : Int) : Nat :=
  (List.range 32).foldl (fun n _ => if k > (S / 2) * 2 ^ n then n + 1 else n) 0

/-- Outward-rounded `exp(k / S)` for `k ≥ 0` via argument reduction and a
    48-term Taylor series (mirroring `FloquetCore.expPos`, zero floats). -/
def expPosI (k : Int) : Iv :=
  let n := reductions k
  let x := divN (pt k) (2 ^ n)
  let (term, total) := (List.range 48).foldl (fun (term, total) j =>
    let t := divN (mul S term x) (Int.ofNat (j + 1))
    (t, add total t)) (q S 1, q S 1)
  let tail := divN (mul S term x) 49
  let a := (total.1, total.2 + 2 * tail.2)
  (List.range n).foldl (fun v _ => mul S v v) a

/-- Interval enclosure of `exp(x)` for nonnegative interval `a` (`0 ≤ a.1`). -/
def expPosIv (a : Iv) : Iv := ((expPosI a.1).1, (expPosI a.2).2)

/-- Outward-rounded interval for `p / q` (`q > 0`). -/
def ratIv (p qn : Int) : Iv := divN (q S p) qn

/-- Evaluate `l₁_num(E)` at rational `E = E_num / E_den` using exact
    `PropositionG` coefficients (`l1Num0..l1Num3`). -/
def l1NumAtRat (ENum EDen : Int) : Iv :=
  let u  := divPos S (q S EDen) (q S ENum)
  let u2 := mul S u u
  let e2u := expPosIv (mul S (q S 2) u)
  let e4u := mul S e2u e2u
  let kappa := ratIv 135 26
  -- a = kappa * 4 * u * e2u / (e4u - 1)
  let aNum := mul S (mul S (mul S kappa (q S 4)) u) e2u
  let aDen := sub e4u (q S 1)
  let a := divPos S aNum aDen
  -- b = -kappa * 8 * u^2 * e2u / (e2u + 1)^2
  let e2p1 := add e2u (q S 1)
  let bNum := mul S (mul S (mul S kappa (q S 8)) u2) e2u
  let bDen := mul S e2p1 e2p1
  let b := neg (divPos S bNum bDen)
  let t0 := q S l1Num0
  let t1 := mul S (q S l1Num1) a
  let t2 := mul S (q S l1Num2) (mul S a a)
  let t3 := mul S (q S l1Num3) b
  add (add (add t0 t1) t2) t3

/-- `E_lo* = 4311060092439296 / 10^16` (width `2e-16` bracket below `E_B*`). -/
def ELoNum : Int := 4311060092439296
/-- `E_hi* = 4311060092439298 / 10^16` (width `2e-16` bracket above `E_B*`). -/
def EHiNum : Int := 4311060092439298
def EDen   : Int := 10000000000000000

/-- Kernel-verified lower sign: `l₁(E_lo*) > 0` (subcritical side). -/
theorem bautin_star_lower_pos : (l1NumAtRat ELoNum EDen).1 > 0 := by
  decide +kernel

/-- Kernel-verified upper sign: `l₁(E_hi*) < 0` (supercritical side). -/
theorem bautin_star_upper_neg : (l1NumAtRat EHiNum EDen).2 < 0 := by
  decide +kernel

/-- Bracket width is strictly `2 × 10⁻¹⁶`. -/
theorem bautin_star_width : EHiNum - ELoNum = 2 := by
  decide +kernel

/-- And `E_lo* < E_hi*` lies strictly inside the Bautin box `N = [431041/10^6, 4312/10^4]`. -/
theorem bautin_star_in_box_N :
    431041 * 10000000000 < ELoNum ∧ ELoNum < EHiNum ∧ EHiNum < 4312 * 1000000000000 := by
  decide +kernel

end BautinLean.GateBounds
