module
public import Mathlib.Analysis.SpecialFunctions.Trigonometric.DerivHyp
public import Mathlib.Tactic.NormNum
public import Mathlib.Tactic.Linarith

@[expose] public section


/-! The V37 return-matrix bands. The theorem is conditional on the real
return derivative belonging to these bands. Its flow correspondence remains open. -/
namespace FloquetBridge

def band (l u : ℤ) (x : ℝ) : Prop :=
  (l : ℝ) ≤ x * (2 : ℝ)^192 ∧ x * (2 : ℝ)^192 ≤ (u : ℝ)

theorem band_abs {l u : ℤ} {x : ℝ} (h : band l u x)
    (hl : -(2:ℤ)^188 ≤ l) (hu : u ≤ (2:ℤ)^188) : |x| ≤ 1/16 := by
  have hl' : -(2:ℝ)^188 ≤ (l:ℝ) := by exact_mod_cast hl
  have hu' : (u:ℝ) ≤ (2:ℝ)^188 := by exact_mod_cast hu
  have hs : (0:ℝ) < 2^192 := by positivity
  have he : (2:ℝ)^192 * (1/16) = 2^188 := by norm_num
  unfold band at h
  rw [abs_le]
  constructor
  · apply (mul_le_mul_iff_left₀ hs).mp
    nlinarith [h.1]
  · apply (mul_le_mul_iff_left₀ hs).mp
    nlinarith [h.2]

def v37Bands (a b c d : ℝ) : Prop :=
  band (5924942871720780326744531111696035069431069730739386963) (6355631903225585197820390920429681029059878825577625104) a ∧
  band (2471959241238270315394958206019128237548814337848568835) (2499755563517749824947869190671847253674269045340109781) b ∧
  band (182548866415325833284643253995478737595024760237785798141) (185619050083010427226731478441891673200192498418693616465) c ∧
  band (74424875612425560884618512404716606545025034193776863383) (74625263076134152355731476266550212886019291398912616066) d

theorem v37_row_sums {a b c d : ℝ} (h : v37Bands a b c d) :
    |a| + |b| < 1 ∧ |c| + |d| < 1 := by
  unfold v37Bands at h
  have ha := band_abs h.1 (by norm_num) (by norm_num)
  have hb := band_abs h.2.1 (by norm_num) (by norm_num)
  have hc := band_abs h.2.2.1 (by norm_num) (by norm_num)
  have hd := band_abs h.2.2.2 (by norm_num) (by norm_num)
  constructor <;> linarith

#print axioms band_abs
#print axioms v37_row_sums
end FloquetBridge
end
