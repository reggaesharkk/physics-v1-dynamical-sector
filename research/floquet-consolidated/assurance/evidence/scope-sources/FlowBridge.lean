module
public import Mathlib.Analysis.SpecialFunctions.Trigonometric.DerivHyp
public import Mathlib.Analysis.ODE.Basic
public import Mathlib.Tactic.Ring
public import Mathlib.Tactic.Linarith
public import Mathlib.Tactic.NormNum

@[expose] public section


/-! The e=20 vector field, its directional derivative, and dyadic rounding.
The wall coefficient is a parameter here. Its e=20 value is specified below.
No numerical flow enclosure is assumed in these lemmas. -/

namespace FloquetBridge

noncomputable section

def wall : ℝ := 1 / (2 * Real.tanh 1)

def hd (r g h : ℝ) : ℝ := g * (2 - h) - r * Real.tanh h
def f1 (g i : ℝ) : ℝ := i * (1 - g) - g
def f3 (r g h i : ℝ) : ℝ := 20 * Real.tanh i * hd r g h + 1 - i

def j1 (g i dg di : ℝ) : ℝ := (-i - 1) * dg + (1 - g) * di
def j2 (r g h dg dh : ℝ) : ℝ :=
  (2 - h) * dg + (-g - r * (1 - Real.tanh h ^ 2)) * dh
def j3 (r g h i dg dh di : ℝ) : ℝ :=
  20 * (2 * Real.tanh i - Real.tanh i * h) * dg -
  20 * (Real.tanh i * g + r * Real.tanh i * (1 - Real.tanh h ^ 2)) * dh +
  (20 * (1 - Real.tanh i ^ 2) * hd r g h - 1) * di

theorem tanh_hasDeriv (x : ℝ) :
    HasDerivAt Real.tanh (1 - Real.tanh x ^ 2) x := by
  have hc := (Real.cosh_pos x).ne'
  have h := (Real.hasDerivAt_sinh x).div (Real.hasDerivAt_cosh x) hc
  rw [show Real.tanh = Real.sinh / Real.cosh from
    funext fun y => Real.tanh_eq_sinh_div_cosh y]
  change HasDerivAt _ (1 - (Real.sinh x / Real.cosh x) ^ 2) x
  rw [div_pow, ← div_self (pow_ne_zero 2 hc), ← sub_div,
    pow_two (Real.cosh x), pow_two (Real.sinh x)]
  simpa only [pow_two] using h

theorem field_derivatives {g h i : ℝ → ℝ} {dg dh di t r : ℝ}
    (hg : HasDerivAt g dg t) (hh : HasDerivAt h dh t)
    (hi : HasDerivAt i di t) :
    HasDerivAt (fun s => f1 (g s) (i s)) (j1 (g t) (i t) dg di) t ∧
    HasDerivAt (fun s => FloquetBridge.hd r (g s) (h s))
      (j2 r (g t) (h t) dg dh) t ∧
    HasDerivAt (fun s => f3 r (g s) (h s) (i s))
      (j3 r (g t) (h t) (i t) dg dh di) t := by
  have h1 := (hi.mul ((hasDerivAt_const t 1).sub hg)).sub hg
  have h2 := (hg.mul ((hasDerivAt_const t 2).sub hh)).sub
    ((hasDerivAt_const t r).mul ((tanh_hasDeriv (h t)).comp t hh))
  have h3 := ((((hasDerivAt_const t 20).mul
    ((tanh_hasDeriv (i t)).comp t hi)).mul h2).add
    (hasDerivAt_const t 1)).sub hi
  constructor
  · convert h1 using 1 <;> (try funext s) <;>
      simp [f1, j1, Function.comp_def, Pi.sub_apply, Pi.mul_apply] <;> ring
  constructor
  · convert h2 using 1 <;> (try funext s) <;>
      simp [hd, j2, Function.comp_def, Pi.sub_apply, Pi.mul_apply] <;> ring
  · convert h3 using 1 <;> (try funext s) <;>
      simp [f3, hd, j3, Function.comp_def, Pi.sub_apply, Pi.mul_apply, Pi.add_apply] <;> ring

theorem velocity_variation {g h i : ℝ → ℝ} {r : ℝ}
    (hg : ∀ t, HasDerivAt g (f1 (g t) (i t)) t)
    (hh : ∀ t, HasDerivAt h (hd r (g t) (h t)) t)
    (hi : ∀ t, HasDerivAt i (f3 r (g t) (h t) (i t)) t) (t : ℝ) :
    HasDerivAt (fun s => f1 (g s) (i s))
      (j1 (g t) (i t) (f1 (g t) (i t)) (f3 r (g t) (h t) (i t))) t ∧
    HasDerivAt (fun s => hd r (g s) (h s))
      (j2 r (g t) (h t) (f1 (g t) (i t)) (hd r (g t) (h t))) t ∧
    HasDerivAt (fun s => f3 r (g s) (h s) (i s))
      (j3 r (g t) (h t) (i t) (f1 (g t) (i t)) (hd r (g t) (h t))
        (f3 r (g t) (h t) (i t))) t := field_derivatives (hg t) (hh t) (hi t)

/-! Integer endpoints represent real intervals at a positive scale. -/
abbrev Iv := ℤ × ℤ
def Contains (s : ℤ) (a : Iv) (x : ℝ) : Prop :=
  (a.1 : ℝ) ≤ x * (s : ℝ) ∧ x * (s : ℝ) ≤ (a.2 : ℝ)
def addI (a b : Iv) : Iv := (a.1 + b.1, a.2 + b.2)
def negI (a : Iv) : Iv := (-a.2, -a.1)
def ceilD (a s : ℤ) : ℤ := -((-a) / s)
def divN (a : Iv) (n : ℤ) : Iv := (a.1 / n, ceilD a.2 n)
def mulI (s : ℤ) (a b : Iv) : Iv :=
  (min (min (a.1*b.1) (a.1*b.2)) (min (a.2*b.1) (a.2*b.2)) / s,
   ceilD (max (max (a.1*b.1) (a.1*b.2)) (max (a.2*b.1) (a.2*b.2))) s)

theorem addI_sound {s : ℤ} {a b : Iv} {x y : ℝ}
    (ha : Contains s a x) (hb : Contains s b y) :
    Contains s (addI a b) (x + y) := by
  unfold Contains addI at *
  push_cast
  constructor <;> linarith

theorem negI_sound {s : ℤ} {a : Iv} {x : ℝ}
    (ha : Contains s a x) : Contains s (negI a) (-x) := by
  unfold Contains negI at *
  push_cast
  constructor <;> linarith

private theorem ceilD_ge (a n : ℤ) (hn : 0 < n) : a ≤ ceilD a n * n := by
  have h := Int.ediv_mul_le (-a) (ne_of_gt hn)
  unfold ceilD
  rw [neg_mul]
  omega

theorem divN_sound {s n : ℤ} (hn : 0 < n) {a : Iv} {x : ℝ}
    (ha : Contains s a x) : Contains s (divN a n) (x / (n : ℝ)) := by
  have hn' : (0 : ℝ) < (n : ℝ) := by exact_mod_cast hn
  have hl : ((a.1 / n : ℤ) : ℝ) * (n : ℝ) ≤ (a.1 : ℝ) := by
    exact_mod_cast Int.ediv_mul_le a.1 (ne_of_gt hn)
  have hu : (a.2 : ℝ) ≤ (ceilD a.2 n : ℝ) * (n : ℝ) := by
    exact_mod_cast ceilD_ge a.2 n hn
  change ((a.1 / n : ℤ) : ℝ) ≤ (x / (n : ℝ)) * (s : ℝ) ∧
    (x / (n : ℝ)) * (s : ℝ) ≤ (ceilD a.2 n : ℝ)
  rw [show x / (n : ℝ) * (s : ℝ) = x * (s : ℝ) / (n : ℝ) by ring]
  exact ⟨(le_div_iff₀ hn').2 (hl.trans ha.1), (div_le_iff₀ hn').2 (ha.2.trans hu)⟩

private theorem scale_bounds {a b x c l u : ℝ}
    (ha : a ≤ x) (hb : x ≤ b)
    (hl₁ : l ≤ a*c) (hl₂ : l ≤ b*c)
    (hu₁ : a*c ≤ u) (hu₂ : b*c ≤ u) :
    l ≤ x*c ∧ x*c ≤ u := by
  by_cases hc : 0 ≤ c
  · exact ⟨hl₁.trans (mul_le_mul_of_nonneg_right ha hc),
      (mul_le_mul_of_nonneg_right hb hc).trans hu₂⟩
  · have hc' : c ≤ 0 := le_of_not_ge hc
    exact ⟨hl₂.trans (mul_le_mul_of_nonpos_right hb hc'),
      (mul_le_mul_of_nonpos_right ha hc').trans hu₁⟩

private theorem product_bounds {a b c d x y l u : ℝ}
    (hx₁ : a ≤ x) (hx₂ : x ≤ b) (hy₁ : c ≤ y) (hy₂ : y ≤ d)
    (hl₁ : l ≤ a*c) (hl₂ : l ≤ a*d) (hl₃ : l ≤ b*c) (hl₄ : l ≤ b*d)
    (hu₁ : a*c ≤ u) (hu₂ : a*d ≤ u) (hu₃ : b*c ≤ u) (hu₄ : b*d ≤ u) :
    l ≤ x*y ∧ x*y ≤ u := by
  have hc := scale_bounds hx₁ hx₂ hl₁ hl₃ hu₁ hu₃
  have hd := scale_bounds hx₁ hx₂ hl₂ hl₄ hu₂ hu₄
  have h := scale_bounds hy₁ hy₂
    (show l ≤ c*x by simpa [mul_comm] using hc.1)
    (show l ≤ d*x by simpa [mul_comm] using hd.1)
    (show c*x ≤ u by simpa [mul_comm] using hc.2)
    (show d*x ≤ u by simpa [mul_comm] using hd.2)
  simpa only [mul_comm y x] using h

theorem mulI_sound {s : ℤ} (hs : 0 < s) {a b : Iv} {x y : ℝ}
    (ha : Contains s a x) (hb : Contains s b y) :
    Contains s (mulI s a b) (x*y) := by
  let l := min (min (a.1*b.1) (a.1*b.2)) (min (a.2*b.1) (a.2*b.2))
  let u := max (max (a.1*b.1) (a.1*b.2)) (max (a.2*b.1) (a.2*b.2))
  have hp : (l : ℝ) ≤ (x*(s:ℝ))*(y*(s:ℝ)) ∧
      (x*(s:ℝ))*(y*(s:ℝ)) ≤ (u : ℝ) := by
    apply product_bounds ha.1 ha.2 hb.1 hb.2
    all_goals dsimp [l, u]; push_cast; simp only [min_le_iff, le_max_iff]
    all_goals first | exact Or.inl (Or.inl le_rfl) | exact Or.inl (Or.inr le_rfl) |
      exact Or.inr (Or.inl le_rfl) | exact Or.inr (Or.inr le_rfl)
  have hs' : (0 : ℝ) < (s : ℝ) := by exact_mod_cast hs
  have hlo : ((l / s : ℤ) : ℝ) * (s : ℝ) ≤ (l : ℝ) := by
    exact_mod_cast Int.ediv_mul_le l (ne_of_gt hs)
  have hu : u ≤ ceilD u s * s := by
    have h := Int.ediv_mul_le (-u) (ne_of_gt hs)
    unfold ceilD
    rw [neg_mul]
    omega
  have hhi : (u : ℝ) ≤ (ceilD u s : ℝ) * (s : ℝ) := by
    exact_mod_cast hu
  change ((l / s : ℤ) : ℝ) ≤ (x*y)*(s:ℝ) ∧
    (x*y)*(s:ℝ) ≤ (ceilD u s : ℝ)
  constructor
  · apply le_of_mul_le_mul_right (a := (s : ℝ)) _ hs'
    calc
      ((l / s : ℤ) : ℝ) * (s : ℝ) ≤ (l : ℝ) := hlo
      _ ≤ (x*(s:ℝ))*(y*(s:ℝ)) := hp.1
      _ = ((x*y)*(s:ℝ))*(s:ℝ) := by ring
  · apply le_of_mul_le_mul_right (a := (s : ℝ)) _ hs'
    calc
      ((x*y)*(s:ℝ))*(s:ℝ) = (x*(s:ℝ))*(y*(s:ℝ)) := by ring
      _ ≤ (u : ℝ) := hp.2
      _ ≤ (ceilD u s : ℝ)*(s:ℝ) := hhi

#print axioms tanh_hasDeriv
#print axioms field_derivatives
#print axioms velocity_variation
#print axioms addI_sound
#print axioms negI_sound
#print axioms divN_sound
#print axioms mulI_sound

end
end FloquetBridge
end
