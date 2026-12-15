import Mathlib

namespace FloquetV25
open Set
set_option maxHeartbeats 3000000

-- Scalar Lagrange remainder with the normalized coefficient used by jet().
theorem normalized_lagrange (f : ℝ → ℝ) (a b : ℝ) (n : ℕ)
    (hab : a ≠ b)
    (hf : ContDiffOn ℝ (n + 1) f (uIcc a b)) :
    ∃ t ∈ uIoo a b,
      f b = taylorWithinEval f n (uIcc a b) a b +
        (iteratedDeriv (n + 1) f t / (Nat.factorial (n + 1) : ℝ)) *
          (b - a) ^ (n + 1) := by
  obtain ⟨t, ht, he⟩ := taylor_mean_remainder_lagrange_iteratedDeriv hab hf
  refine ⟨t, ht, ?_⟩
  calc
    f b = taylorWithinEval f n (uIcc a b) a b +
        (f b - taylorWithinEval f n (uIcc a b) a b) := by ring
    _ = _ := by rw [he]; ring

-- Exact coefficient normalization and interval addition for a forward step.
theorem remainder_interval (p c h l u pl pu : ℝ) (n : ℕ)
    (hh : 0 ≤ h) (hc : c ∈ Icc l u) (hp : p ∈ Icc pl pu) :
    p + c*h^n ∈ Icc (pl+l*h^n) (pu+u*h^n) := by
  have hn : 0 ≤ h^n := pow_nonneg hh _
  exact ⟨add_le_add hp.1 (mul_le_mul_of_nonneg_right hc.1 hn),
    add_le_add hp.2 (mul_le_mul_of_nonneg_right hc.2 hn)⟩

-- The actual endpoint is enclosed, provided the polynomial and all possible
-- normalized remainder coefficients are enclosed. The jet recurrence and
-- evaluation of these hypotheses are intentionally not assumed to be verified.
theorem taylor_endpoint_interval (f : ℝ → ℝ) (a b l u pl pu : ℝ) (n : ℕ)
    (hab : a < b)
    (hf : ContDiffOn ℝ (n + 1) f (uIcc a b))
    (hp : taylorWithinEval f n (uIcc a b) a b ∈ Icc pl pu)
    (hc : ∀ t ∈ uIoo a b,
      iteratedDeriv (n + 1) f t / (Nat.factorial (n + 1) : ℝ) ∈ Icc l u) :
    f b ∈ Icc (pl+l*(b-a)^(n+1)) (pu+u*(b-a)^(n+1)) := by
  obtain ⟨t, ht, he⟩ := normalized_lagrange f a b n hab.ne hf
  rw [he]
  exact remainder_interval
    (taylorWithinEval f n (uIcc a b) a b)
    (iteratedDeriv (n + 1) f t / (Nat.factorial (n + 1) : ℝ))
    (b - a) l u pl pu (n + 1)
    (sub_nonneg.mpr hab.le) (hc t ht) hp

-- One Horner step for a positive step size. Iterating this lemma proves
-- interval evaluation once each coefficient enclosure has been established.
theorem horner_step (a v h al au vl vu : ℝ)
    (hh : 0 ≤ h) (ha : a ∈ Icc al au) (hv : v ∈ Icc vl vu) :
    a+v*h ∈ Icc (al+vl*h) (au+vu*h) := by
  exact ⟨add_le_add ha.1 (mul_le_mul_of_nonneg_right hv.1 hh),
    add_le_add ha.2 (mul_le_mul_of_nonneg_right hv.2 hh)⟩

-- A whole coordinatewise state step: the Lagrange points may differ across
-- coordinates. No common intermediate point for a vector is assumed.
theorem coordinate_step {ι : Type*} (f : ι → ℝ → ℝ)
    (a b : ℝ) (n : ℕ) (l u pl pu : ι → ℝ)
    (hab : a < b)
    (hf : ∀ i, ContDiffOn ℝ (n + 1) (f i) (uIcc a b))
    (hp : ∀ i, taylorWithinEval (f i) n (uIcc a b) a b ∈ Icc (pl i) (pu i))
    (hc : ∀ i, ∀ t ∈ uIoo a b,
      iteratedDeriv (n + 1) (f i) t / (Nat.factorial (n + 1) : ℝ) ∈ Icc (l i) (u i)) :
    ∀ i, f i b ∈ Icc (pl i+l i*(b-a)^(n+1)) (pu i+u i*(b-a)^(n+1)) := by
  intro i
  exact taylor_endpoint_interval (f i) a b (l i) (u i) (pl i) (pu i) n hab
    (hf i) (hp i) (hc i)

#print axioms normalized_lagrange
#print axioms remainder_interval
#print axioms taylor_endpoint_interval
#print axioms horner_step
#print axioms coordinate_step
end FloquetV25
