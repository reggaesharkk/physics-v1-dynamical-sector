module
public import FloquetCore
public import FlowBridge
public import Mathlib.Tactic.Linarith
public import Mathlib.Tactic.FieldSimp

@[expose] public section


/-! Positive-denominator division for the V45 fixed-scale intervals. -/
namespace FloquetBridge

noncomputable section

private theorem quotient_bounds {a b c d x y l u : ℝ}
    (ha : a ≤ x) (hb : x ≤ b) (hc : 0 < c) (hcy : c ≤ y) (hyd : y ≤ d)
    (hlc : l ≤ a/c) (hld : l ≤ a/d) (huc : b/c ≤ u) (hud : b/d ≤ u) :
    l ≤ x/y ∧ x/y ≤ u := by
  have hy : 0 < y := hc.trans_le hcy
  have hd : 0 < d := hy.trans_le hyd
  constructor
  · apply (le_div_iff₀ hy).2
    by_cases hl : 0 ≤ l
    · exact ((mul_le_mul_of_nonneg_left hyd hl).trans ((le_div_iff₀ hd).1 hld)).trans ha
    · have hl' : l ≤ 0 := le_of_not_ge hl
      exact ((mul_le_mul_of_nonpos_left hcy hl').trans ((le_div_iff₀ hc).1 hlc)).trans ha
  · apply (div_le_iff₀ hy).2
    by_cases hu : 0 ≤ u
    · exact (hb.trans ((div_le_iff₀ hc).1 huc)).trans (mul_le_mul_of_nonneg_left hcy hu)
    · have hu' : u ≤ 0 := le_of_not_ge hu
      exact (hb.trans ((div_le_iff₀ hd).1 hud)).trans (mul_le_mul_of_nonpos_left hyd hu')

private theorem ceil_ge (a b : ℤ) (hb : 0 < b) :
    a ≤ FloquetV45.ceilD a b * b := by
  have h := Int.ediv_mul_le (-a) (ne_of_gt hb)
  unfold FloquetV45.ceilD
  rw [neg_mul]
  omega

theorem divI_sound {a b : Iv} {x y : ℝ} (hbpos : 0 < b.1)
    (ha : Contains FloquetV45.S a x) (hb : Contains FloquetV45.S b y) :
    Contains FloquetV45.S (FloquetV45.divI a b) (x/y) := by
  let s := FloquetV45.S
  let l := min (min (a.1*s / b.1) (a.1*s / b.2)) (min (a.2*s / b.1) (a.2*s / b.2))
  let u := max (max (FloquetV45.ceilD (a.1*s) b.1) (FloquetV45.ceilD (a.1*s) b.2))
    (max (FloquetV45.ceilD (a.2*s) b.1) (FloquetV45.ceilD (a.2*s) b.2))
  have hs : (0:ℝ) < (s:ℝ) := by exact_mod_cast (show 0 < FloquetV45.S by decide)
  have hc : (0:ℝ) < (b.1:ℝ) := by exact_mod_cast hbpos
  have hcd : (b.1:ℝ) ≤ (b.2:ℝ) := hb.1.trans hb.2
  have hd : (0:ℝ) < (b.2:ℝ) := hc.trans_le hcd
  have hy : (0:ℝ) < y*(s:ℝ) := hc.trans_le hb.1
  have lower (j : ℤ) (hj : 0 < j) (hl : l ≤ a.1*s / j) :
      (l:ℝ) ≤ ((a.1:ℝ)*(s:ℝ))/(j:ℝ) := by
    have hj' : (0:ℝ) < (j:ℝ) := by exact_mod_cast hj
    apply (le_div_iff₀ hj').2
    exact_mod_cast (Int.mul_le_mul_of_nonneg_right hl (le_of_lt hj)).trans
      (Int.ediv_mul_le _ (ne_of_gt hj))
  have upper (j : ℤ) (hj : 0 < j) (hu : FloquetV45.ceilD (a.2*s) j ≤ u) :
      ((a.2:ℝ)*(s:ℝ))/(j:ℝ) ≤ (u:ℝ) := by
    have hj' : (0:ℝ) < (j:ℝ) := by exact_mod_cast hj
    apply (div_le_iff₀ hj').2
    exact_mod_cast (ceil_ge (a.2*s) j hj).trans
      (Int.mul_le_mul_of_nonneg_right hu (le_of_lt hj))
  have hlc := lower b.1 hbpos (show l ≤ a.1*s / b.1 from
    (min_le_left _ _).trans (min_le_left _ _))
  have hbd : 0 < b.2 := by exact_mod_cast hd
  have hld := lower b.2 hbd (show l ≤ a.1*s / b.2 from
    (min_le_left _ _).trans (min_le_right _ _))
  have huc := upper b.1 hbpos (show FloquetV45.ceilD (a.2*s) b.1 ≤ u from
    (le_max_left _ _).trans (le_max_right _ _))
  have hud := upper b.2 hbd (show FloquetV45.ceilD (a.2*s) b.2 ≤ u from
    (le_max_right _ _).trans (le_max_right _ _))
  have h := quotient_bounds
    (mul_le_mul_of_nonneg_right ha.1 hs.le) (mul_le_mul_of_nonneg_right ha.2 hs.le)
    hc hb.1 hb.2 hlc hld huc hud
  have hy' : y ≠ 0 := (mul_ne_zero_iff.mp (ne_of_gt hy)).1
  have he : x / y * (s:ℝ) = ((x*(s:ℝ))*(s:ℝ)) / (y*(s:ℝ)) := by
    field_simp [hy', ne_of_gt hs] <;> ring
  change (l:ℝ) ≤ x / y * (s:ℝ) ∧ x / y * (s:ℝ) ≤ (u:ℝ)
  rw [he]
  exact h

#print axioms divI_sound
end
end FloquetBridge
end
