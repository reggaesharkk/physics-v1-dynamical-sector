import BautinLean.PolyInterval
import BautinLean.GateBounds

/-!
# Fixed-point checks for Proposition G(ii) data bounds & G2 threshold

At `v = 800 / 23 = 16 / (23 / 50)` (corresponding to `E_y = 23/50`), this module
kernel-checks the outward-rounded 192-bit fixed-point evaluations (`GateBounds.lean`)
via `decide +kernel` (zero axioms, zero Mathlib, zero Arb):

1. **Exponential evaluation:** `expPosIv (800/23)` has lower bound `> 1.27613 × 10¹⁵`.
2. **Gate envelope at `E_y = 23/50`:** `4 / expPosIv (800/23)` has upper bound `< 3.14 × 10⁻¹⁵`.
3. **Numerical upper bounds at `E_y = 23/50`** (matching `research/bautin/l1_structure.json`):
   - `sech2MaxIv.hi < 3.14 × 10⁻¹⁵`
   - `T1MaxIv.hi < 6.82 × 10⁻¹⁵`
   - `T2MaxIv.hi < 2.97 × 10⁻¹⁴`
   - `T3MaxIv.hi < 1.29 × 10⁻¹³`
4. **Theorem G2 check at `u = 6/5`:** `g2ValueIv.lo > 1.000385 > 1`.

**Scope boundary:** extending items 2–3 from these fixed-point checks at
`E_y = 23/50` to the full analytic statement "for all `E_y ∈ (0, 23/50]`"
requires two lemmas not yet in this zero-Mathlib package:
- a real-analysis bridge tying `expPosIv` to `Real.exp`;
- a proof that `sech²(8/E)·E⁻ᵏ` is increasing in `E` on `(0, 23/50]` (for `k = 0,1,2,3`).
Bounding the Lipschitz sensitivities `∂cᵢ/∂d` is also outside this module.
-/

namespace BautinLean.PropositionGii
open PolyInterval GateBounds

private abbrev S : Int := S192

/-- `800 / 23 = 16 / (23 / 50)` (endpoint `E_y = 23/50`). -/
def vMinIv : Iv := divN (q S 800) 23

/-- Fixed-point interval `expPosIv (800/23)` (scaled by `S`). -/
def expVMinIv : Iv := expPosIv vMinIv

/-- Fixed-point upper bound `4 / expPosIv (800/23)` at `E_y = 23/50`. -/
def sech2MaxIv : Iv := divPos S (q S 4) expVMinIv

/-- Numerical upper bound `sech2MaxIv / (23/50)` at `E_y = 23/50`. -/
def T1MaxIv : Iv := divPos S sech2MaxIv (divN (q S 23) 50)

/-- Numerical upper bound `2·sech2MaxIv / (23/50)²` at `E_y = 23/50`. -/
def T2MaxIv : Iv :=
  let ey := divN (q S 23) 50
  divPos S (mul S (q S 2) sech2MaxIv) (mul S ey ey)

/-- Numerical upper bound `4·sech2MaxIv / (23/50)³` at `E_y = 23/50`. -/
def T3MaxIv : Iv :=
  let ey := divN (q S 23) 50
  divPos S (mul S (q S 4) sech2MaxIv) (mul S (mul S ey ey) ey)

/-- `(6/5) · (e^(12/5) - 1) / (e^(12/5) + 1)` evaluated in `expPosIv` at `u = 6/5`. -/
def g2ValueIv : Iv :=
  let u := divN (q S 6) 5
  let e2u := expPosIv (mul S (q S 2) u)
  mul S u (divPos S (sub e2u (q S 1)) (add e2u (q S 1)))

/-- Kernel check: `expVMinIv.1 > 1.27613 × 10¹⁵ · S` (fixed-point evaluation at `800/23`). -/
theorem exp_800_23_lower :
    expVMinIv.1 > 1276130000000000 * S := by
  decide +kernel

/-- Kernel check: numerical upper bound `sech2MaxIv.2 < 3.14 × 10⁻¹⁵ · S` at `E_y = 23/50`. -/
theorem sech2_bound_Gii :
    sech2MaxIv.2 * 100000000000000000 < 314 * S := by
  decide +kernel

/-- Kernel check: numerical upper bound `T1MaxIv.2 < 6.82 × 10⁻¹⁵ · S` at `E_y = 23/50`. -/
theorem T1_bound_Gii :
    T1MaxIv.2 * 100000000000000000 < 682 * S := by
  decide +kernel

/-- Kernel check: numerical upper bound `T2MaxIv.2 < 2.97 × 10⁻¹⁴ · S` at `E_y = 23/50`. -/
theorem T2_bound_Gii :
    T2MaxIv.2 * 10000000000000000 < 297 * S := by
  decide +kernel

/-- Kernel check: numerical upper bound `T3MaxIv.2 < 1.29 × 10⁻¹³ · S` at `E_y = 23/50`. -/
theorem T3_bound_Gii :
    T3MaxIv.2 * 1000000000000000 < 129 * S := by
  decide +kernel

/-- Kernel check: `g2ValueIv.1 > 1.000385 · S > S` (fixed-point evaluation at `u = 6/5`). -/
theorem G2_u_tanh_gt_one :
    g2ValueIv.1 > S ∧ g2ValueIv.1 * 1000000 > 1000385 * S := by
  decide +kernel

end BautinLean.PropositionGii
