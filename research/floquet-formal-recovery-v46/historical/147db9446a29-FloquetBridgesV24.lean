import Mathlib

namespace FloquetV24
open Set
set_option maxHeartbeats 2000000

-- A preconditioned residual vanishes at its fixed point if the
-- preconditioner has trivial kernel. No numerical enclosure assumed here.
theorem preconditioned_root {V : Type*} [AddCommGroup V]
    (R C : V → V) (x : V) (hC : ∀ v, C v = 0 → v = 0)
    (h : x - C (R x) = x) : R x = 0 := by
  apply hC
  have he : x + -C (R x) = x + 0 := by simpa [sub_eq_add_neg] using h
  have hn := add_left_cancel he
  simpa using hn

-- The two-dimensional differentiated fixed point equations imply the
-- determinant relation even at the turning point (no inverse of P'-I).
theorem cramer_det (a b c d p q z g : ℝ)
    (h1 : (a-1)+b*z+g*p=0)
    (h2 : c+(d-1)*z+g*q=0) :
    (a-1)*(d-1)-b*c = -g*(p*(d-1)-q*b) := by
  linear_combination (d-1)*h1-b*h2

theorem cramer_multiplier (a b c d p q z g small large : ℝ)
    (h1 : (a-1)+b*z+g*p=0)
    (h2 : c+(d-1)*z+g*q=0)
    (htr : small+large=a+d) (hdet : small*large=a*d-b*c)
    (hs : small ≠ 1) :
    large-1 = g*(p*(d-1)-q*b)/(1-small) := by
  have hD := cramer_det a b c d p q z g h1 h2
  apply (eq_div_iff (sub_ne_zero.mpr (Ne.symm hs))).2
  linear_combination -hD + htr - hdet

-- Sign relation that also works inside the fold bracket, pointwise.
theorem multiplier_sign (g M small large : ℝ)
    (hM : 0 < M) (hs : small < 1)
    (h : large-1 = g*M/(1-small)) :
    (large < 1 ↔ g < 0) ∧ (large = 1 ↔ g = 0) ∧
    (1 < large ↔ 0 < g) := by
  have hd : 0 < 1-small := sub_pos.mpr hs
  have he : (large-1)*(1-small)=g*M := (eq_div_iff hd.ne').mp h
  constructor
  · constructor
    · intro hl
      by_contra! hg
      have hn := mul_nonneg hg hM.le
      have hp := mul_neg_of_neg_of_pos (sub_neg.mpr hl) hd
      linarith
    · intro hg
      by_contra! hl
      have hn := mul_nonneg (sub_nonneg.mpr hl) hd.le
      have hp := mul_neg_of_neg_of_pos hg hM
      linarith
  · constructor
    · constructor
      · intro hl
        have hz : g*M=0 := by rw [hl] at he; linarith
        exact (mul_eq_zero.mp hz).resolve_right hM.ne'
      · intro hg
        rw [hg] at he
        have hz : (large-1)*(1-small)=0 := by simpa using he
        exact sub_eq_zero.mp ((mul_eq_zero.mp hz).resolve_right hd.ne')
    · constructor
      · intro hl
        by_contra! hg
        have hn := mul_nonpos_of_nonpos_of_nonneg hg hM.le
        have hp := mul_pos (sub_pos.mpr hl) hd
        linarith
      · intro hg
        by_contra! hl
        have hn := mul_nonpos_of_nonpos_of_nonneg (sub_nonpos.mpr hl) hd.le
        have hp := mul_pos hg hM
        linarith

-- One turning point on the family, from a negative/positive exterior
-- derivative and strict positive second derivative in the central bracket.
theorem unique_fold (f d : ℝ → ℝ) (a l r b : ℝ)
    (hal : a ≤ l) (hlr : l < r) (hrb : r ≤ b)
    (hc : Continuous f)
    (hder : ∀ t ∈ Ioo l r, HasDerivAt f (d t) t)
    (hcurv : ∀ t ∈ Ioo l r, 0 < d t)
    (hleft : ∀ t ∈ Icc a l, f t < 0)
    (hright : ∀ t ∈ Icc r b, 0 < f t) :
    ∃! t, t ∈ Icc a b ∧ f t = 0 := by
  have hl := hleft l ⟨hal,le_rfl⟩
  have hr := hright r ⟨le_rfl,hrb⟩
  have hm : StrictMonoOn f (Icc l r) := by
    apply strictMonoOn_of_deriv_pos (convex_Icc l r) hc.continuousOn
    intro t ht
    rw [interior_Icc] at ht
    rw [(hder t ht).deriv]
    exact hcurv t ht
  have hz : (0 : ℝ) ∈ Icc (f l) (f r) := ⟨hl.le,hr.le⟩
  obtain ⟨t,ht,htz⟩ := intermediate_value_Icc hlr.le hc.continuousOn hz
  refine ⟨t,⟨⟨le_trans hal ht.1,le_trans ht.2 hrb⟩,htz⟩,?_⟩
  intro u hu
  have hul : l ≤ u := by
    by_contra! h
    have hneg := hleft u ⟨hu.1.1,h.le⟩
    linarith [hu.2]
  have hur : u ≤ r := by
    by_contra! h
    have hpos := hright u ⟨h.le,hu.1.2⟩
    linarith [hu.2]
  exact hm.injOn ⟨hul,hur⟩ ht (hu.2.trans htz.symm)

-- Banach existence and uniqueness on a nonempty complete subtype.
-- The enclosure checker must separately establish self-mapping and contraction.
theorem fixed_point_exists_unique {X : Type*} [MetricSpace X]
    [CompleteSpace X] [Nonempty X] (F : X → X) (k : NNReal)
    (h : ContractingWith k F) : ∃! x, F x = x := by
  refine ⟨ContractingWith.fixedPoint F h, h.fixedPoint_isFixedPt, ?_⟩
  intro x hx
  exact h.fixedPoint_unique hx

-- Self-map from a residual bound and a Lipschitz bound on a closed ball.
theorem ball_selfmap {X : Type*} [MetricSpace X]
    (F : X → X) (c : X) (r a L : ℝ)
    (hres : dist (F c) c ≤ a)
    (hL : 0 ≤ L)
    (hlip : ∀ x ∈ Metric.closedBall c r, dist (F x) (F c) ≤ L * dist x c)
    (hmargin : a + L*r < r) :
    ∀ x ∈ Metric.closedBall c r, dist (F x) c < r := by
  intro x hx
  have hxc : dist x c ≤ r := hx
  have hmul := mul_le_mul_of_nonneg_left hxc hL
  have htri := dist_triangle (F x) (F c) c
  have hbound := hlip x hx
  linarith

#print axioms preconditioned_root
#print axioms cramer_det
#print axioms cramer_multiplier
#print axioms multiplier_sign
#print axioms unique_fold
#print axioms fixed_point_exists_unique
#print axioms ball_selfmap
end FloquetV24
