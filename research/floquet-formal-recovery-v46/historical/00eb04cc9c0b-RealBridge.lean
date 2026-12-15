import Mathlib
set_option maxRecDepth 20000
set_option maxHeartbeats 0
namespace LedgerV20

def scale : Int := 1000000000000000
structure Row where
  k : Nat
  glo : Int
  ghi : Int
  hlo : Int
  hhi : Int
  ilo : Int
  ihi : Int
  r1 : Int
  r2 : Int
  r3 : Int
  q : Int
  term : Int
  m1 : Int
  m2 : Int
  m3 : Int

def rowSpec (lo hi : Int) (r : Row) : Prop :=
  (0 < r.glo ∧ r.glo ≤ r.ghi ∧ r.ghi < scale) ∧
  (0 < r.hlo ∧ r.hlo ≤ r.hhi ∧ r.hhi < 2 * scale) ∧
  (0 < r.ilo ∧ r.ilo ≤ r.ihi) ∧
  (0 < r.m1 ∧ 0 < r.m2 ∧ 0 < r.m3) ∧
  r.q = max r.r1 (max r.r2 r.r3) ∧
  r.q * (if 0 ≤ r.q then hi else lo) ≤ r.term * scale

instance (lo hi : Int) (r : Row) : Decidable (rowSpec lo hi r) := by
  unfold rowSpec
  infer_instance

def rowOK (lo hi : Int) (r : Row) : Bool := decide (rowSpec lo hi r)

theorem row_sound (lo hi : Int) (r : Row)
    (h : rowOK lo hi r = true) : rowSpec lo hi r := by
  exact of_decide_eq_true h

-- The following bridge concerns a single real product only.
-- It does not prove that the numerical row bounds enclose the true ODE.
theorem scaled_product_bound (lo hi q term : Int) (h x : ℝ)
    (hp : 0 ≤ h)
    (hl : (lo : ℝ) / (1000000000000000 : ℝ) ≤ h)
    (hu : h ≤ (hi : ℝ) / (1000000000000000 : ℝ))
    (hx : x ≤ (q : ℝ) / (1000000000000000 : ℝ))
    (ht : q * (if 0 ≤ q then hi else lo) ≤ term * 1000000000000000) :
    h * x ≤ (term : ℝ) / (1000000000000000 : ℝ) := by
  have a := mul_le_mul_of_nonneg_left hx hp
  by_cases hq : 0 ≤ q
  · rw [if_pos hq] at ht
    have hqr : (0 : ℝ) ≤ (q : ℝ) := by exact_mod_cast hq
    have b := mul_le_mul_of_nonneg_right hu (div_nonneg hqr (by norm_num : (0 : ℝ) ≤ 1000000000000000))
    have c : (q : ℝ) * (hi : ℝ) ≤ (term : ℝ) * 1000000000000000 := by exact_mod_cast ht
    calc
      h * x ≤ h * ((q : ℝ) / 1000000000000000) := a
      _ ≤ ((hi : ℝ) / 1000000000000000) * ((q : ℝ) / 1000000000000000) := b
      _ ≤ _ := by
        have cc := div_le_div_of_nonneg_right c (by norm_num : (0 : ℝ) ≤ 1000000000000000 ^ 2)
        convert cc using 1 <;> ring
  · rw [if_neg hq] at ht
    have hqr : (q : ℝ) ≤ 0 := by exact_mod_cast (le_of_lt (lt_of_not_ge hq))
    have b := mul_le_mul_of_nonpos_right hl (div_nonpos_of_nonpos_of_nonneg hqr (by norm_num : (0 : ℝ) ≤ 1000000000000000))
    have c : (q : ℝ) * (lo : ℝ) ≤ (term : ℝ) * 1000000000000000 := by exact_mod_cast ht
    calc
      h * x ≤ h * ((q : ℝ) / 1000000000000000) := a
      _ ≤ ((lo : ℝ) / 1000000000000000) * ((q : ℝ) / 1000000000000000) := b
      _ ≤ _ := by
        have cc := div_le_div_of_nonneg_right c (by norm_num : (0 : ℝ) ≤ 1000000000000000 ^ 2)
        convert cc using 1 <;> ring

#print axioms scaled_product_bound
end LedgerV20
