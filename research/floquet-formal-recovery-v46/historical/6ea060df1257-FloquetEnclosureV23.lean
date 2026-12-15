import Mathlib

namespace FloquetEnclosureV22
open Set MeasureTheory
open scoped Topology
set_option maxHeartbeats 12000000

-- An absolute derivative bound gives a displacement bound. Only interior
-- derivatives are needed; continuity at the two endpoints suffices.
theorem scalar_displacement (f d : ℝ → ℝ) (T B : ℝ)
    (hT : 0 ≤ T) (hc : Continuous f)
    (hd : ∀ t ∈ Ioo 0 T, HasDerivAt f (d t) t)
    (hb : ∀ t ∈ Ioo 0 T, |d t| ≤ B) :
    |f T - f 0| ≤ B*T := by
  let p : ℝ → ℝ := fun t => f t - B*t
  let n : ℝ → ℝ := fun t => -f t - B*t
  have hp : AntitoneOn p (Icc 0 T) := by
    apply antitoneOn_of_deriv_nonpos (convex_Icc 0 T)
    · exact (hc.sub (continuous_const.mul continuous_id)).continuousOn
    · intro t ht
      rw [interior_Icc] at ht
      have h := (hd t ht).sub ((hasDerivAt_id t).const_mul B)
      exact h.differentiableAt.differentiableWithinAt
    · intro t ht
      rw [interior_Icc] at ht
      have h : HasDerivAt p (d t - B) t := by
        have h₀ := (hd t ht).sub ((hasDerivAt_id t).const_mul B)
        first
        | change HasDerivAt p (d t - B * 1) t at h₀
          simpa only [mul_one] using h₀
        | convert h₀ using 1 <;> simp [p, id, Pi.sub_apply]
      rw [h.deriv]
      exact sub_nonpos.mpr (le_trans (le_abs_self _) (hb t ht))
  have hn : AntitoneOn n (Icc 0 T) := by
    apply antitoneOn_of_deriv_nonpos (convex_Icc 0 T)
    · exact (hc.neg.sub (continuous_const.mul continuous_id)).continuousOn
    · intro t ht
      rw [interior_Icc] at ht
      have h := (hd t ht).neg.sub ((hasDerivAt_id t).const_mul B)
      exact h.differentiableAt.differentiableWithinAt
    · intro t ht
      rw [interior_Icc] at ht
      have h : HasDerivAt n (-d t - B) t := by
        have h₀ := (hd t ht).neg.sub ((hasDerivAt_id t).const_mul B)
        first
        | change HasDerivAt n (-d t - B * 1) t at h₀
          simpa only [mul_one] using h₀
        | convert h₀ using 1 <;> simp [n, id, Pi.sub_apply, Pi.neg_apply]
      rw [h.deriv]
      exact sub_nonpos.mpr (le_trans (neg_le_abs _) (hb t ht))
  have h0 : (0 : ℝ) ∈ Icc 0 T := ⟨le_rfl,hT⟩
  have h1 : T ∈ Icc 0 T := ⟨hT,le_rfl⟩
  have a := hp h0 h1 hT
  have b := hn h0 h1 hT
  dsimp [p] at a
  dsimp [n] at b
  exact abs_le.mpr ⟨by linarith, by linarith⟩

-- The first-exit lemma used for an a priori tube. The derivative bound
-- is required only while the curve is strictly inside the proposed tube.
-- The curve's existence and continuity are explicit inputs.
theorem tube_first_exit
    (x d : ℝ → Fin 3 → ℝ) (r B : Fin 3 → ℝ) (T : ℝ)
    (hT : 0 ≤ T) (hr : ∀ i, 0 < r i) (hB : ∀ i, 0 ≤ B i)
    (hmarg : ∀ i, T * B i < r i)
    (hc : ∀ i, Continuous (fun t => x t i))
    (hd : ∀ t ∈ Ioo 0 T, (∀ i, |x t i-x 0 i| < r i) →
       ∀ i, HasDerivAt (fun s => x s i) (d t i) t ∧ |d t i| ≤ B i) :
    ∀ t ∈ Icc 0 T, ∀ i, |x t i-x 0 i| < r i := by
  let v : ℝ → Fin 3 → ℝ := fun t i => r i - |x t i-x 0 i|
  let m : ℝ → ℝ := fun t => min (min (v t 0) (v t 1)) (v t 2)
  have hv (i : Fin 3) : Continuous (fun t => v t i) :=
    continuous_const.sub ((hc i).sub continuous_const).abs
  have hm : Continuous m := Continuous.inf (Continuous.inf (hv 0) (hv 1)) (hv 2)
  have hmle (t : ℝ) (i : Fin 3) : m t ≤ v t i := by
    fin_cases i
    · exact le_trans (min_le_left _ _) (min_le_left _ _)
    · exact le_trans (min_le_left _ _) (min_le_right _ _)
    · exact min_le_right _ _
  have hmchoose (t : ℝ) : ∃ i : Fin 3, m t = v t i := by
    dsimp [m]
    by_cases h01 : v t 0 ≤ v t 1
    · rw [min_eq_left h01]
      by_cases h02 : v t 0 ≤ v t 2
      · exact ⟨0, min_eq_left h02⟩
      · exact ⟨2, min_eq_right (le_of_not_ge h02)⟩
    · rw [min_eq_right (le_of_not_ge h01)]
      by_cases h12 : v t 1 ≤ v t 2
      · exact ⟨1, min_eq_left h12⟩
      · exact ⟨2, min_eq_right (le_of_not_ge h12)⟩
  intro t ht i
  by_contra! hfail
  have htbad : m t ≤ 0 := le_trans (hmle t i) (sub_nonpos.mpr hfail)
  let bad : Set ℝ := Icc 0 T ∩ {s | m s ≤ 0}
  have hbcompact : IsCompact bad := isCompact_Icc.inter_right (isClosed_le hm continuous_const)
  obtain ⟨a, ha, hmin⟩ := hbcompact.exists_isMinOn
    (show bad.Nonempty from ⟨t, ht, htbad⟩) continuous_id.continuousOn
  have ha0 : 0 ≤ a := ha.1.1
  have haT : a ≤ T := ha.1.2
  have habad : m a ≤ 0 := ha.2
  have inside (s : ℝ) (hs : s ∈ Ioo 0 a) (j : Fin 3) :
      |x s j-x 0 j| < r j := by
    have hms : 0 < m s := by
      by_contra! hbad
      have hmem : s ∈ bad := ⟨⟨hs.1.le, le_trans hs.2.le haT⟩, hbad⟩
      have hle : a ≤ s := hmin hmem
      exact (not_le_of_gt hs.2) hle
    exact sub_pos.mp (lt_of_lt_of_le hms (hmle s j))
  obtain ⟨j,hj⟩ := hmchoose a
  have hjbad : r j ≤ |x a j-x 0 j| := by
    rw [hj] at habad
    exact sub_nonpos.mp habad
  have hda (s : ℝ) (hs : s ∈ Ioo 0 a) :=
    hd s ⟨hs.1, lt_of_lt_of_le hs.2 haT⟩ (inside s hs) j
  have hdisp := scalar_displacement (fun s => x s j) (fun s => d s j) a (B j)
    ha0 (hc j) (fun s hs => (hda s hs).1) (fun s hs => (hda s hs).2)
  have hle : a * B j ≤ T * B j := mul_le_mul_of_nonneg_right haT (hB j)
  rw [mul_comm (B j) a] at hdisp
  exact (not_lt_of_ge (le_trans hjbad (le_trans hdisp hle))) (hmarg j)

-- A displacement bound around a point in a starting interval gives
-- membership in the interval enlarged by the tube radius.
theorem enlarged_interval (x x0 l u r : ℝ)
    (hl : l ≤ x0) (hu : x0 ≤ u) (hx : |x-x0| < r) :
    l-r < x ∧ x < u+r := by
  obtain ⟨a,b⟩ := abs_lt.mp hx
  constructor <;> linarith

-- One real integration segment, independent of the source of the bound.
theorem segment_integral (q : ℝ → ℝ) (a b Q : ℝ)
    (hc : Continuous q) (hab : a ≤ b)
    (hbound : ∀ t ∈ Icc a b, q t ≤ Q) :
    (∫ t in a..b, q t) ≤ (b-a)*Q := by
  have h := intervalIntegral.integral_mono_on hab
    (hc.intervalIntegrable a b)
    (continuous_const.intervalIntegrable a b : IntervalIntegrable (fun _ : ℝ => Q) volume a b)
    hbound
  simpa [intervalIntegral.integral_const, smul_eq_mul] using h

-- Glue an arbitrary finite chain of adjacent intervals and their bounds.
theorem partition_integral (q : ℝ → ℝ) (a : ℕ → ℝ) (Q : ℕ → ℝ)
    (hc : Continuous q) (n : ℕ)
    (horder : ∀ k < n, a k ≤ a (k+1))
    (hbound : ∀ k < n, ∀ t ∈ Icc (a k) (a (k+1)), q t ≤ Q k) :
    (∫ t in a 0..a n, q t) ≤ ∑ k ∈ Finset.range n, (a (k+1)-a k)*Q k := by
  induction n with
  | zero => simp
  | succ n ih =>
    have ha := ih (fun k hk => horder k (by omega)) (fun k hk => hbound k (by omega))
    have hb := segment_integral q (a n) (a (n+1)) (Q n) hc
      (horder n (by omega)) (hbound n (by omega))
    rw [Finset.sum_range_succ, ← intervalIntegral.integral_add_adjacent_intervals
      (hc.intervalIntegrable (a 0) (a n)) (hc.intervalIntegrable (a n) (a (n+1)))]
    exact add_le_add ha hb

-- The true return can be earlier or later than the nominal endpoint.
-- The signed correction must be bounded in both directions.
theorem signed_cap_integral (q : ℝ → ℝ) (a b C δ : ℝ)
    (hc : Continuous q) (hC : 0 ≤ C) (ht : |b-a| ≤ δ)
    (hbound : ∀ t ∈ Icc (min a b) (max a b), |q t| ≤ C) :
    (∫ t in a..b, q t) ≤ δ*C := by
  by_cases hab : a ≤ b
  · have h := segment_integral q a b C hc hab (fun t ht =>
      le_trans (le_abs_self _) (hbound t (by simpa [min_eq_left hab,max_eq_right hab] using ht)))
    have ht' : b-a ≤ δ := le_trans (le_abs_self _) ht
    exact le_trans h (mul_le_mul_of_nonneg_right ht' hC)
  · have hba : b ≤ a := le_of_not_ge hab
    have h := segment_integral (fun t => -q t) b a C hc.neg hba (fun t ht =>
      le_trans (neg_le_abs _) (hbound t (by simpa [min_eq_right hba,max_eq_left hba] using ht)))
    rw [intervalIntegral.integral_neg, ← intervalIntegral.integral_symm b a] at h
    have ht' : a-b ≤ δ := by
      have h0 := (abs_le.mp ht).1
      linarith
    exact le_trans h (mul_le_mul_of_nonneg_right ht' hC)

-- A negative ledger total plus a signed cap is sufficient, once the
-- actual pointwise bounds have been proved.
theorem integral_certificate (q : ℝ → ℝ) (a : ℕ → ℝ) (Q : ℕ → ℝ)
    (n : ℕ) (T C δ margin : ℝ) (hc : Continuous q) (ha0 : a 0 = 0)
    (horder : ∀ k < n, a k ≤ a (k+1))
    (hbound : ∀ k < n, ∀ t ∈ Icc (a k) (a (k+1)), q t ≤ Q k)
    (hC : 0 ≤ C) (ht : |T-a n| ≤ δ)
    (hcap : ∀ t ∈ Icc (min (a n) T) (max (a n) T), |q t| ≤ C)
    (hsum : (∑ k ∈ Finset.range n, (a (k+1)-a k)*Q k) + δ*C ≤ margin)
    (hneg : margin < 0) :
    (∫ t in (0 : ℝ)..T, q t) ≤ margin ∧ Real.exp (∫ t in (0 : ℝ)..T, q t) < 1 := by
  have h1 := partition_integral q a Q hc n horder hbound
  have h2 := signed_cap_integral q (a n) T C δ hc hC ht hcap
  have h := le_trans (add_le_add h1 h2) hsum
  rw [intervalIntegral.integral_add_adjacent_intervals (hc.intervalIntegrable (a 0) (a n))
    (hc.intervalIntegrable (a n) T), ha0] at h
  exact ⟨h, Real.exp_lt_one_iff.mpr (lt_of_le_of_lt h hneg)⟩

#print axioms scalar_displacement
#print axioms tube_first_exit
#print axioms enlarged_interval
#print axioms segment_integral
#print axioms partition_integral
#print axioms signed_cap_integral
#print axioms integral_certificate
end FloquetEnclosureV22
