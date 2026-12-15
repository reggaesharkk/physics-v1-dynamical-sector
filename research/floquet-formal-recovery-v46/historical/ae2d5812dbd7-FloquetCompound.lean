
import Mathlib

open Matrix

namespace FloquetCompound

set_option maxHeartbeats 6000000

def cofactor3
    (A : Matrix (Fin 3) (Fin 3) ℝ) :
    Matrix (Fin 3) (Fin 3) ℝ :=
  ![![A 1 1 * A 2 2 - A 1 2 * A 2 1, A 1 2 * A 2 0 - A 1 0 * A 2 2, A 1 0 * A 2 1 - A 1 1 * A 2 0],
    ![A 2 1 * A 0 2 - A 2 2 * A 0 1, A 2 2 * A 0 0 - A 2 0 * A 0 2, A 2 0 * A 0 1 - A 2 1 * A 0 0],
    ![A 0 1 * A 1 2 - A 0 2 * A 1 1, A 0 2 * A 1 0 - A 0 0 * A 1 2, A 0 0 * A 1 1 - A 0 1 * A 1 0]]

def generator
    (J : Matrix (Fin 3) (Fin 3) ℝ) :
    Matrix (Fin 3) (Fin 3) ℝ :=
  Matrix.trace J •
    (1 : Matrix (Fin 3) (Fin 3) ℝ) - Jᵀ

-- Gate 1: Compound initial condition.

theorem cofactor_one :
    cofactor3 (1 : Matrix (Fin 3) (Fin 3) ℝ) = 1 := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    norm_num [cofactor3, Matrix.one_apply]

-- Gate 2: Exact multiplication law.

theorem cofactor_mul
    (A B : Matrix (Fin 3) (Fin 3) ℝ) :
    cofactor3 (A * B) =
      cofactor3 A * cofactor3 B := by
  ext i j
  simp only [Matrix.mul_apply, Fin.sum_univ_three]
  fin_cases i <;> fin_cases j <;>
    norm_num [cofactor3, Matrix.mul_apply,
      Fin.sum_univ_three] <;> ring

-- Gate 3: Exact adjugate relationship.

theorem cofactor_adjugate
    (A : Matrix (Fin 3) (Fin 3) ℝ) :
    Aᵀ * cofactor3 A =
      A.det • (1 : Matrix (Fin 3) (Fin 3) ℝ) := by
  ext i j
  simp only [Matrix.mul_apply, Fin.sum_univ_three]
  fin_cases i <;> fin_cases j <;>
    norm_num [cofactor3, Matrix.det_fin_three,
      Matrix.one_apply] <;> ring

-- Gate 4: Derive the compound variational equation
-- directly from the entrywise original ODE.

theorem cofactor_derivative
    (Φ : ℝ → Matrix (Fin 3) (Fin 3) ℝ)
    (J : Matrix (Fin 3) (Fin 3) ℝ)
    (t : ℝ)
    (h : ∀ i j : Fin 3,
      HasDerivAt (fun u => Φ u i j)
        ((J * Φ t) i j) t)
    (i j : Fin 3) :
    HasDerivAt
      (fun u => cofactor3 (Φ u) i j)
      ((generator J * cofactor3 (Φ t)) i j) t := by
  fin_cases i <;> fin_cases j

  · have hd :=
      ((h 1 1).mul (h 2 2)).sub
        ((h 1 2).mul (h 2 1))
    convert hd using 1
    all_goals
      first
      | rfl
      | (funext u; norm_num [cofactor3])
      | (simp only [Matrix.mul_apply, Fin.sum_univ_three]
         norm_num [generator, cofactor3, Matrix.trace,
           Matrix.one_apply, Fin.sum_univ_three] <;> ring)

  · have hd :=
      ((h 1 2).mul (h 2 0)).sub
        ((h 1 0).mul (h 2 2))
    convert hd using 1
    all_goals
      first
      | rfl
      | (funext u; norm_num [cofactor3])
      | (simp only [Matrix.mul_apply, Fin.sum_univ_three]
         norm_num [generator, cofactor3, Matrix.trace,
           Matrix.one_apply, Fin.sum_univ_three] <;> ring)

  · have hd :=
      ((h 1 0).mul (h 2 1)).sub
        ((h 1 1).mul (h 2 0))
    convert hd using 1
    all_goals
      first
      | rfl
      | (funext u; norm_num [cofactor3])
      | (simp only [Matrix.mul_apply, Fin.sum_univ_three]
         norm_num [generator, cofactor3, Matrix.trace,
           Matrix.one_apply, Fin.sum_univ_three] <;> ring)

  · have hd :=
      ((h 2 1).mul (h 0 2)).sub
        ((h 2 2).mul (h 0 1))
    convert hd using 1
    all_goals
      first
      | rfl
      | (funext u; norm_num [cofactor3])
      | (simp only [Matrix.mul_apply, Fin.sum_univ_three]
         norm_num [generator, cofactor3, Matrix.trace,
           Matrix.one_apply, Fin.sum_univ_three] <;> ring)

  · have hd :=
      ((h 2 2).mul (h 0 0)).sub
        ((h 2 0).mul (h 0 2))
    convert hd using 1
    all_goals
      first
      | rfl
      | (funext u; norm_num [cofactor3])
      | (simp only [Matrix.mul_apply, Fin.sum_univ_three]
         norm_num [generator, cofactor3, Matrix.trace,
           Matrix.one_apply, Fin.sum_univ_three] <;> ring)

  · have hd :=
      ((h 2 0).mul (h 0 1)).sub
        ((h 2 1).mul (h 0 0))
    convert hd using 1
    all_goals
      first
      | rfl
      | (funext u; norm_num [cofactor3])
      | (simp only [Matrix.mul_apply, Fin.sum_univ_three]
         norm_num [generator, cofactor3, Matrix.trace,
           Matrix.one_apply, Fin.sum_univ_three] <;> ring)

  · have hd :=
      ((h 0 1).mul (h 1 2)).sub
        ((h 0 2).mul (h 1 1))
    convert hd using 1
    all_goals
      first
      | rfl
      | (funext u; norm_num [cofactor3])
      | (simp only [Matrix.mul_apply, Fin.sum_univ_three]
         norm_num [generator, cofactor3, Matrix.trace,
           Matrix.one_apply, Fin.sum_univ_three] <;> ring)

  · have hd :=
      ((h 0 2).mul (h 1 0)).sub
        ((h 0 0).mul (h 1 2))
    convert hd using 1
    all_goals
      first
      | rfl
      | (funext u; norm_num [cofactor3])
      | (simp only [Matrix.mul_apply, Fin.sum_univ_three]
         norm_num [generator, cofactor3, Matrix.trace,
           Matrix.one_apply, Fin.sum_univ_three] <;> ring)

  · have hd :=
      ((h 0 0).mul (h 1 1)).sub
        ((h 0 1).mul (h 1 0))
    convert hd using 1
    all_goals
      first
      | rfl
      | (funext u; norm_num [cofactor3])
      | (simp only [Matrix.mul_apply, Fin.sum_univ_three]
         norm_num [generator, cofactor3, Matrix.trace,
           Matrix.one_apply, Fin.sum_univ_three] <;> ring)


-- Gate 5: Complete entrywise compound-flow interface.
-- The compound differential equation is a conclusion.

theorem cofactor_flow
    (Φ J : ℝ → Matrix (Fin 3) (Fin 3) ℝ)
    (T : ℝ)
    (hinit : Φ 0 = 1)
    (hODE : ∀ t ∈ Set.Icc (0 : ℝ) T,
      ∀ i j : Fin 3,
        HasDerivAt (fun u => Φ u i j)
          ((J t * Φ t) i j) t) :
    cofactor3 (Φ 0) = 1 ∧
      ∀ t ∈ Set.Icc (0 : ℝ) T,
        ∀ i j : Fin 3,
          HasDerivAt
            (fun u => cofactor3 (Φ u) i j)
            ((generator (J t) *
              cofactor3 (Φ t)) i j) t := by
  constructor
  · rw [hinit]
    exact cofactor_one
  · intro t ht i j
    exact cofactor_derivative Φ (J t) t
      (hODE t ht) i j

#print axioms cofactor_one
#print axioms cofactor_mul
#print axioms cofactor_adjugate
#print axioms cofactor_derivative
#print axioms cofactor_flow

end FloquetCompound
