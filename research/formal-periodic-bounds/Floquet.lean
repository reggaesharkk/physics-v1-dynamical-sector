import PeriodicBalance
import Mathlib.Analysis.SpecialFunctions.Trigonometric.DerivHyp
import Mathlib.Analysis.Convex.Deriv
import Mathlib.Analysis.Calculus.LocalExtr.Basic
import Mathlib.Algebra.Ring.Periodic

namespace PeriodicBounds

noncomputable def gate (ε x : ℝ) := Real.tanh (x / ε)

theorem gate_derivative (ε x : ℝ) :
    HasDerivAt (gate ε) ((1 - gate ε x ^ 2) / ε) x := by
  have ht (u : ℝ) : HasDerivAt Real.tanh (1 - Real.tanh u ^ 2) u := by
    have hc := (Real.cosh_pos u).ne'
    have h := (Real.hasDerivAt_sinh u).div (Real.hasDerivAt_cosh u) hc
    rw [show Real.tanh = Real.sinh / Real.cosh from
      funext fun y => Real.tanh_eq_sinh_div_cosh y]
    change HasDerivAt _ (1 - (Real.sinh u / Real.cosh u) ^ 2) u
    rw [div_pow, ← div_self (pow_ne_zero 2 hc), ← sub_div, pow_two (Real.cosh u),
      pow_two (Real.sinh u)]
    simpa only [pow_two] using h
  have h := (ht (x / ε)).comp x ((hasDerivAt_id' x).div_const ε)
  unfold gate
  simpa only [Function.comp_def, div_eq_mul_inv, one_mul] using h

theorem gate_slope_pos {ε : ℝ} (he : 0 < ε) (x : ℝ) :
    0 < deriv (gate ε) x := by
  rw [(gate_derivative ε x).deriv]
  have h := (Real.cosh_pos (x / ε)).ne'
  apply div_pos _ he
  unfold gate
  rw [Real.tanh_eq_sinh_div_cosh, div_pow, ← div_self (pow_ne_zero 2 h),
    ← sub_div, Real.cosh_sq_sub_sinh_sq]
  exact div_pos one_pos (pow_pos (Real.cosh_pos _) 2)

theorem gate_increasing {ε : ℝ} (he : 0 < ε) : StrictMono (gate ε) :=
  strictMono_of_deriv_pos (gate_slope_pos he)

theorem gate_pos {ε x : ℝ} (he : 0 < ε) (hx : 0 < x) : 0 < gate ε x := by
  simpa only [gate, zero_div, Real.tanh_zero] using gate_increasing he hx

theorem gate_slope_decreasing {ε : ℝ} (he : 0 < ε) :
    StrictAntiOn (deriv (gate ε)) (Set.Ici 0) := by
  intro x hx y _ hxy
  have h0 : 0 ≤ gate ε x := by
    simpa only [gate, zero_div, Real.tanh_zero] using
      (gate_increasing he).monotone (show 0 ≤ x from hx)
  have h1 := gate_increasing he hxy
  rw [(gate_derivative ε x).deriv, (gate_derivative ε y).deriv]
  exact div_lt_div_of_pos_right (sub_lt_sub_left (by nlinarith : gate ε x ^ 2 < gate ε y ^ 2) 1) he

theorem gate_concave {ε : ℝ} (he : 0 < ε) :
    StrictConcaveOn ℝ (Set.Ici 0) (gate ε) := by
  have hc : Continuous (gate ε) :=
    continuous_iff_continuousAt.mpr fun x => (gate_derivative ε x).continuousAt
  exact StrictAntiOn.strictConcaveOn_of_deriv (convex_Ici 0) hc.continuousOn
    (fun _ hx _ hy hxy => gate_slope_decreasing he (interior_subset hx) (interior_subset hy) hxy)

theorem gate_le_linear {ε x : ℝ} (he : 0 < ε) (hx : 0 ≤ x) :
    gate ε x ≤ x / ε := by
  have hd (y : ℝ) : HasDerivAt (fun z => z / ε - gate ε z)
      (1 / ε - (1 - gate ε y ^ 2) / ε) y :=
    ((hasDerivAt_id' y).div_const ε).sub (gate_derivative ε y)
  have hm : Monotone (fun z => z / ε - gate ε z) := by
    apply monotone_of_deriv_nonneg (fun y => (hd y).differentiableAt)
    intro y
    rw [(hd y).deriv, ← sub_div]
    exact div_nonneg (by linarith [sq_nonneg (gate ε y)]) he.le
  have h := hm hx
  simp only [gate, zero_div, Real.tanh_zero, sub_zero] at h
  exact sub_nonneg.mp h

end PeriodicBounds


namespace PeriodicBounds

/-- A global minimum (including a seam of a periodic extension) needs no
    one-sided derivative correction. Here w is the entropy derivative. -/
theorem processing_minimum
    (s I v w : ℝ → ℝ) (q e g R eps u : ℝ)
    (hg : 0 < g) (he : 0 < e) (hR : 0 < R) (hε : 0 < eps)
    (hp : ∀ x, 0 < x → 0 < s x)
    (hs : ∀ x, 0 < x → s x ≤ x / eps)
    (hi : ∀ t, 0 < I t)
    (hw : ∀ t, -R ≤ w t)
    (hd : ∀ t, HasDerivAt I (v t) t)
    (hODE : ∀ t, v t = e * s (I t) * w t + g * (q - I t))
    (hu : ∀ t, I u ≤ I t) :
    ∀ t, g * q / (g + e * R / eps) ≤ I t := by
  have hloc : IsLocalMin I u := Filter.Eventually.of_forall hu
  have hzero := hloc.hasDerivAt_eq_zero (hd u)
  rw [hODE u] at hzero
  have ha := mul_le_mul_of_nonneg_left (hw u) (mul_pos he (hp _ (hi u))).le
  have hb := mul_le_mul_of_nonneg_left (hs _ (hi u)) (mul_pos he hR).le
  intro t
  refine le_trans ?_ (hu t)
  apply (div_le_iff₀ (add_pos hg (div_pos (mul_pos he hR) hε))).mpr
  rw [div_eq_mul_inv] at hb ⊢
  linarith only [ha, hb, hzero]

/-- Lower face for gamma from the first equation and processing floor. -/
theorem gamma_minimum
    (γ I : ℝ → ℝ) (a E G b m u : ℝ)
    (ha : 0 < a) (hE : 0 < E) (hG : 0 < G) (hb : 0 < b) (hm : 0 < m)
    (hI : ∀ t, m ≤ I t)
    (hd : ∀ t, HasDerivAt γ (a * E * I t * (1 - γ t / G) - b * γ t) t)
    (hu : ∀ t, γ u ≤ γ t) :
    ∀ t, a * E * m / (b + a * E * m / G) ≤ γ t := by
  have hloc : IsLocalMin γ u := Filter.Eventually.of_forall hu
  have hz := hloc.hasDerivAt_eq_zero (hd u)
  have hA := mul_pos ha hE
  have hB := mul_pos hA (lt_of_lt_of_le hm (hI u))
  have hface : 0 ≤ 1 - γ u / G := by
    by_contra! hn
    have hu' : 0 < γ u := by
      have hx : 0 < γ u / G := by linarith
      have hz' := (lt_div_iff₀ hG).mp hx
      simpa only [zero_mul] using hz'
    linarith only [hz, mul_neg_of_pos_of_neg hB hn, mul_pos hb hu']
  have hcmp := mul_le_mul_of_nonneg_right
    (mul_le_mul_of_nonneg_left (hI u) hA.le) hface
  intro t
  refine le_trans ?_ (hu t)
  apply (div_le_iff₀ (add_pos hb (div_pos (mul_pos hA hm) hG))).mpr
  rw [div_eq_mul_inv] at hz hcmp ⊢
  linarith only [hz, hcmp]

end PeriodicBounds


namespace PeriodicBounds

theorem periodic_minimum_exists
    (f : ℝ → ℝ) (T : ℝ) (hT : 0 < T)
    (hc : Continuous f) (hp : Function.Periodic f T) :
    ∃ u ∈ Set.Icc 0 T, ∀ t, f u ≤ f t := by
  obtain ⟨u, hu, hm⟩ := isCompact_Icc.exists_isMinOn
    (Set.nonempty_Icc.mpr hT.le) hc.continuousOn
  refine ⟨u, hu, ?_⟩
  intro t
  let n : ℤ := ⌊t / T⌋
  have h1 : (n : ℝ) * T ≤ t := (le_div_iff₀ hT).mp (Int.floor_le _)
  have h2 : t < ((n : ℝ) + 1) * T := (div_lt_iff₀ hT).mp (Int.lt_floor_add_one _)
  have hx : t - n • T ∈ Set.Icc (0 : ℝ) T := by
    rw [zsmul_eq_mul]
    constructor <;> linarith
  have heq := hp.zsmul n (t - n • T)
  rw [sub_add_cancel] at heq
  exact le_trans (hm hx) heq.ge

end PeriodicBounds

namespace PeriodicBounds

/-- L is the divergence integral, F the integrated feedback divided by g,
S the unnormalized surplus. The determinant identity is an explicit premise. -/
theorem floquet_bound (L F S T D k g h P : ℝ)
    (hT : 0 < T) (hD : 0 < D) (hk : 0 < k) (hg : 0 < g)
    (hh : 0 < h) (hs : 0 < S) (hf : F ≤ -h * S)
    (hd : L < -T * D - k * S + g * F)
    (hp : P = Real.exp L) :
    0 < P ∧ P < Real.exp (-T * D - (k + g*h)*S) ∧ P < 1 := by
  subst P
  have hl : L < -T * D - (k + g*h)*S := by
    linarith only [hd, mul_le_mul_of_nonneg_left hf hg.le]
  refine ⟨Real.exp_pos _, Real.exp_lt_exp.mpr hl, Real.exp_lt_one_iff.mpr ?_⟩
  linarith only [hl, mul_pos hT hD, mul_pos (add_pos hk (mul_pos hg hh)) hs]

theorem no_unit_pair (P x y : ℝ) (hp : P < 1)
    (hc : P = x^2 + y^2) : x^2 + y^2 ≠ 1 := by
  linarith

/-- Reverse Perron root r and forward product P; the second factor is r*P. -/
theorem reverse_perron_split (P r : ℝ) (hp : 0 < P) (hr : 1 < r)
    (hgap : 1 < r * (r * P)) :
    0 < 1/r ∧ 1/r < r*P ∧ 1/r < 1 := by
  have h : 0 < r := lt_trans zero_lt_one hr
  refine ⟨div_pos one_pos h, (div_lt_iff₀ h).mpr ?_, (div_lt_iff₀ h).mpr ?_⟩
  · linarith
  · simpa using hr

end PeriodicBounds

namespace PeriodicBounds

/-- Contradiction from the three velocity-energy estimates on a proposed cycle. -/
theorem small_gain_exclusion (A D P Q e X Y Z : ℝ)
    (ha : 0 < A) (hd : 0 < D) (he : 0 < e) (hq : 0 ≤ Q)
    (hz : 0 < Z) (hx : A*X ≤ P*Z) (hy : D*Y ≤ Q*X)
    (hi : Z < e*Y) (hgain : e*P*Q ≤ A*D) : False := by
  linarith only [mul_le_mul_of_nonneg_left hx (mul_nonneg he.le hq),
    mul_le_mul_of_nonneg_left hy (mul_pos he ha).le,
    mul_lt_mul_of_pos_left hi (mul_pos ha hd),
    mul_le_mul_of_nonneg_right hgain hz.le]

end PeriodicBounds

open MeasureTheory Set
namespace PeriodicBounds

theorem tanh_cycle (I H v w : ℝ → ℝ) (q e g T ε R : ℝ)
    (hT : 0 < T) (hg : 0 < g) (he : 0 < e) (hε : 0 < ε)
    (hq : 0 < q) (hR : 0 < R)
    (hi : ∀ t, 0 < I t) (hw : ∀ t, -R ≤ w t)
    (hd : ∀ t, HasDerivAt I (v t) t)
    (hdH : ∀ t, HasDerivAt H (w t) t)
    (ho : ∀ t, v t = e * gate ε (I t) * w t + g * (q - I t))
    (hp : Function.Periodic I T) (hh : H T = H 0)
    (hv : ∃ t ∈ Icc (0:ℝ) T, I t ≠ q) :
    (0 < ∫ t in (0:ℝ)..T, I t-q) ∧
    ((∫ t in (0:ℝ)..T, (I t-q)*deriv (gate ε) (I t)/gate ε (I t))
        ≤ -(2*gate ε (g*q/(g+e*R/ε))/ε) * (∫ t in (0:ℝ)..T, I t-q)) := by
  have hc : Continuous I := continuous_iff_continuousAt.mpr fun t => (hd t).continuousAt
  obtain ⟨u, _, hu⟩ := periodic_minimum_exists I T hT hc hp
  have hmin := processing_minimum (gate ε) I v w q e g R ε u hg he hR hε
    (fun _ h => gate_pos hε h) (fun _ h => gate_le_linear hε h.le) hi hw hd ho hu
  have hj := div_pos (mul_pos he hR) hε
  have hm := div_pos (mul_pos hg hq) (add_pos hg hj)
  have hmq : g*q/(g+e*R/ε) ≤ q := by
    apply (div_le_iff₀ (add_pos hg hj)).mpr
    linarith only [mul_pos hq hj]
  have hs : Continuous (gate ε) :=
    continuous_iff_continuousAt.mpr fun x => (gate_derivative ε x).continuousAt
  have ht : I T = I 0 := by simpa using hp 0
  obtain ⟨h1,h2⟩ := ode_surplus_feedback (gate ε) I H v w q e g _ T ε
    hT hg hε hs (gate_increasing hε) (gate_pos hε hm)
    hmin hmq hc hd hdH ho ht hh hv
  refine ⟨h1, ?_⟩
  have hder (x : ℝ) := (gate_derivative ε x).deriv
  simp only [hder]
  exact h2

end PeriodicBounds

namespace PeriodicBounds

/-- Squared-radius polynomial with beta1=-a*b and beta2=a+b. -/
theorem radial_two_roots (a b : ℝ) (ha : 0 < a) (hab : a < b) :
    (∀ u : ℝ, -a*b + (a+b)*u - u^2 = 0 ↔ u = a ∨ u = b) ∧
    0 < 2*a*((a+b)-2*a) ∧ 2*b*((a+b)-2*b) < 0 ∧
    (a+b)^2 + 4*(-a*b) = (b-a)^2 := by
  constructor
  · intro u
    rw [show -a*b + (a+b)*u - u^2 = (u-a)*(b-u) by ring,
        mul_eq_zero, sub_eq_zero, sub_eq_zero, show (b = u) ↔ (u = b) from eq_comm]
  refine ⟨mul_pos (mul_pos (by norm_num) ha) (by linarith),
    mul_neg_of_pos_of_neg (mul_pos (by norm_num) (ha.trans hab)) (by linarith), ?_⟩
  ring

end PeriodicBounds

namespace PeriodicBounds
theorem inclusion_margin (u a b x y r : ℝ)
    (hx : |x| ≤ r) (hy : |y| ≤ r)
    (h : |u| + (|a| + |b|)*r < r) :
    |u + a*x + b*y| < r := by
  have ha := mul_le_mul_of_nonneg_left hx (abs_nonneg a)
  have hb := mul_le_mul_of_nonneg_left hy (abs_nonneg b)
  have ht := abs_add_le (u + a*x) (b*y)
  have hs := abs_add_le u (a*x)
  rw [abs_mul] at ht hs
  linarith
end PeriodicBounds
