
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



namespace FloquetSpectral

open Matrix

set_option maxHeartbeats 6000000

abbrev VecC := Fin 3 → ℂ
abbrev MatC := Matrix (Fin 3) (Fin 3) ℂ
abbrev MatR := Matrix (Fin 3) (Fin 3) ℝ

def mv (A : MatC) (x : VecC) (i : Fin 3) : ℂ :=
  A i 0 * x 0 + A i 1 * x 1 + A i 2 * x 2

def wedge (u v : VecC) : VecC :=
  ![u 1 * v 2 - u 2 * v 1,
    u 2 * v 0 - u 0 * v 2,
    u 0 * v 1 - u 1 * v 0]

def cofactorC (A : MatC) : MatC :=
  ![![A 1 1 * A 2 2 - A 1 2 * A 2 1,
      A 1 2 * A 2 0 - A 1 0 * A 2 2,
      A 1 0 * A 2 1 - A 1 1 * A 2 0],
    ![A 2 1 * A 0 2 - A 2 2 * A 0 1,
      A 2 2 * A 0 0 - A 2 0 * A 0 2,
      A 2 0 * A 0 1 - A 2 1 * A 0 0],
    ![A 0 1 * A 1 2 - A 0 2 * A 1 1,
      A 0 2 * A 1 0 - A 0 0 * A 1 2,
      A 0 0 * A 1 1 - A 0 1 * A 1 0]]

def complexify (A : MatR) : MatC :=
  fun i j => (A i j : ℂ)


-- Gate 1: Exact transport of the exterior product.

theorem wedge_transport
    (A : MatC) (u v : VecC) :
    wedge (mv A u) (mv A v) =
      mv (cofactorC A) (wedge u v) := by
  funext i
  fin_cases i <;>
    simp [wedge, mv, cofactorC] <;> ring


-- Gate 2: Connect directly to the accepted V8 cofactor.

theorem complex_cofactor_bridge
    (A : MatR) :
    cofactorC (complexify A) =
      complexify (FloquetCompound.cofactor3 A) := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [cofactorC, complexify,
      FloquetCompound.cofactor3]


-- Gate 3: Algebraic characterization of zero wedge.

theorem wedge_zero_pair
    (u v : VecC)
    (h : ∀ i, wedge u v i = 0)
    (i j : Fin 3) :
    u i * v j = u j * v i := by
  have h0 : u 1 * v 2 - u 2 * v 1 = 0 := h 0
  have h1 : u 2 * v 0 - u 0 * v 2 = 0 := h 1
  have h2 : u 0 * v 1 - u 1 * v 0 = 0 := h 2
  fin_cases i <;> fin_cases j <;>
    first
    | rfl
    | exact sub_eq_zero.mp h0
    | exact (sub_eq_zero.mp h0).symm
    | exact sub_eq_zero.mp h1
    | exact (sub_eq_zero.mp h1).symm
    | exact sub_eq_zero.mp h2
    | exact (sub_eq_zero.mp h2).symm


-- Gate 4: Distinct eigenvalues give a nonzero wedge.

theorem wedge_nonzero_of_distinct_eigenvalues
    (A : MatC) (u v : VecC) (lam : ℂ)
    (hu : ∃ i, u i ≠ 0)
    (hv : ∃ i, v i ≠ 0)
    (hAu : mv A u = u)
    (hAv : mv A v = fun i => lam * v i)
    (hl : lam ≠ 1) :
    ∃ i, wedge u v i ≠ 0 := by

  by_contra! h

  obtain ⟨i, hi⟩ := hu
  obtain ⟨k, hk⟩ := hv

  have hs (j : Fin 3) :
      u i * v j = v i * u j := by
    rw [mul_comm (v i) (u j)]
    exact wedge_zero_pair u v h i j

  have heq :
      u i * mv A v k =
        v i * mv A u k := by
    unfold mv
    calc
      _ = A k 0 * (u i * v 0) +
          A k 1 * (u i * v 1) +
          A k 2 * (u i * v 2) := by ring
      _ = A k 0 * (v i * u 0) +
          A k 1 * (v i * u 1) +
          A k 2 * (v i * u 2) := by
        rw [hs 0, hs 1, hs 2]
      _ = _ := by ring

  rw [congrFun hAu k, congrFun hAv k] at heq

  have hz :
      (lam - 1) * (u i * v k) = 0 := by
    calc
      _ = u i * (lam * v k) -
          u i * v k := by ring
      _ = v i * u k - u i * v k := by rw [heq]
      _ = 0 := by rw [hs k]; ring

  exact
    (mul_ne_zero
      (sub_ne_zero.mpr hl)
      (mul_ne_zero hi hk)) hz


-- Gate 5: A transverse eigenmode is transported
-- into the cofactor eigenmode.

theorem wedge_eigenmode
    (A : MatC) (u v : VecC) (lam : ℂ)
    (hu : mv A u = u)
    (hv : mv A v = fun i => lam * v i) :
    mv (cofactorC A) (wedge u v) =
      fun i => lam * wedge u v i := by
  rw [← wedge_transport, hu, hv]
  funext i
  fin_cases i <;> simp [wedge] <;> ring


-- Weighted complex vector mass and column mass.

noncomputable def weightedNorm
    (w : Fin 3 → ℝ) (x : VecC) : ℝ :=
  w 0 * ‖x 0‖ +
  w 1 * ‖x 1‖ +
  w 2 * ‖x 2‖

noncomputable def columnMass
    (w : Fin 3 → ℝ)
    (A : MatC) (j : Fin 3) : ℝ :=
  w 0 * ‖A 0 j‖ +
  w 1 * ‖A 1 j‖ +
  w 2 * ‖A 2 j‖

def realColumnMass
    (w : Fin 3 → ℝ)
    (A : MatR) (j : Fin 3) : ℝ :=
  w 0 * A 0 j +
  w 1 * A 1 j +
  w 2 * A 2 j


-- Gate 6: Positive mass of a nonzero complex vector.

theorem weighted_norm_pos
    (w : Fin 3 → ℝ) (x : VecC)
    (hw : ∀ i, 0 < w i)
    (hx : ∃ i, x i ≠ 0) :
    0 < weightedNorm w x := by

  obtain ⟨i, hi⟩ := hx

  have hp :
      0 < w i * ‖x i‖ :=
    mul_pos (hw i) (norm_pos_iff.mpr hi)

  have h0 : 0 ≤ w 0 * ‖x 0‖ :=
    mul_nonneg (hw 0).le (norm_nonneg _)

  have h1 : 0 ≤ w 1 * ‖x 1‖ :=
    mul_nonneg (hw 1).le (norm_nonneg _)

  have h2 : 0 ≤ w 2 * ‖x 2‖ :=
    mul_nonneg (hw 2).le (norm_nonneg _)

  unfold weightedNorm
  fin_cases i
  · change 0 < w 0 * ‖x 0‖ at hp
    linarith only [hp, h0, h1, h2]
  · change 0 < w 1 * ‖x 1‖ at hp
    linarith only [hp, h0, h1, h2]
  · change 0 < w 2 * ‖x 2‖ at hp
    linarith only [hp, h0, h1, h2]


-- Gate 7: Weighted operator inequality over ℂ.
-- No positivity or reality assumption on eigenvectors.

theorem weighted_operator_bound
    (A : MatC)
    (w : Fin 3 → ℝ)
    (x : VecC) (b : ℝ)
    (hw : ∀ i, 0 ≤ w i)
    (hc : ∀ j, columnMass w A j ≤ b * w j) :
    weightedNorm w (mv A x) ≤
      b * weightedNorm w x := by

  let r (i : Fin 3) : ℝ :=
    ‖A i 0‖ * ‖x 0‖ +
    ‖A i 1‖ * ‖x 1‖ +
    ‖A i 2‖ * ‖x 2‖

  have hrow (i : Fin 3) :
      ‖mv A x i‖ ≤ r i := by
    unfold mv r
    calc
      _ ≤ ‖A i 0 * x 0 + A i 1 * x 1‖ +
          ‖A i 2 * x 2‖ := norm_add_le _ _
      _ ≤ (‖A i 0 * x 0‖ +
            ‖A i 1 * x 1‖) +
            ‖A i 2 * x 2‖ :=
        add_le_add (norm_add_le _ _) le_rfl
      _ = _ := by simp only [norm_mul]

  have h0 := mul_le_mul_of_nonneg_left
    (hrow 0) (hw 0)
  have h1 := mul_le_mul_of_nonneg_left
    (hrow 1) (hw 1)
  have h2 := mul_le_mul_of_nonneg_left
    (hrow 2) (hw 2)

  have c0 := mul_le_mul_of_nonneg_right
    (hc 0) (norm_nonneg (x 0))
  have c1 := mul_le_mul_of_nonneg_right
    (hc 1) (norm_nonneg (x 1))
  have c2 := mul_le_mul_of_nonneg_right
    (hc 2) (norm_nonneg (x 2))

  calc
    weightedNorm w (mv A x) ≤
        w 0 * r 0 + w 1 * r 1 + w 2 * r 2 := by
      unfold weightedNorm
      exact add_le_add (add_le_add h0 h1) h2
    _ = columnMass w A 0 * ‖x 0‖ +
        columnMass w A 1 * ‖x 1‖ +
        columnMass w A 2 * ‖x 2‖ := by
      dsimp [r, columnMass]
      ring
    _ ≤ (b * w 0) * ‖x 0‖ +
        (b * w 1) * ‖x 1‖ +
        (b * w 2) * ‖x 2‖ :=
      add_le_add (add_le_add c0 c1) c2
    _ = b * weightedNorm w x := by
      unfold weightedNorm
      ring


-- Gate 8: Every complex eigenvalue obeys the bound.

theorem weighted_eigenvalue_bound
    (A : MatC)
    (w : Fin 3 → ℝ)
    (x : VecC) (lam : ℂ) (b : ℝ)
    (hw : ∀ i, 0 < w i)
    (hc : ∀ j, columnMass w A j ≤ b * w j)
    (hx : ∃ i, x i ≠ 0)
    (he : mv A x = fun i => lam * x i) :
    ‖lam‖ ≤ b := by

  have H := weighted_operator_bound
    A w x b (fun i => (hw i).le) hc

  rw [he] at H

  have hn :
      weightedNorm w (fun i => lam * x i) =
        ‖lam‖ * weightedNorm w x := by
    simp only [weightedNorm, norm_mul]
    ring

  rw [hn] at H

  by_contra! hh

  have hp := mul_lt_mul_of_pos_right hh
    (weighted_norm_pos w x hw hx)

  linarith only [H, hp]


-- Gate 9: Nonnegative real entries permit
-- direct use of real column sums.

theorem nonnegative_column_mass
    (w : Fin 3 → ℝ)
    (A : MatR)
    (hA : ∀ i j, 0 ≤ A i j)
    (j : Fin 3) :
    columnMass w (complexify A) j =
      realColumnMass w A j := by
  simp [columnMass, complexify, realColumnMass,
    Complex.norm_real, Real.norm_eq_abs,
    abs_of_nonneg (hA 0 j),
    abs_of_nonneg (hA 1 j),
    abs_of_nonneg (hA 2 j)]


-- Gate 10: Direct transverse spectral bound.
-- Neither a Perron eigenvector nor real
-- transverse eigenvalues are assumed.

theorem transverse_bound
    (A : MatR)
    (w : Fin 3 → ℝ)
    (u v : VecC) (lam : ℂ) (b : ℝ)
    (hw : ∀ i, 0 < w i)
    (hAu : mv (complexify A) u = u)
    (hAv : mv (complexify A) v =
      fun i => lam * v i)
    (hu : ∃ i, u i ≠ 0)
    (hv : ∃ i, v i ≠ 0)
    (hl : lam ≠ 1)
    (hnonneg :
      ∀ i j, 0 ≤ FloquetCompound.cofactor3 A i j)
    (hc : ∀ j,
      realColumnMass w
        (FloquetCompound.cofactor3 A) j ≤ b * w j)
    (hb : b < 1) :
    ‖lam‖ ≤ b ∧ ‖lam‖ < 1 := by

  have hc' (j : Fin 3) :
      columnMass w
        (complexify (FloquetCompound.cofactor3 A)) j
        ≤ b * w j := by
    rw [nonnegative_column_mass w
      (FloquetCompound.cofactor3 A) hnonneg j]
    exact hc j

  have hwed :=
    wedge_nonzero_of_distinct_eigenvalues
      (complexify A) u v lam hu hv hAu hAv hl

  have he := wedge_eigenmode
    (complexify A) u v lam hAu hAv

  rw [complex_cofactor_bridge] at he

  have hbound := weighted_eigenvalue_bound
    (complexify (FloquetCompound.cofactor3 A))
    w (wedge u v) lam b hw hc' hwed he

  exact ⟨hbound, lt_of_le_of_lt hbound hb⟩


-- Gate 11: Exclude an independent unit eigenvector
-- or generalized unit eigenvector satisfying Av=v+a*u.

theorem unit_chain_excluded
    (A : MatR)
    (w : Fin 3 → ℝ)
    (u v : VecC) (a : ℂ) (b : ℝ)
    (hw : ∀ i, 0 < w i)
    (hAu : mv (complexify A) u = u)
    (hAv : mv (complexify A) v =
      fun i => v i + a * u i)
    (hwed : ∃ i, wedge u v i ≠ 0)
    (hnonneg :
      ∀ i j, 0 ≤ FloquetCompound.cofactor3 A i j)
    (hc : ∀ j,
      realColumnMass w
        (FloquetCompound.cofactor3 A) j ≤ b * w j)
    (hb : b < 1) :
    False := by

  have hc' (j : Fin 3) :
      columnMass w
        (complexify (FloquetCompound.cofactor3 A)) j
        ≤ b * w j := by
    rw [nonnegative_column_mass w
      (FloquetCompound.cofactor3 A) hnonneg j]
    exact hc j

  have he :
      mv (cofactorC (complexify A)) (wedge u v) =
        fun i => (1 : ℂ) * wedge u v i := by
    rw [← wedge_transport, hAu, hAv]
    funext i
    fin_cases i <;> simp [wedge] <;> ring

  rw [complex_cofactor_bridge] at he

  have hn := weighted_eigenvalue_bound
    (complexify (FloquetCompound.cofactor3 A))
    w (wedge u v) (1 : ℂ) b hw hc' hwed he

  have h1 : (1 : ℝ) ≤ b := by simpa using hn

  exact (not_lt_of_ge h1) hb


#print axioms wedge_transport
#print axioms complex_cofactor_bridge
#print axioms wedge_zero_pair
#print axioms wedge_nonzero_of_distinct_eigenvalues
#print axioms wedge_eigenmode
#print axioms weighted_norm_pos
#print axioms weighted_operator_bound
#print axioms weighted_eigenvalue_bound
#print axioms nonnegative_column_mass
#print axioms transverse_bound
#print axioms unit_chain_excluded

end FloquetSpectral
