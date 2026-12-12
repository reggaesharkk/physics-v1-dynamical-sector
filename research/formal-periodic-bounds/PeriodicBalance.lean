import PeriodicIntegral
import Mathlib.MeasureTheory.Integral.IntervalIntegral.FundThmCalculus

open MeasureTheory Set

noncomputable section

namespace PeriodicBounds

def gatePrimitive (s : ℝ → ℝ) (m x : ℝ) : ℝ :=
  ∫ u in m..x, 1 / s (max m u)

set_option backward.isDefEq.respectTransparency false in
theorem primitive_derivative
    (s : ℝ → ℝ)
    (m x : ℝ)
    (hs : Continuous s)
    (hm : StrictMono s)
    (hp : 0 < s m)
    (hx : m ≤ x) :
    HasDerivAt (gatePrimitive s m) (1/s x) x := by
  have hc : Continuous (fun u : ℝ => max m u) :=
    continuous_const.max continuous_id
  have hsc : Continuous (fun u : ℝ => s (max m u)) :=
    hs.comp hc
  have hn : ∀ u : ℝ, s (max m u) ≠ 0 := by
    intro u
    exact ne_of_gt
      (lt_of_lt_of_le hp
        (hm.monotone (le_max_left m u)))
  have hf : Continuous
      (fun u : ℝ => 1 / s (max m u)) :=
    continuous_const.div hsc hn
  have hd :=
    (hf.integral_hasStrictDerivAt m x).hasDerivAt
  have hv : (1 : ℝ) / s (max m x) = 1 / s x := by
    rw [max_eq_right hx]
  rw [hv] at hd
  unfold gatePrimitive
  first
  | exact hd
  | with_unfolding_all exact hd
  | convert hd using 1 <;> rfl

theorem balance_increment
    (s I H v w : ℝ → ℝ)
    (q e g m T : ℝ)
    (hs : Continuous s)
    (hm : StrictMono s)
    (hp : 0 < s m)
    (hmin : ∀ t, m ≤ I t)
    (hI : Continuous I)
    (hId : ∀ t, HasDerivAt I (v t) t)
    (hHd : ∀ t, HasDerivAt H (w t) t)
    (hODE : ∀ t,
      v t = e*s (I t)*w t + g*(q-I t)) :
    (-g) * (∫ t in (0:ℝ)..T,
      (I t-q)/s (I t)) =
      (gatePrimitive s m (I T)-e*H T) -
      (gatePrimitive s m (I 0)-e*H 0) := by

  let A : ℝ → ℝ :=
    fun t => (I t-q)/s (I t)

  have hpos : ∀ t, 0 < s (I t) :=
    fun t => lt_of_lt_of_le hp
      (hm.monotone (hmin t))

  have hA : Continuous A :=
    (hI.sub continuous_const).div
      (hs.comp hI)
      (fun t => ne_of_gt (hpos t))

  have hder : ∀ t : ℝ,
      HasDerivAt
        (fun u => gatePrimitive s m (I u)-e*H u)
        ((-g)*A t) t := by
    intro t

    have hG := primitive_derivative
      s m (I t) hs hm hp (hmin t)

    have hd :=
      (hG.comp t (hId t)).sub
        ((hHd t).const_mul e)

    have heq :
        (1/s (I t))*v t-e*w t =
        (-g)*A t := by
      rw [hODE t]
      dsimp [A]
      field_simp [ne_of_gt (hpos t)] <;> ring

    rw [← heq]
    exact hd

  have hc : Continuous
      (fun t : ℝ => (-g)*A t) :=
    continuous_const.mul hA

  have hFTC :
      (∫ t in (0:ℝ)..T, (-g)*A t) =
      (gatePrimitive s m (I T)-e*H T) -
      (gatePrimitive s m (I 0)-e*H 0) :=
    intervalIntegral.integral_eq_sub_of_hasDerivAt
      (fun t _ => hder t)
      (hc.intervalIntegrable 0 T)

  rw [intervalIntegral.integral_const_mul] at hFTC
  exact hFTC

theorem periodic_balance
    (s I H v w : ℝ → ℝ)
    (q e g m T : ℝ)
    (hg : 0 < g)
    (hs : Continuous s)
    (hm : StrictMono s)
    (hp : 0 < s m)
    (hmin : ∀ t, m ≤ I t)
    (hI : Continuous I)
    (hId : ∀ t, HasDerivAt I (v t) t)
    (hHd : ∀ t, HasDerivAt H (w t) t)
    (hODE : ∀ t,
      v t = e*s (I t)*w t + g*(q-I t))
    (hIp : I T = I 0)
    (hHp : H T = H 0) :
    (∫ t in (0:ℝ)..T,
      (I t-q)/s (I t)) = 0 := by

  have h := balance_increment
    s I H v w q e g m T
    hs hm hp hmin hI hId hHd hODE

  rw [hIp, hHp, sub_self] at h

  exact (mul_eq_zero.mp h).resolve_left
    (by linarith)

theorem ode_surplus_feedback
    (s I H v w : ℝ → ℝ)
    (q e g m T eps : ℝ)
    (hT : 0 < T)
    (hg : 0 < g)
    (he : 0 < eps)
    (hs : Continuous s)
    (hm : StrictMono s)
    (hp : 0 < s m)
    (hmin : ∀ t, m ≤ I t)
    (hq : m ≤ q)
    (hI : Continuous I)
    (hId : ∀ t, HasDerivAt I (v t) t)
    (hHd : ∀ t, HasDerivAt H (w t) t)
    (hODE : ∀ t,
      v t = e*s (I t)*w t + g*(q-I t))
    (hIp : I T = I 0)
    (hHp : H T = H 0)
    (hv : ∃ t ∈ Icc (0:ℝ) T, I t ≠ q) :
    (0 < ∫ t in (0:ℝ)..T, I t-q) ∧
    ((∫ t in (0:ℝ)..T,
      (I t-q)*((1-(s (I t))^2)/eps)/s (I t))
        ≤ -(2*s m/eps) *
          (∫ t in (0:ℝ)..T, I t-q)) := by

  have hb := periodic_balance
    s I H v w q e g m T hg hs hm
    hp hmin hI hId hHd hODE hIp hHp

  have hpos : ∀ t, 0 < s (I t) :=
    fun t => lt_of_lt_of_le hp
      (hm.monotone (hmin t))

  constructor
  · exact integrated_surplus
      s I q T hT hs hI hm hpos hb hv
  · exact integrated_feedback
      s I q T eps m hT he hs hI hm hpos
      (fun t => hm.monotone (hmin t))
      (hm.monotone hq) hb

#print axioms primitive_derivative
#print axioms balance_increment
#print axioms periodic_balance
#print axioms ode_surplus_feedback

end PeriodicBounds
