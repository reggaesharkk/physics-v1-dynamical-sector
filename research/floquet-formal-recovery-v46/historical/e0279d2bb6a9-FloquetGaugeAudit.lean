
import Mathlib

namespace FloquetGaugeAudit

open Matrix

def addCompound2
    (A : Matrix (Fin 3) (Fin 3) ℝ) :
    Matrix (Fin 3) (Fin 3) ℝ :=
  ![![A 0 0 + A 1 1, A 1 2, -A 0 2],
    ![A 2 1, A 0 0 + A 2 2, A 0 1],
    ![-A 2 0, A 1 0, A 1 1 + A 2 2]]

def S : Matrix (Fin 3) (Fin 3) ℝ :=
  ![![0, 0, 1], ![0, -1, 0], ![1, 0, 0]]

-- Gate 1: Exact compound-matrix algebra.

theorem compound_conjugation
    (A : Matrix (Fin 3) (Fin 3) ℝ) :
    S * addCompound2 A * S =
      Matrix.trace A •
        (1 : Matrix (Fin 3) (Fin 3) ℝ) - Aᵀ := by
  ext i j
  simp only [Matrix.mul_apply, Fin.sum_univ_three]
  fin_cases i <;> fin_cases j <;>
    norm_num [S, addCompound2,
      Matrix.trace, Fin.sum_univ_three] <;> ring

-- Gate 2: The similarity matrix is involutive.

theorem S_involution :
    S * S = (1 : Matrix (Fin 3) (Fin 3) ℝ) := by
  ext i j
  simp only [Matrix.mul_apply, Fin.sum_univ_three]
  fin_cases i <;> fin_cases j <;>
    norm_num [S]

-- Gate 3: Exact pointwise adjoint-gauge identity.

theorem gauge_zero_gap
    (r derivative weight rate : ℝ)
    (hw : 0 < weight)
    (hODE : derivative = (rate - r) * weight) :
    r + derivative / weight = rate := by
  rw [hODE]
  field_simp [ne_of_gt hw] <;> ring

-- Gate 4: Conditional Floquet stability implication.
-- Liouville, Perron and Gronwall bounds are hypotheses.

theorem stability_from_bounds
    (rho mu q d : ℝ)
    (hrho : 0 < rho)
    (hdet : Real.exp d = (1 / rho) * mu)
    (hbound : rho ≤ Real.exp q)
    (hneg : q + d < 0) :
    0 < mu ∧ mu < 1 := by
  have hEq : mu = rho * Real.exp d := by
    calc
      mu = rho * ((1 / rho) * mu) := by
        field_simp [ne_of_gt hrho]
      _ = rho * Real.exp d := by rw [← hdet]
  rw [hEq]
  refine ⟨mul_pos hrho (Real.exp_pos d), ?_⟩
  calc
    rho * Real.exp d ≤
        Real.exp q * Real.exp d :=
      mul_le_mul_of_nonneg_right
        hbound (Real.exp_pos d).le
    _ = Real.exp (q + d) :=
      (Real.exp_add q d).symm
    _ < 1 := Real.exp_lt_one_iff.mpr hneg

-- Gate 5: A negative exponential bound is a contraction.

theorem negative_exponential_contraction
    (x : ℝ) (hx : x < 0) :
    0 < Real.exp x ∧ Real.exp x < 1 := by
  exact ⟨Real.exp_pos x,
    Real.exp_lt_one_iff.mpr hx⟩

#print axioms compound_conjugation
#print axioms S_involution
#print axioms gauge_zero_gap
#print axioms stability_from_bounds
#print axioms negative_exponential_contraction

end FloquetGaugeAudit
