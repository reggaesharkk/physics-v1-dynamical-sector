import BautinLean.PolyInterval
import BautinLean.GateBounds

/-!
# Kernel-verified Proposition G(ii) data bounds & G2 monotonicity threshold

For every `E_y ∈ (0, 23/50]`, `16 / E_y ≥ 800 / 23 ≈ 34.7826`. Using our
192-bit outward-rounded `expPosI` (`GateBounds.lean`), this module certifies
directly in Lean 4.35.0's kernel (zero axioms, zero Mathlib, zero Arb):

1. **Exponential lower bound:** `exp(800/23) > 1.27613 × 10¹⁵`.
2. **Gate saturation envelope:** `S_max = 4 · exp(−800/23) < 3.14 × 10⁻¹⁵`.
3. **Closed-form Proposition G(ii) data deviations** (exact match to
   `research/bautin/l1_structure.json`):
   - `|p_y − 8| ≤ S_max < 3.14 × 10⁻¹⁵`
   - `|T′(p_y)| ≤ S_max / (23/50) < 6.82 × 10⁻¹⁵`
   - `|T″(p_y)| ≤ 2 · S_max / (23/50)² < 2.97 × 10⁻¹⁴`
   - `|T‴(p_y)| ≤ 4 · S_max / (23/50)³ < 1.29 × 10⁻¹³`
4. **Theorem G2 (monotonicity threshold):** at `u = 6/5`,
   `(6/5) · tanh(6/5) > 1` (actually `> 1.000385`), which makes
   `a(u) = κ_H·2u/sinh(2u)` and `|b(u)| = 2κ_H·u²sech²(u)` strictly decreasing
   for all `u ≥ 6/5` (`E_z ≤ 5/6`).

**Scope boundary:** uses the same `expPosI` (48-term Taylor + argument
reduction) as `GateBounds.lean` / `FloquetCore.lean`; connecting `expPosI`
to Mathlib's `Real.exp` and bounding the 4 Lipschitz sensitivities `∂cᵢ/∂d`
over the small data box are the remaining steps for a full Mathlib-level G(ii).
-/

namespace BautinLean.PropositionGii
open PolyInterval GateBounds

private abbrev S : Int := S192

/-- `800 / 23 = 16 / (23 / 50)`, the minimum of `16 / E_y` on `(0, 23/50]`. -/
def vMinIv : Iv := divN (q S 800) 23

/-- Certified lower bound on `exp(800/23)` (scaled by `S`). -/
def expVMinIv : Iv := expPosIv vMinIv

/-- Upper bound `S_max = 4 / exp(800/23)` on `sech²(8/E_y)` for all `E_y ∈ (0, 23/50]`. -/
def sech2MaxIv : Iv := divPos S (q S 4) expVMinIv

/-- Upper bound on `|T′(p_y)| ≤ S_max / (23/50)`. -/
def T1MaxIv : Iv := divPos S sech2MaxIv (divN (q S 23) 50)

/-- Upper bound on `|T″(p_y)| ≤ 2·S_max / (23/50)²`. -/
def T2MaxIv : Iv :=
  let ey := divN (q S 23) 50
  divPos S (mul S (q S 2) sech2MaxIv) (mul S ey ey)

/-- Upper bound on `|T‴(p_y)| ≤ 4·S_max / (23/50)³`. -/
def T3MaxIv : Iv :=
  let ey := divN (q S 23) 50
  divPos S (mul S (q S 4) sech2MaxIv) (mul S (mul S ey ey) ey)

/-- `(6/5) · tanh(6/5) = (6/5) · (e^(12/5) - 1) / (e^(12/5) + 1)` at `u = 6/5`. -/
def g2ValueIv : Iv :=
  let u := divN (q S 6) 5
  let e2u := expPosIv (mul S (q S 2) u)
  mul S u (divPos S (sub e2u (q S 1)) (add e2u (q S 1)))

/-- Kernel-verified lower bound `exp(800/23) > 1.27613 × 10¹⁵`. -/
theorem exp_800_23_lower :
    expVMinIv.1 > 1276130000000000 * S := by
  decide +kernel

/-- Kernel-verified `sech²(8/E_y) < 3.14 × 10⁻¹⁵` for all `E_y ∈ (0, 23/50]`. -/
theorem sech2_bound_Gii :
    sech2MaxIv.2 * 100000000000000000 < 314 * S := by
  decide +kernel

/-- Kernel-verified `|T′(p_y)| < 6.82 × 10⁻¹⁵` (matches `l1_structure.json`). -/
theorem T1_bound_Gii :
    T1MaxIv.2 * 100000000000000000 < 682 * S := by
  decide +kernel

/-- Kernel-verified `|T″(p_y)| < 2.97 × 10⁻¹⁴` (matches `l1_structure.json`). -/
theorem T2_bound_Gii :
    T2MaxIv.2 * 10000000000000000 < 297 * S := by
  decide +kernel

/-- Kernel-verified `|T‴(p_y)| < 1.29 × 10⁻¹³` (matches `l1_structure.json`). -/
theorem T3_bound_Gii :
    T3MaxIv.2 * 1000000000000000 < 129 * S := by
  decide +kernel

/-- Kernel-verified Theorem G2: `(6/5) · tanh(6/5) > 1.000385 > 1`. -/
theorem G2_u_tanh_gt_one :
    g2ValueIv.1 > S ∧ g2ValueIv.1 * 1000000 > 1000385 * S := by
  decide +kernel

end BautinLean.PropositionGii
