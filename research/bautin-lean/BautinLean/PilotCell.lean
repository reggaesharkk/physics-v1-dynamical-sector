/-!
# Pilot Cell Ledger Specification for Lean + Nanoda `s = ρ²` Verification

Encodes the exact recommended pilot leaf from `research/bautin/box_BA/schart_ledger.json`
(`E_z ∈ [10779/25000, 43117/100000]`, `s ∈ [43/62500, 7/10000]`, status `INC`,
mode 1 only — no Hessian required).

**Scope boundary:** All five theorems below are **exact bookkeeping checks** on
rational numbers copied verbatim from `schart_ledger.json` (checked by
`decide +kernel`, 0 axioms). They do **not** yet prove that `boxK` / `boxKCentre`
are the Krawczyk images of the true doubled ODE flow map or that `Kp` bounds the
true implicit derivative — that requires the fixed-step Mode-1 integrator
certificate.

Bookkeeping checks verified here:
- `pilot_krawczyk_strict`: recorded `boxK ⊂ int(boxY)` coordinatewise.
- `pilot_krawczyk_centre_strict`: recorded `boxKCentre ⊂ int(boxY)`.
- `pilot_Kp_margin`: recorded `Kp > 0` with relative width `< 5.2%`.
- `pilot_KsE_and_above_hopf`: recorded `KsE > 0`, `κ − κ_H > 7.79 × 10⁻⁶`.
- `pilot_period_bracket`: recorded `T ∈ (16.029, 16.030)`.

**Integration contract for the upcoming concrete flow port** (from `schart.cpp`):
1. `E_z` is the **15th state variable** (not a constant parameter), so `∂/∂E_z`
   comes directly from the flow's variational Jacobian.
2. **Phase 1 invariance:** Phase 1 evolves `V, W` from `(0, 0)` along the straight
   segment `σ ∈ [0, 1]` to maintain the exact graph `V = tanh(z/E_z)`,
   `W = tanh(y/E_y)` before Phase 2 (`τ ∈ [1, 2]`).
3. **Mean-value Jacobian:** use `PolyInterval.meanValueEnclose` at `y_center`
   to avoid the ~80× wrapping in `s`.
-/

namespace BautinLean.PilotCell

/-- Exact rational interval `num_lo/den_lo ≤ x ≤ num_hi/den_hi` with positive dens. -/
structure RatIv where
  loN : Int
  loD : Nat
  hiN : Int
  hiD : Nat
  deriving DecidableEq, Repr

/-- Exact strict containment `a ⊂ int(b)` by cross-multiplication. -/
def strictSubB (a b : RatIv) : Bool :=
  decide (b.loN * Int.ofNat a.loD < a.loN * Int.ofNat b.loD ∧
          a.hiN * Int.ofNat b.hiD < b.hiN * Int.ofNat a.hiD)

/-- Parameter box of the recommended pilot leaf. -/
def E0 : RatIv := ⟨10779, 25000, 10779, 25000⟩
def E1 : RatIv := ⟨43117, 100000, 43117, 100000⟩
def s0 : RatIv := ⟨43, 62500, 43, 62500⟩
def s1 : RatIv := ⟨7, 10000, 7, 10000⟩

/-- Krawczyk domain box `Y` (6 coordinates: `γ, β_y, β_z, T̄, ΔT, κ`). -/
def boxY : List RatIv := [
  ⟨7792686122798801, 18014398509481984, 7792820379961169, 18014398509481984⟩,
  ⟨-7116880090828001, 4503599627370496, -7115357858534625, 4503599627370496⟩,
  ⟨1432417254762989, 2251799813685248, 1432755011479533, 2251799813685248⟩,
  ⟨2255881831798909, 281474976710656, 2255982064447741, 281474976710656⟩,
  ⟨-436505357180917, 140737488355328, -436448207841589, 140737488355328⟩,
  ⟨5846026948058417, 1125899906842624, 5846029313422021, 1125899906842624⟩
]

/-- Krawczyk image box `K` over the entire pilot cell. -/
def boxK : List RatIv := [
  ⟨3805041035569, 8796093022208, 1902534780741, 4398046511104⟩,
  ⟨-217172801585, 137438953472, -27145078991, 17179869184⟩,
  ⟨349738921373, 549755813888, 43720753305, 68719476736⟩,
  ⟨2203046208095, 274877906944, 550767719521, 68719476736⟩,
  ⟨-852510023097, 274877906944, -213119352147, 68719476736⟩,
  ⟨91344180023849, 17592186044416, 91344199061783, 17592186044416⟩
]

/-- Point Krawczyk image box `K_centre` at the cell centre. -/
def boxKCentre : List RatIv := [
  ⟨1994944832347081351, 4611686018427387904, 3989889664718941887, 9223372036854775808⟩,
  ⟨-910863228761955049, 576460752303423488, -3643452915025842963, 2305843009213693952⟩,
  ⟨183371025035476141, 288230376151711744, 733484100174266993, 1152921504606846976⟩,
  ⟨4620148629756161925, 576460752303423488, 147844756152223243339, 18446744073709551616⟩,
  ⟨-111738056323591771, 36028797018963968, -1787808901154716741, 576460752303423488⟩,
  ⟨23945331223509026683, 4611686018427387904, 95781324894059424767, 18446744073709551616⟩
]

def Kp           : RatIv := ⟨186226233, 8589934592, 12235231, 536870912⟩
def KpCentre     : RatIv := ⟨381989793, 17179869184, 763980129, 34359738368⟩
def KsE          : RatIv := ⟨54668785, 2097152, 132627771, 4194304⟩
def kappaMinusKH : RatIv := ⟨17137615, 2199023255552, 156138853, 17592186044416⟩
def periodT      : RatIv := ⟨2203046208095, 137438953472, 550767719521, 34359738368⟩

/-- Strict coordinatewise Krawczyk containment `K ⊂ int(Y)` (exact, 0 axioms). -/
theorem pilot_krawczyk_strict :
    boxK.length = boxY.length ∧ (List.zipWith strictSubB boxK boxY).all id = true := by
  decide +kernel

/-- Strict centre Krawczyk containment `K_centre ⊂ int(Y)` (exact, 0 axioms). -/
theorem pilot_krawczyk_centre_strict :
    boxKCentre.length = boxY.length ∧ (List.zipWith strictSubB boxKCentre boxY).all id = true := by
  decide +kernel

/-- `K′ > 0` with relative enclosure width `< 5.2%` (best margin of all 502 cells). -/
theorem pilot_Kp_margin :
    Kp.loN > 0 ∧ KpCentre.loN > 0 ∧
    (Kp.hiN * Int.ofNat Kp.loD - Kp.loN * Int.ofNat Kp.hiD) * 1000 <
      Kp.loN * Int.ofNat Kp.hiD * 52 := by
  decide +kernel

/-- Transversality `K_sE > 0` and strictly above Hopf (`κ − κ_H > 7.79 × 10⁻⁶`). -/
theorem pilot_KsE_and_above_hopf :
    KsE.loN > 0 ∧
    kappaMinusKH.loN * 100000000 > 779 * Int.ofNat kappaMinusKH.loD := by
  decide +kernel

/-- Half-period `T ∈ (16.029, 16.030)`. -/
theorem pilot_period_bracket :
    16029 * Int.ofNat periodT.loD < periodT.loN * 1000 ∧
    periodT.hiN * 1000 < 16030 * Int.ofNat periodT.hiD := by
  decide +kernel

end BautinLean.PilotCell
