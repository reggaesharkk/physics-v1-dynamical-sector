
import Mathlib

open Matrix MeasureTheory

namespace FloquetLiouville

set_option maxHeartbeats 2000000

def det3 (A : Matrix (Fin 3) (Fin 3) ℝ) : ℝ :=
  A 0 0 * (A 1 1 * A 2 2 - A 1 2 * A 2 1)
  - A 0 1 * (A 1 0 * A 2 2 - A 1 2 * A 2 0)
  + A 0 2 * (A 1 0 * A 2 1 - A 1 1 * A 2 0)

-- Gate 1: Connect explicit polynomial to Mathlib determinant.

theorem det3_correct
    (A : Matrix (Fin 3) (Fin 3) ℝ) :
    det3 A = A.det := by
  rw [Matrix.det_fin_three]
  unfold det3
  ring

-- Gate 2: Derive the determinant differential equation
-- directly from entrywise matrix evolution.

theorem determinant_derivative
    (Φ : ℝ → Matrix (Fin 3) (Fin 3) ℝ)
    (J : Matrix (Fin 3) (Fin 3) ℝ)
    (t : ℝ)
    (h : ∀ i j : Fin 3,
      HasDerivAt (fun u => Φ u i j)
        ((J * Φ t) i j) t) :
    HasDerivAt (fun u => (Φ u).det)
      (Matrix.trace J * (Φ t).det) t := by
  simp_rw [← det3_correct]
  unfold det3
  have h00 := h 0 0
  have h01 := h 0 1
  have h02 := h 0 2
  have h10 := h 1 0
  have h11 := h 1 1
  have h12 := h 1 2
  have h20 := h 2 0
  have h21 := h 2 1
  have h22 := h 2 2

  have d0 :=
    h00.mul ((h11.mul h22).sub (h12.mul h21))

  have d1 :=
    h01.mul ((h10.mul h22).sub (h12.mul h20))

  have d2 :=
    h02.mul ((h10.mul h21).sub (h11.mul h20))

  have hd := (d0.sub d1).add d2

  convert hd using 1 <;>
    simp [Matrix.mul_apply, Matrix.trace,
      Fin.sum_univ_three] <;> ring

-- Gate 3: Solve the scalar linear differential equation
-- using an integrating factor, without dividing by y.

theorem scalar_integrating_factor
    (y a : ℝ → ℝ)
    (T : ℝ)
    (ha : Continuous a)
    (hy : ∀ t ∈ Set.uIcc (0 : ℝ) T,
      HasDerivAt y (a t * y t) t)
    (h0 : y 0 = 1) :
    y T = Real.exp (∫ x in (0 : ℝ)..T, a x) := by

  let p : ℝ → ℝ :=
    fun t => ∫ x in (0 : ℝ)..t, a x

  have hp (t : ℝ) :
      HasDerivAt p (a t) t := by
    exact (ha.integral_hasStrictDerivAt 0 t).hasDerivAt

  have hz :
      ∀ t ∈ Set.uIcc (0 : ℝ) T,
        HasDerivAt
          (fun u => y u * Real.exp (-p u))
          0 t := by
    intro t ht
    have he := (hp t).neg.exp
    have hd := (hy t ht).mul he
    convert hd using 1 <;> ring

  have hFTC :
      (∫ x in (0 : ℝ)..T, (0 : ℝ)) =
        y T * Real.exp (-p T) -
        y 0 * Real.exp (-p 0) := by
    exact intervalIntegral.integral_eq_sub_of_hasDerivAt
      hz (by simp)

  have hp0 : p 0 = 0 := by
    simp [p]

  rw [hp0, neg_zero, Real.exp_zero, h0,
    one_mul] at hFTC

  simp at hFTC

  have hprod :
      y T * Real.exp (-p T) = 1 := by
    linarith

  change y T = Real.exp (p T)

  calc
    y T =
        (y T * Real.exp (-p T)) *
          Real.exp (p T) := by
      rw [mul_assoc, ← Real.exp_add,
        neg_add_cancel, Real.exp_zero, mul_one]
    _ = Real.exp (p T) := by
      rw [hprod, one_mul]

-- Gate 4: Three-dimensional Liouville theorem.
-- The entrywise variational ODE is an explicit hypothesis.
-- The determinant identity is a conclusion, not a hypothesis.

theorem liouville3
    (Φ J : ℝ → Matrix (Fin 3) (Fin 3) ℝ)
    (T : ℝ)
    (hc : Continuous (fun t => Matrix.trace (J t)))
    (hODE : ∀ t ∈ Set.uIcc (0 : ℝ) T,
      ∀ i j : Fin 3,
        HasDerivAt (fun u => Φ u i j)
          ((J t * Φ t) i j) t)
    (hinit : Φ 0 = 1) :
    (Φ T).det =
      Real.exp
        (∫ t in (0 : ℝ)..T, Matrix.trace (J t)) := by

  apply scalar_integrating_factor
    (fun t => (Φ t).det)
    (fun t => Matrix.trace (J t)) T hc

  · intro t ht
    exact determinant_derivative Φ (J t) t
      (hODE t ht)

  · simp [hinit]

-- Gate 5: Positive determinant follows from Liouville.

theorem determinant_positive
    (Φ J : ℝ → Matrix (Fin 3) (Fin 3) ℝ)
    (T : ℝ)
    (hc : Continuous (fun t => Matrix.trace (J t)))
    (hODE : ∀ t ∈ Set.uIcc (0 : ℝ) T,
      ∀ i j : Fin 3,
        HasDerivAt (fun u => Φ u i j)
          ((J t * Φ t) i j) t)
    (hinit : Φ 0 = 1) :
    0 < (Φ T).det := by
  rw [liouville3 Φ J T hc hODE hinit]
  exact Real.exp_pos _

#print axioms det3_correct
#print axioms determinant_derivative
#print axioms scalar_integrating_factor
#print axioms liouville3
#print axioms determinant_positive

end FloquetLiouville
