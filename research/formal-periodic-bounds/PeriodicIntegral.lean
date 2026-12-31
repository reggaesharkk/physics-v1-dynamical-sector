import PeriodicBounds
import Mathlib.MeasureTheory.Integral.IntervalIntegral.Basic

open MeasureTheory Set

noncomputable section

namespace PeriodicBounds

theorem integrated_surplus
    (s I : ℝ → ℝ)
    (q T : ℝ)
    (hT : 0 < T)
    (hs : Continuous s)
    (hI : Continuous I)
    (hm : StrictMono s)
    (hp : ∀ t, 0 < s (I t))
    (hbalance :
      (∫ t in (0:ℝ)..T,
        (I t-q)/s (I t)) = 0)
    (hv : ∃ t ∈ Icc (0:ℝ) T, I t ≠ q) :
    0 < ∫ t in (0:ℝ)..T, I t-q := by

  let A : ℝ → ℝ :=
    fun t => (I t-q)/s (I t)

  let S : ℝ → ℝ :=
    fun t => surplus s q (I t)

  have hA : Continuous A :=
    (hI.sub continuous_const).div
      (hs.comp hI)
      (fun t => ne_of_gt (hp t))

  have hS : Continuous S := by
    dsimp [S, surplus]
    exact ((hI.sub continuous_const).mul
      ((hs.comp hI).sub continuous_const)).div
      (hs.comp hI)
      (fun t => ne_of_gt (hp t))

  have hpos : 0 < ∫ t in (0:ℝ)..T, S t := by
    apply intervalIntegral.integral_pos
      hT hS.continuousOn
    · intro t ht
      exact surplus_nonneg s hm q (I t) (hp t)
    · obtain ⟨t, ht, hn⟩ := hv
      exact ⟨t, ht,
        surplus_strict s hm q (I t) (hp t) hn⟩

  have hQAcont :
      Continuous (fun t : ℝ => s q * A t) :=
    continuous_const.mul hA

  have hQA :
      IntervalIntegrable
        (fun t : ℝ => s q * A t) volume 0 T :=
    hQAcont.intervalIntegrable 0 T

  have hSI :
      IntervalIntegrable S volume 0 T :=
    hS.intervalIntegrable 0 T

  have hAdd :
      (∫ t in (0:ℝ)..T, s q * A t + S t) =
      (∫ t in (0:ℝ)..T, s q * A t) +
      (∫ t in (0:ℝ)..T, S t) := by
    simpa only [Pi.add_apply] using
      (intervalIntegral.integral_add hQA hSI)

  have heq :
      (fun t => I t-q) =
      (fun t => s q * A t + S t) := by
    funext t
    exact mean_split s q (I t) (hp t)

  have hAz : (∫ t in (0:ℝ)..T, A t) = 0 :=
    hbalance

  rw [heq,
    hAdd,
    intervalIntegral.integral_const_mul,
    hAz, mul_zero, zero_add]

  exact hpos

theorem integrated_feedback
    (s I : ℝ → ℝ)
    (q T eps m : ℝ)
    (hT : 0 < T)
    (he : 0 < eps)
    (hs : Continuous s)
    (hI : Continuous I)
    (hm : StrictMono s)
    (hp : ∀ t, 0 < s (I t))
    (hx : ∀ t, s m ≤ s (I t))
    (hq : s m ≤ s q)
    (hbalance :
      (∫ t in (0:ℝ)..T,
        (I t-q)/s (I t)) = 0) :
    (∫ t in (0:ℝ)..T,
      (I t-q)*((1-(s (I t))^2)/eps)/s (I t))
      ≤ -(2*s m/eps) *
        (∫ t in (0:ℝ)..T, I t-q) := by

  let A : ℝ → ℝ :=
    fun t => (I t-q)/s (I t)

  let S : ℝ → ℝ :=
    fun t => surplus s q (I t)

  let F : ℝ → ℝ :=
    fun t =>
      (I t-q)*((1-(s (I t))^2)/eps)/s (I t)

  let d : ℝ := (1-(s q)^2)/eps
  let k : ℝ := 2*s m/eps

  have hA : Continuous A :=
    (hI.sub continuous_const).div
      (hs.comp hI)
      (fun t => ne_of_gt (hp t))

  have hS : Continuous S := by
    dsimp [S, surplus]
    exact ((hI.sub continuous_const).mul
      ((hs.comp hI).sub continuous_const)).div
      (hs.comp hI)
      (fun t => ne_of_gt (hp t))

  have hF : Continuous F := by
    dsimp [F]
    exact ((hI.sub continuous_const).mul
      ((continuous_const.sub
        ((hs.comp hI).pow 2)).div_const eps)).div
      (hs.comp hI)
      (fun t => ne_of_gt (hp t))

  have hAz : (∫ t in (0:ℝ)..T, A t) = 0 :=
    hbalance

  have hQAcont :
      Continuous (fun t : ℝ => s q * A t) :=
    continuous_const.mul hA

  have hQA :
      IntervalIntegrable
        (fun t : ℝ => s q * A t) volume 0 T :=
    hQAcont.intervalIntegrable 0 T

  have hSI :
      IntervalIntegrable S volume 0 T :=
    hS.intervalIntegrable 0 T

  have hAdd :
      (∫ t in (0:ℝ)..T, s q * A t + S t) =
      (∫ t in (0:ℝ)..T, s q * A t) +
      (∫ t in (0:ℝ)..T, S t) := by
    simpa only [Pi.add_apply] using
      (intervalIntegral.integral_add hQA hSI)

  have heq :
      (fun t => I t-q) =
      (fun t => s q * A t + S t) := by
    funext t
    exact mean_split s q (I t) (hp t)

  have hmean :
      (∫ t in (0:ℝ)..T, I t-q) =
      ∫ t in (0:ℝ)..T, S t := by
    rw [heq,
      hAdd,
      intervalIntegral.integral_const_mul,
      hAz, mul_zero, zero_add]

  have hpoint : ∀ t, F t ≤ d*A t-k*S t := by
    intro t

    have h := feedback_bound
      s hm q (I t) eps m
      (hp t) he (hx t) hq

    have hid :
        F t-d*A t =
        (I t-q) *
          ((1-(s (I t))^2)/eps -
           (1-(s q)^2)/eps) / s (I t) := by
      dsimp [F, d, A]
      ring

    have hb : F t-d*A t ≤ -k*S t := by
      rw [hid]
      exact h
    linarith only [hb]

  have hR : Continuous
      (fun t => d*A t-k*S t) :=
    (continuous_const.mul hA).sub
      (continuous_const.mul hS)

  have hDAcont :
      Continuous (fun t : ℝ => d * A t) :=
    continuous_const.mul hA

  have hKScont :
      Continuous (fun t : ℝ => k * S t) :=
    continuous_const.mul hS

  have hDA :
      IntervalIntegrable
        (fun t : ℝ => d * A t) volume 0 T :=
    hDAcont.intervalIntegrable 0 T

  have hKS :
      IntervalIntegrable
        (fun t : ℝ => k * S t) volume 0 T :=
    hKScont.intervalIntegrable 0 T

  have hSub :
      (∫ t in (0:ℝ)..T, d*A t-k*S t) =
      (∫ t in (0:ℝ)..T, d*A t) -
      (∫ t in (0:ℝ)..T, k*S t) := by
    simpa only [Pi.sub_apply] using
      (intervalIntegral.integral_sub hDA hKS)

  have hInt :
      (∫ t in (0:ℝ)..T, F t) ≤
      (∫ t in (0:ℝ)..T, d*A t-k*S t) :=
    intervalIntegral.integral_mono_on
      hT.le
      (hF.intervalIntegrable 0 T)
      (hR.intervalIntegrable 0 T)
      (fun t _ => hpoint t)

  rw [hSub,
      intervalIntegral.integral_const_mul,
      intervalIntegral.integral_const_mul,
      hAz, mul_zero, zero_sub] at hInt

  rw [hmean]

  change (∫ t in (0:ℝ)..T, F t) ≤
    -k * (∫ t in (0:ℝ)..T, S t)

  simpa only [neg_mul] using hInt

#print axioms integrated_surplus
#print axioms integrated_feedback

end PeriodicBounds
