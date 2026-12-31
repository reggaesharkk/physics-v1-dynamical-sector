
import Mathlib

open Matrix MeasureTheory Set

namespace FloquetGronwall

set_option maxHeartbeats 3000000

-- Gate 1: Scalar differential inequality.
-- No division by y and no assumption that y is positive.

theorem scalar_comparison
    (y dy q : ℝ → ℝ)
    (T : ℝ)
    (hT : 0 ≤ T)
    (hq : Continuous q)
    (hy : ∀ t ∈ Set.Icc 0 T,
      HasDerivAt y (dy t) t)
    (hineq : ∀ t ∈ Set.Icc 0 T,
      dy t ≤ q t * y t) :
    y T ≤ y 0 *
      Real.exp (∫ t in (0 : ℝ)..T, q t) := by

  let p : ℝ → ℝ :=
    fun t => ∫ u in (0 : ℝ)..t, q u

  let z : ℝ → ℝ :=
    fun t => y t * Real.exp (-p t)

  have hp (t : ℝ) :
      HasDerivAt p (q t) t := by
    exact
      (hq.integral_hasStrictDerivAt 0 t).hasDerivAt

  have hz (t : ℝ) (ht : t ∈ Set.Icc 0 T) :
      HasDerivAt z
        ((dy t - q t * y t) *
          Real.exp (-p t)) t := by
    have hd :=
      (hy t ht).mul ((hp t).neg.exp)
    convert hd using 1 <;>
      simp [z] <;> ring

  have hanti : AntitoneOn z (Set.Icc 0 T) := by
    apply antitoneOn_of_deriv_nonpos
      (convex_Icc 0 T)

    · intro t ht
      exact (hz t ht).continuousAt.continuousWithinAt

    · intro t ht
      exact (hz t (interior_subset ht)).differentiableAt.differentiableWithinAt

    · intro t ht
      have hmem : t ∈ Set.Icc 0 T :=
        interior_subset ht

      rw [(hz t hmem).deriv]

      exact mul_nonpos_of_nonpos_of_nonneg
        (sub_nonpos.mpr (hineq t hmem))
        (Real.exp_pos _).le

  have h0mem : (0 : ℝ) ∈ Set.Icc 0 T :=
    ⟨le_rfl, hT⟩

  have hTmem : T ∈ Set.Icc 0 T :=
    ⟨hT, le_rfl⟩

  have hmono := hanti h0mem hTmem hT

  have hp0 : p 0 = 0 := by simp [p]

  change
    y T * Real.exp (-p T) ≤
      y 0 * Real.exp (-p 0) at hmono

  rw [hp0, neg_zero, Real.exp_zero, mul_one]
    at hmono

  change y T ≤ y 0 * Real.exp (p T)

  calc
    y T =
        (y T * Real.exp (-p T)) *
          Real.exp (p T) := by
      rw [mul_assoc, ← Real.exp_add,
        neg_add_cancel, Real.exp_zero, mul_one]
    _ ≤ y 0 * Real.exp (p T) :=
      mul_le_mul_of_nonneg_right hmono
        (Real.exp_pos _).le


-- Weighted mass of a nonnegative three-dimensional
-- solution of a linear time-dependent system.

def mass
    (w x : ℝ → Fin 3 → ℝ)
    (t : ℝ) : ℝ :=
  w t 0 * x t 0 +
  w t 1 * x t 1 +
  w t 2 * x t 2

-- Column rates, including the derivative of the weights.

def columnRate
    (A : ℝ → Matrix (Fin 3) (Fin 3) ℝ)
    (w dw : ℝ → Fin 3 → ℝ)
    (t : ℝ)
    (j : Fin 3) : ℝ :=
  dw t j +
  w t 0 * A t 0 j +
  w t 1 * A t 1 j +
  w t 2 * A t 2 j

def massRate
    (A : ℝ → Matrix (Fin 3) (Fin 3) ℝ)
    (w dw x : ℝ → Fin 3 → ℝ)
    (t : ℝ) : ℝ :=
  columnRate A w dw t 0 * x t 0 +
  columnRate A w dw t 1 * x t 1 +
  columnRate A w dw t 2 * x t 2


-- Gate 2: Derive the moving-weight differential equation.
-- The derivative correction is included explicitly.

theorem weighted_mass_derivative
    (A : ℝ → Matrix (Fin 3) (Fin 3) ℝ)
    (w dw x : ℝ → Fin 3 → ℝ)
    (t : ℝ)
    (hw : ∀ i : Fin 3,
      HasDerivAt (fun u => w u i)
        (dw t i) t)
    (hx : ∀ i : Fin 3,
      HasDerivAt (fun u => x u i)
        (∑ j : Fin 3, A t i j * x t j) t) :
    HasDerivAt (mass w x)
      (massRate A w dw x t) t := by

  have h0 := (hw 0).mul (hx 0)
  have h1 := (hw 1).mul (hx 1)
  have h2 := (hw 2).mul (hx 2)

  have hd := (h0.add h1).add h2

  convert hd using 1
  all_goals
    first
    | rfl
    | (funext u; rfl)
    | (simp [massRate, columnRate,
        Fin.sum_univ_three] <;> ring)


-- Gate 3: Weighted contraction via column inequalities.
-- Positivity of the solution is an explicit hypothesis.

theorem weighted_contraction
    (A : ℝ → Matrix (Fin 3) (Fin 3) ℝ)
    (w dw x : ℝ → Fin 3 → ℝ)
    (q : ℝ → ℝ)
    (T : ℝ)
    (hT : 0 ≤ T)
    (hq : Continuous q)
    (hw : ∀ t ∈ Set.Icc 0 T,
      ∀ i : Fin 3,
        HasDerivAt (fun u => w u i)
          (dw t i) t)
    (hx : ∀ t ∈ Set.Icc 0 T,
      ∀ i : Fin 3,
        HasDerivAt (fun u => x u i)
          (∑ j : Fin 3, A t i j * x t j) t)
    (hpos : ∀ t ∈ Set.Icc 0 T,
      ∀ i : Fin 3, 0 ≤ x t i)
    (hcol : ∀ t ∈ Set.Icc 0 T,
      ∀ j : Fin 3,
        columnRate A w dw t j ≤
          q t * w t j) :
    mass w x T ≤
      mass w x 0 *
        Real.exp (∫ t in (0 : ℝ)..T, q t) := by

  apply scalar_comparison
    (mass w x) (massRate A w dw x) q T hT hq

  · intro t ht
    exact weighted_mass_derivative
      A w dw x t (hw t ht) (hx t ht)

  · intro t ht

    have h0 := mul_le_mul_of_nonneg_right
      (hcol t ht 0) (hpos t ht 0)

    have h1 := mul_le_mul_of_nonneg_right
      (hcol t ht 1) (hpos t ht 1)

    have h2 := mul_le_mul_of_nonneg_right
      (hcol t ht 2) (hpos t ht 2)

    calc
      massRate A w dw x t ≤
          (q t * w t 0) * x t 0 +
          (q t * w t 1) * x t 1 +
          (q t * w t 2) * x t 2 := by
        unfold massRate
        linarith

      _ = q t * mass w x t := by
        unfold mass
        ring


-- Gate 4: Periodic weights convert a contraction
-- bound into a positive Floquet eigenvalue bound.
--
-- Eigenmode existence, positivity, and endpoint
-- scaling remain explicit hypotheses.

theorem periodic_eigenmode_bound
    (w x : ℝ → Fin 3 → ℝ)
    (q : ℝ → ℝ)
    (T lambda : ℝ)
    (hwT : ∀ i : Fin 3, w T i = w 0 i)
    (hxT : ∀ i : Fin 3,
      x T i = lambda * x 0 i)
    (hmass : 0 < mass w x 0)
    (hcontract :
      mass w x T ≤
        mass w x 0 *
          Real.exp (∫ t in (0 : ℝ)..T, q t))
    (hneg : (∫ t in (0 : ℝ)..T, q t) < 0) :
    lambda ≤
        Real.exp (∫ t in (0 : ℝ)..T, q t)
      ∧ lambda < 1 := by

  have hend :
      mass w x T = lambda * mass w x 0 := by
    simp only [mass, hwT, hxT]
    ring

  rw [hend] at hcontract

  have hbound :
      lambda ≤
        Real.exp (∫ t in (0 : ℝ)..T, q t) := by
    by_contra! hn
    have hh :=
      mul_lt_mul_of_pos_right hn hmass
    linarith

  exact ⟨hbound,
    lt_of_le_of_lt hbound
      (Real.exp_lt_one_iff.mpr hneg)⟩


#print axioms scalar_comparison
#print axioms weighted_mass_derivative
#print axioms weighted_contraction
#print axioms periodic_eigenmode_bound

end FloquetGronwall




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


namespace FloquetPositive
open Matrix MeasureTheory Set Filter
open scoped Topology
set_option maxHeartbeats 8000000

-- A minimum attained after the left endpoint cannot have positive derivative.
theorem left_min_deriv_nonpos (f : ℝ → ℝ) (t d : ℝ)
    (ht : 0 < t) (hd : HasDerivAt f d t)
    (hm : ∀ s ∈ Icc 0 t, f t ≤ f s) : d ≤ 0 := by
  by_contra! hp
  let g : ℝ → ℝ := fun s => f s - f t
  have hg : HasDerivAt g d t := by
    simpa [g] using hd.sub_const (f t)
  have hz : g t = 0 := by simp [g]
  have hdpos : 0 < deriv g t := by rw [hg.deriv]; exact hp
  have hev := eventually_nhdsWithin_sign_eq_of_deriv_pos hdpos hz
  obtain ⟨ε, hε, hball⟩ := Metric.mem_nhds_iff.mp hev
  let δ : ℝ := min (t / 2) (ε / 2)
  have hδ : 0 < δ := lt_min (by linarith) (by linarith)
  have hδt : δ ≤ t / 2 := min_le_left _ _
  have hδε : δ ≤ ε / 2 := min_le_right _ _
  have hdist : t - δ ∈ Metric.ball t ε := by
    rw [Metric.mem_ball, Real.dist_eq]
    apply abs_lt.mpr
    constructor <;> linarith
  have hs := hball hdist
  change SignType.sign (g (t - δ)) = SignType.sign (t - δ - t) at hs
  have hsg : SignType.sign (t - δ - t) = -1 :=
    sign_eq_neg_one_iff.mpr (by linarith)
  have hgneg : g (t - δ) < 0 := sign_eq_neg_one_iff.mp (hs.trans hsg)
  have hmem : t - δ ∈ Icc 0 t := ⟨by linarith, by linarith⟩
  have hle := hm (t - δ) hmem
  dsimp [g] at hgneg
  linarith

-- Positivity of the forward solution of a Metzler system.
-- K is any strict uniform upper bound on the row sums.
theorem metzler_nonneg (A : ℝ → Matrix (Fin 3) (Fin 3) ℝ)
    (x : ℝ → Fin 3 → ℝ) (T K : ℝ) (hT : 0 ≤ T)
    (hinit : ∀ i, 0 ≤ x 0 i)
    (hoff : ∀ t ∈ Icc 0 T, ∀ i j, i ≠ j → 0 ≤ A t i j)
    (hrow : ∀ t ∈ Icc 0 T, ∀ i, (∑ j : Fin 3, A t i j) < K)
    (hx : ∀ t ∈ Icc 0 T, ∀ i : Fin 3,
      HasDerivAt (fun s => x s i) (∑ j : Fin 3, A t i j * x t j) t) :
    ∀ t ∈ Icc 0 T, ∀ i, 0 ≤ x t i := by
  let z : ℝ → Fin 3 → ℝ := fun t i => Real.exp (-K * t) * x t i
  have hz (t : ℝ) (ht : t ∈ Icc 0 T) (i : Fin 3) :
      HasDerivAt (fun s => z s i)
        ((∑ j : Fin 3, A t i j * z t j) - K * z t i) t := by
    have he : HasDerivAt (fun s : ℝ => Real.exp (-K * s))
        (-K * Real.exp (-K * t)) t := by
      convert ((hasDerivAt_id t).const_mul (-K)).exp using 1 <;>
        first | rfl | (simp [id] <;> ring)
    have h := he.mul (hx t ht i)
    convert h using 1 <;>
      first | rfl | (simp [z, Fin.sum_univ_three] <;> ring)
  have hz0 (i : Fin 3) : 0 ≤ z 0 i := by simpa [z] using hinit i
  let m : ℝ → ℝ := fun t => min (min (z t 0) (z t 1)) (z t 2)
  have hcont (i : Fin 3) : ContinuousOn (fun s => z s i) (Icc 0 T) := by
    intro t ht
    exact (hz t ht i).continuousAt.continuousWithinAt
  have hmcont : ContinuousOn m (Icc 0 T) := by
    exact ContinuousOn.inf (ContinuousOn.inf (hcont 0) (hcont 1)) (hcont 2)
  have hmle (t : ℝ) (i : Fin 3) : m t ≤ z t i := by
    fin_cases i
    · exact le_trans (min_le_left _ _) (min_le_left _ _)
    · exact le_trans (min_le_left _ _) (min_le_right _ _)
    · exact min_le_right _ _
  have hmchoose (t : ℝ) : ∃ i : Fin 3, m t = z t i := by
    dsimp [m]
    by_cases h01 : z t 0 ≤ z t 1
    · rw [min_eq_left h01]
      by_cases h02 : z t 0 ≤ z t 2
      · exact ⟨0, min_eq_left h02⟩
      · exact ⟨2, min_eq_right (le_of_not_ge h02)⟩
    · rw [min_eq_right (le_of_not_ge h01)]
      by_cases h12 : z t 1 ≤ z t 2
      · exact ⟨1, min_eq_left h12⟩
      · exact ⟨2, min_eq_right (le_of_not_ge h12)⟩
  intro t ht i
  by_contra! hbad
  have hneg : z t i < 0 := mul_neg_of_pos_of_neg (Real.exp_pos _) hbad
  obtain ⟨a, ha, hmin⟩ := isCompact_Icc.exists_isMinOn
    (show (Icc (0 : ℝ) T).Nonempty from ⟨0, le_rfl, hT⟩) hmcont
  obtain ⟨k, hk⟩ := hmchoose a
  have hnegmin : z a k < 0 := by
    rw [← hk]
    exact lt_of_le_of_lt (le_trans (hmin ht) (hmle t i)) hneg
  have hapos : 0 < a := by
    by_contra! hn
    have heq : a = 0 := le_antisymm hn ha.1
    rw [heq] at hnegmin
    exact (not_lt_of_ge (hz0 k)) hnegmin
  have hglobal (s : ℝ) (hs : s ∈ Icc 0 T) (j : Fin 3) : z a k ≤ z s j := by
    rw [← hk]
    exact le_trans (hmin hs) (hmle s j)
  have hdnonpos := left_min_deriv_nonpos (fun s => z s k) a _ hapos (hz a ha k)
    (fun s hs => hglobal s ⟨hs.1, le_trans hs.2 ha.2⟩ k)
  have hsum : 0 ≤ ∑ j : Fin 3, A a k j * (z a j - z a k) := by
    apply Finset.sum_nonneg
    intro j _
    by_cases h : j = k
    · subst j; simp
    · exact mul_nonneg (hoff a ha k j (Ne.symm h)) (sub_nonneg.mpr (hglobal a ha j))
  have hstrict : 0 < ((∑ j : Fin 3, A a k j) - K) * z a k :=
    mul_pos_of_neg_of_neg (sub_neg.mpr (hrow a ha k)) hnegmin
  have heq : (∑ j : Fin 3, A a k j * z a j) - K * z a k =
      (∑ j : Fin 3, A a k j * (z a j - z a k)) +
      ((∑ j : Fin 3, A a k j) - K) * z a k := by
    simp only [Fin.sum_univ_three]
    ring
  rw [heq] at hdnonpos
  linarith

-- Apply positivity and the accepted weighted contraction theorem columnwise.
theorem endpoint_columns (A C : ℝ → Matrix (Fin 3) (Fin 3) ℝ)
    (w dw : ℝ → Fin 3 → ℝ) (q : ℝ → ℝ) (T K : ℝ)
    (hT : 0 ≤ T) (hq : Continuous q) (hinit : C 0 = 1)
    (hoff : ∀ t ∈ Icc 0 T, ∀ i j, i ≠ j → 0 ≤ A t i j)
    (hrow : ∀ t ∈ Icc 0 T, ∀ i, (∑ j : Fin 3, A t i j) < K)
    (hODE : ∀ t ∈ Icc 0 T, ∀ i j : Fin 3,
      HasDerivAt (fun s => C s i j) ((A t * C t) i j) t)
    (hw : ∀ t ∈ Icc 0 T, ∀ i : Fin 3, HasDerivAt (fun s => w s i) (dw t i) t)
    (hwT : ∀ i, w T i = w 0 i)
    (hcol : ∀ t ∈ Icc 0 T, ∀ j : Fin 3,
      FloquetGronwall.columnRate A w dw t j ≤ q t * w t j) :
    (∀ i j, 0 ≤ C T i j) ∧
    (∀ j, FloquetSpectral.realColumnMass (w 0) (C T) j ≤
      Real.exp (∫ t in (0 : ℝ)..T, q t) * w 0 j) := by
  have hstart (i j : Fin 3) : 0 ≤ C 0 i j := by
    rw [hinit]
    by_cases h : i = j <;> simp [Matrix.one_apply, h]
  have hsol (j : Fin 3) (t : ℝ) (ht : t ∈ Icc 0 T) (i : Fin 3) :
      HasDerivAt (fun s => C s i j) (∑ k : Fin 3, A t i k * C t k j) t := by
    simpa only [Matrix.mul_apply] using hODE t ht i j
  have hp (j : Fin 3) := metzler_nonneg A (fun s i => C s i j) T K hT
      (fun i => hstart i j) hoff hrow (hsol j)
  constructor
  · intro i j; exact hp j T ⟨hT, le_rfl⟩ i
  · intro j
    have hb := FloquetGronwall.weighted_contraction A w dw (fun s i => C s i j)
      q T hT hq hw (hsol j) (hp j) hcol
    have hmass : FloquetGronwall.mass w (fun s i => C s i j) 0 = w 0 j := by
      fin_cases j <;> simp [FloquetGronwall.mass, hinit, Matrix.one_apply]
    have hend : FloquetGronwall.mass w (fun s i => C s i j) T =
        FloquetSpectral.realColumnMass (w 0) (C T) j := by
      simp [FloquetGronwall.mass, FloquetSpectral.realColumnMass, hwT]
    rw [hmass, hend] at hb
    simpa only [mul_comm] using hb

-- Instantiate the endpoint bound with the cofactor of the variational matrix.
theorem cofactor_endpoint (Φ J : ℝ → Matrix (Fin 3) (Fin 3) ℝ)
    (w dw : ℝ → Fin 3 → ℝ) (q : ℝ → ℝ) (T K : ℝ)
    (hT : 0 ≤ T) (hq : Continuous q) (hinit : Φ 0 = 1)
    (hoff : ∀ t ∈ Icc 0 T, ∀ i j, i ≠ j → 0 ≤ FloquetCompound.generator (J t) i j)
    (hrow : ∀ t ∈ Icc 0 T, ∀ i, (∑ j : Fin 3, FloquetCompound.generator (J t) i j) < K)
    (hODE : ∀ t ∈ Icc 0 T, ∀ i j : Fin 3,
      HasDerivAt (fun s => Φ s i j) ((J t * Φ t) i j) t)
    (hw : ∀ t ∈ Icc 0 T, ∀ i : Fin 3, HasDerivAt (fun s => w s i) (dw t i) t)
    (hwT : ∀ i, w T i = w 0 i)
    (hcol : ∀ t ∈ Icc 0 T, ∀ j : Fin 3,
      FloquetGronwall.columnRate (fun s => FloquetCompound.generator (J s)) w dw t j ≤ q t * w t j) :
    (∀ i j, 0 ≤ FloquetCompound.cofactor3 (Φ T) i j) ∧
    (∀ j, FloquetSpectral.realColumnMass (w 0) (FloquetCompound.cofactor3 (Φ T)) j ≤
      Real.exp (∫ t in (0 : ℝ)..T, q t) * w 0 j) := by
  have hc := FloquetCompound.cofactor_flow Φ J T hinit hODE
  exact endpoint_columns (fun s => FloquetCompound.generator (J s))
    (fun s => FloquetCompound.cofactor3 (Φ s)) w dw q T K hT hq hc.1 hoff hrow hc.2 hw hwT hcol

#print axioms left_min_deriv_nonpos
#print axioms metzler_nonneg
#print axioms endpoint_columns
#print axioms cofactor_endpoint
end FloquetPositive

namespace FloquetClosure
open Matrix MeasureTheory Set
open FloquetSpectral
set_option maxHeartbeats 12000000

-- Bridge the explicit matrix-vector product to Mathlib's linear algebra.
theorem mv_eq_mulVec (A : MatC) (v : VecC) : mv A v = A.mulVec v := by
  funext i
  simp [mv, Matrix.mulVec, dotProduct, Fin.sum_univ_three]

theorem coordinate_nonzero (v : VecC) (hv : v ≠ 0) : ∃ i, v i ≠ 0 := by
  by_contra! h
  apply hv
  funext i
  exact h i

-- Singularity at the unit eigenvalue, in determinant form.
theorem unit_det_zero (A : MatC) (u : VecC)
    (hu : ∃ i, u i ≠ 0) (he : mv A u = u) :
    ((1 : MatC) - A).det = 0 := by
  apply Matrix.exists_mulVec_eq_zero_iff.mp
  refine ⟨u, ?_, ?_⟩
  · intro hz
    obtain ⟨i, hi⟩ := hu
    exact hi (congrFun hz i)
  · rw [Matrix.sub_mulVec, Matrix.one_mulVec, ← mv_eq_mulVec, he, sub_self]

-- The weighted complex norm bound excludes singularity at 1.
theorem contraction_det_nonzero (C : MatC) (w : Fin 3 → ℝ) (b : ℝ)
    (hw : ∀ i, 0 < w i)
    (hc : ∀ j, columnMass w C j ≤ b * w j) (hb : b < 1) :
    ((1 : MatC) - C).det ≠ 0 := by
  intro hz
  obtain ⟨v, hv, he⟩ := Matrix.exists_mulVec_eq_zero_iff.mpr hz
  rw [Matrix.sub_mulVec, Matrix.one_mulVec, ← mv_eq_mulVec] at he
  have hfix : mv C v = v := (sub_eq_zero.mp he).symm
  have hmode : mv C v = fun i => (1 : ℂ) * v i := by simpa using hfix
  have h := weighted_eigenvalue_bound C w v 1 b hw hc (coordinate_nonzero v hv) hmode
  have h1 : (1 : ℝ) ≤ b := by simpa using h
  exact (not_lt_of_ge h1) hb

-- Exact 3D identity, with no invertibility assumption.
theorem cofactor_det_identity (A : MatC) :
    ((1 : MatC) - cofactorC A).det + ((1 : MatC) - A).det =
      (1 - A.det) * (2 - Matrix.trace A + A.det) := by
  simp only [Matrix.det_fin_three, Matrix.sub_apply, Matrix.trace,
    Matrix.diag_apply, Fin.sum_univ_three]
  norm_num [cofactorC, Matrix.one_apply] <;> ring

-- Explicit determinant factorization, including its remainder away from a unit root.
theorem characteristic_factor_identity (A : MatC) (z : ℂ) :
    (z • (1 : MatC) - A).det =
      (z - 1) * (z^2 + (1 - Matrix.trace A) * z + A.det) +
      z * ((1 : MatC) - A).det := by
  simp [Matrix.det_fin_three, Matrix.trace, Fin.sum_univ_three,
    Matrix.one_apply] <;> ring

-- Algebraic simplicity in explicit factorization form: the remaining
-- quadratic factor is nonzero at 1. No Jordan chain existence is assumed.
theorem simple_unit_from_contraction (A : MatC) (u : VecC)
    (w : Fin 3 → ℝ) (b : ℝ)
    (hu : ∃ i, u i ≠ 0) (he : mv A u = u)
    (hw : ∀ i, 0 < w i)
    (hc : ∀ j, columnMass w (cofactorC A) j ≤ b * w j)
    (hb : b < 1) :
    (∀ z : ℂ, (z • (1 : MatC) - A).det =
      (z - 1) * (z^2 + (1 - Matrix.trace A) * z + A.det)) ∧
    2 - Matrix.trace A + A.det ≠ 0 := by
  have hz := unit_det_zero A u hu he
  have hn := contraction_det_nonzero (cofactorC A) w b hw hc hb
  constructor
  · intro z
    rw [characteristic_factor_identity A z, hz, mul_zero, add_zero]
  · intro hbad
    have hid := cofactor_det_identity A
    rw [hz, add_zero, hbad, mul_zero] at hid
    exact hn hid

-- Composition with the actual continuous variational/cofactor equations.
-- The tangent unit eigenmode and validated column integral are explicit inputs.
theorem continuous_spectral_certificate
    (Φ J : ℝ → MatR) (w dw : ℝ → Fin 3 → ℝ) (q : ℝ → ℝ)
    (T K : ℝ) (u : VecC)
    (hT : 0 ≤ T) (hq : Continuous q) (hinit : Φ 0 = 1)
    (hoff : ∀ t ∈ Icc 0 T, ∀ i j, i ≠ j → 0 ≤ FloquetCompound.generator (J t) i j)
    (hrow : ∀ t ∈ Icc 0 T, ∀ i, (∑ j : Fin 3, FloquetCompound.generator (J t) i j) < K)
    (hODE : ∀ t ∈ Icc 0 T, ∀ i j : Fin 3,
      HasDerivAt (fun s => Φ s i j) ((J t * Φ t) i j) t)
    (hw : ∀ t ∈ Icc 0 T, ∀ i : Fin 3, HasDerivAt (fun s => w s i) (dw t i) t)
    (hwT : ∀ i, w T i = w 0 i)
    (hwpos : ∀ i, 0 < w 0 i)
    (hcol : ∀ t ∈ Icc 0 T, ∀ j : Fin 3,
      FloquetGronwall.columnRate (fun s => FloquetCompound.generator (J s)) w dw t j ≤ q t * w t j)
    (hneg : (∫ t in (0 : ℝ)..T, q t) < 0)
    (hu : ∃ i, u i ≠ 0) (hAu : mv (complexify (Φ T)) u = u) :
    ((∀ z : ℂ, (z • (1 : MatC) - complexify (Φ T)).det =
      (z - 1) * (z^2 + (1 - Matrix.trace (complexify (Φ T))) * z + (complexify (Φ T)).det)) ∧
    2 - Matrix.trace (complexify (Φ T)) + (complexify (Φ T)).det ≠ 0) ∧
    (∀ (v : VecC) (lam : ℂ), (∃ i, v i ≠ 0) → lam ≠ 1 →
      mv (complexify (Φ T)) v = (fun i => lam * v i) →
      ‖lam‖ ≤ Real.exp (∫ t in (0 : ℝ)..T, q t) ∧ ‖lam‖ < 1) := by
  let b := Real.exp (∫ t in (0 : ℝ)..T, q t)
  have hb : b < 1 := Real.exp_lt_one_iff.mpr hneg
  obtain ⟨hnonneg, hc⟩ := FloquetPositive.cofactor_endpoint Φ J w dw q T K
    hT hq hinit hoff hrow hODE hw hwT hcol
  have hc' (j : Fin 3) : columnMass (w 0) (cofactorC (complexify (Φ T))) j ≤ b * w 0 j := by
    rw [complex_cofactor_bridge, nonnegative_column_mass (w 0)
      (FloquetCompound.cofactor3 (Φ T)) hnonneg j]
    exact hc j
  constructor
  · exact simple_unit_from_contraction (complexify (Φ T)) u (w 0) b hu hAu hwpos hc' hb
  · intro v lam hv hl hAv
    exact transverse_bound (Φ T) (w 0) u v lam b hwpos hAu hAv hu hv hl hnonneg hc hb

-- Check that the signed Jacobian shape used in the physical calculation
-- gives the required Metzler generator. The actual differentiation remains separate.
def signedJacobian (a d p r s h sp : ℝ) : MatR :=
  ![![-a, 0, -p], ![-r, -d, 0], ![-20*s*r, -20*s*d, 20*sp*h-1]]

theorem physical_generator (a d p r s h sp : ℝ) :
    FloquetCompound.generator (signedJacobian a d p r s h sp) =
      ![![-d-1+20*sp*h, r, 20*s*r],
        ![0, -a-1+20*sp*h, 20*s*d], ![p, 0, -a-d]] := by
  ext i j
  simp only [FloquetCompound.generator, Matrix.sub_apply, Matrix.smul_apply,
    Matrix.transpose_apply, Matrix.trace, Matrix.diag_apply, Fin.sum_univ_three]
  fin_cases i <;> fin_cases j <;>
    norm_num [signedJacobian, Matrix.one_apply] <;> ring

theorem physical_metzler (a d p r s h sp : ℝ)
    (hd : 0 ≤ d) (hp : 0 ≤ p) (hr : 0 ≤ r) (hs : 0 ≤ s)
    (i j : Fin 3) (hij : i ≠ j) :
    0 ≤ FloquetCompound.generator (signedJacobian a d p r s h sp) i j := by
  rw [physical_generator]
  fin_cases i <;> fin_cases j
  all_goals
    first
    | exact (hij rfl).elim
    | exact hr
    | exact hp
    | exact le_rfl
    | exact mul_nonneg (mul_nonneg (by norm_num : (0 : ℝ) ≤ 20) hs) hr
    | exact mul_nonneg (mul_nonneg (by norm_num : (0 : ℝ) ≤ 20) hs) hd
    | (norm_num <;> positivity)

#print axioms mv_eq_mulVec
#print axioms coordinate_nonzero
#print axioms unit_det_zero
#print axioms contraction_det_nonzero
#print axioms cofactor_det_identity
#print axioms characteristic_factor_identity
#print axioms simple_unit_from_contraction
#print axioms continuous_spectral_certificate
#print axioms physical_generator
#print axioms physical_metzler
end FloquetClosure


namespace FloquetPhysical
open Matrix Set MeasureTheory
open FloquetSpectral
set_option maxHeartbeats 12000000

noncomputable def Hrate (R g H : ℝ) : ℝ :=
  g * (2 - H) - R * Real.tanh H

def Grate (g I : ℝ) : ℝ := I * (1-g) - g

noncomputable def Irate (R g H I : ℝ) : ℝ :=
  20 * Real.tanh I * Hrate R g H + 1 - I

noncomputable def velocity (R : ℝ) (g H I : ℝ → ℝ) (t : ℝ) : Fin 3 → ℝ :=
  ![Grate (g t) (I t), -Hrate R (g t) (H t), -Irate R (g t) (H t) (I t)]

noncomputable def jac (R : ℝ) (g H I : ℝ → ℝ) (t : ℝ) : MatR :=
  FloquetClosure.signedJacobian (1 + I t)
    (g t + R * (1 - Real.tanh (H t)^2))
    (1-g t) (2-H t) (Real.tanh (I t))
    (Hrate R (g t) (H t)) (1-Real.tanh (I t)^2)

theorem tanh_derivative (x : ℝ) :
    HasDerivAt Real.tanh (1 - Real.tanh x ^ 2) x := by
  have hc : Real.cosh x ≠ 0 := ne_of_gt (Real.cosh_pos x)
  have hd := (Real.hasDerivAt_sinh x).div (Real.hasDerivAt_cosh x) hc
  convert hd using 1
  all_goals
    first
    | (funext y; exact Real.tanh_eq_sinh_div_cosh y)
    | (rw [Real.tanh_eq_sinh_div_cosh]; field_simp [hc] <;> ring)

-- Differentiate the actual three ODE components along a solution,
-- in the signed coordinates (gamma,-H,-I).
theorem velocity_derivative
    (R : ℝ) (g H I : ℝ → ℝ) (t : ℝ)
    (hg : HasDerivAt g (Grate (g t) (I t)) t)
    (hH : HasDerivAt H (Hrate R (g t) (H t)) t)
    (hI : HasDerivAt I (Irate R (g t) (H t) (I t)) t)
    (i : Fin 3) :
    HasDerivAt (fun u => velocity R g H I u i)
      (∑ j : Fin 3, jac R g H I t i j * velocity R g H I t j) t := by
  have d1 := (hI.mul ((hasDerivAt_const t (1 : ℝ)).sub hg)).sub hg
  have dH := (tanh_derivative (H t)).comp t hH
  have dI := (tanh_derivative (I t)).comp t hI
  have d2 := (hg.mul ((hasDerivAt_const t (2 : ℝ)).sub hH)).sub
    ((hasDerivAt_const t R).mul dH)
  have d3 := ((((hasDerivAt_const t (20 : ℝ)).mul dI).mul d2).add
    (hasDerivAt_const t (1 : ℝ))).sub hI
  fin_cases i
  · convert d1 using 1
    all_goals
      first
      | rfl
      | (funext u; simp [velocity, Grate, Hrate, Irate, Function.comp_def] <;> ring)
      | (simp [velocity, jac, FloquetClosure.signedJacobian,
          Grate, Hrate, Irate, Fin.sum_univ_three, Function.comp_def] <;> ring)
  · convert d2.neg using 1
    all_goals
      first
      | rfl
      | (funext u; simp [velocity, Grate, Hrate, Irate, Function.comp_def] <;> ring)
      | (simp [velocity, jac, FloquetClosure.signedJacobian,
          Grate, Hrate, Irate, Fin.sum_univ_three, Function.comp_def] <;> ring)
  · convert d3.neg using 1
    all_goals
      first
      | rfl
      | (funext u; simp [velocity, Grate, Hrate, Irate, Function.comp_def] <;> ring)
      | (simp [velocity, jac, FloquetClosure.signedJacobian,
          Grate, Hrate, Irate, Fin.sum_univ_three, Function.comp_def] <;> ring)

-- Energy estimate for uniqueness, independent of any sign of the Jacobian.
theorem energy_term (a b c M : ℝ) (hM : 0 ≤ M) (hc : |c| ≤ M) :
    2 * (c * a * b) ≤ M * (a^2 + b^2) := by
  have h1 : c * a * b ≤ |c| * |a| * |b| := by
    simpa only [abs_mul] using le_abs_self (c*a*b)
  have h2 := mul_le_mul_of_nonneg_right
    (mul_le_mul_of_nonneg_right hc (abs_nonneg a)) (abs_nonneg b)
  have h3 : 2 * (|a| * |b|) ≤ a^2 + b^2 := by
    have ha : |a|^2 = a^2 := sq_abs a
    have hb : |b|^2 = b^2 := sq_abs b
    nlinarith [sq_nonneg (|a| - |b|)]
  calc
    _ ≤ 2 * (|c| * |a| * |b|) := by linarith only [h1]
    _ ≤ 2 * (M * |a| * |b|) := by linarith only [h2]
    _ = M * (2 * (|a| * |b|)) := by ring
    _ ≤ _ := mul_le_mul_of_nonneg_left h3 hM

def energy (d : ℝ → Fin 3 → ℝ) (t : ℝ) : ℝ :=
  (d t 0)^2 + (d t 1)^2 + (d t 2)^2

def energyRate (J : ℝ → MatR) (d : ℝ → Fin 3 → ℝ) (t : ℝ) : ℝ :=
  2 * (d t 0 * (∑ j : Fin 3, J t 0 j * d t j) +
       d t 1 * (∑ j : Fin 3, J t 1 j * d t j) +
       d t 2 * (∑ j : Fin 3, J t 2 j * d t j))

theorem linear_zero_endpoint
    (J : ℝ → MatR) (d : ℝ → Fin 3 → ℝ) (T M : ℝ)
    (hT : 0 ≤ T) (hM : 0 ≤ M)
    (hbound : ∀ t ∈ Icc 0 T, ∀ i j, |J t i j| ≤ M)
    (hd : ∀ t ∈ Icc 0 T, ∀ i : Fin 3,
      HasDerivAt (fun s => d s i) (∑ j : Fin 3, J t i j * d t j) t)
    (hzero : ∀ i, d 0 i = 0) :
    ∀ i, d T i = 0 := by
  have hder (t : ℝ) (ht : t ∈ Icc 0 T) :
      HasDerivAt (energy d) (energyRate J d t) t := by
    have d0 := (hd t ht 0).mul (hd t ht 0)
    have d1 := (hd t ht 1).mul (hd t ht 1)
    have d2 := (hd t ht 2).mul (hd t ht 2)
    convert (d0.add d1).add d2 using 1
    all_goals
      first
      | (funext u
         change (d u 0)^2 + (d u 1)^2 + (d u 2)^2 =
           d u 0 * d u 0 + d u 1 * d u 1 + d u 2 * d u 2
         ring)
      | (unfold energyRate; ring)
  have hineq (t : ℝ) (ht : t ∈ Icc 0 T) :
      energyRate J d t ≤ (6*M)*energy d t := by
    have b00 := energy_term (d t 0) (d t 0) (J t 0 0) M hM (hbound t ht 0 0)
    have b01 := energy_term (d t 0) (d t 1) (J t 0 1) M hM (hbound t ht 0 1)
    have b02 := energy_term (d t 0) (d t 2) (J t 0 2) M hM (hbound t ht 0 2)
    have b10 := energy_term (d t 1) (d t 0) (J t 1 0) M hM (hbound t ht 1 0)
    have b11 := energy_term (d t 1) (d t 1) (J t 1 1) M hM (hbound t ht 1 1)
    have b12 := energy_term (d t 1) (d t 2) (J t 1 2) M hM (hbound t ht 1 2)
    have b20 := energy_term (d t 2) (d t 0) (J t 2 0) M hM (hbound t ht 2 0)
    have b21 := energy_term (d t 2) (d t 1) (J t 2 1) M hM (hbound t ht 2 1)
    have b22 := energy_term (d t 2) (d t 2) (J t 2 2) M hM (hbound t ht 2 2)
    unfold energyRate energy
    simp only [Fin.sum_univ_three]
    nlinarith only [b00,b01,b02,b10,b11,b12,b20,b21,b22]
  have hcomp := FloquetGronwall.scalar_comparison
    (energy d) (energyRate J d) (fun _ => 6*M) T hT continuous_const hder hineq
  have hE0 : energy d 0 = 0 := by simp [energy, hzero]
  rw [hE0, zero_mul] at hcomp
  unfold energy at hcomp
  intro i
  fin_cases i
  · change d T 0 = 0
    have hz : (d T 0)^2 = 0 := by
      nlinarith only [hcomp, sq_nonneg (d T 0), sq_nonneg (d T 1), sq_nonneg (d T 2)]
    have hm : d T 0 * d T 0 = 0 := by
      simpa only [pow_two] using hz
    exact (mul_eq_zero.mp hm).elim id id
  · change d T 1 = 0
    have hz : (d T 1)^2 = 0 := by
      nlinarith only [hcomp, sq_nonneg (d T 0), sq_nonneg (d T 1), sq_nonneg (d T 2)]
    have hm : d T 1 * d T 1 = 0 := by
      simpa only [pow_two] using hz
    exact (mul_eq_zero.mp hm).elim id id
  · change d T 2 = 0
    have hz : (d T 2)^2 = 0 := by
      nlinarith only [hcomp, sq_nonneg (d T 0), sq_nonneg (d T 1), sq_nonneg (d T 2)]
    have hm : d T 2 * d T 2 = 0 := by
      simpa only [pow_two] using hz
    exact (mul_eq_zero.mp hm).elim id id

-- Transport a real variational solution by the fundamental matrix.
theorem tangent_transport
    (Φ J : ℝ → MatR) (v : ℝ → Fin 3 → ℝ) (T M : ℝ)
    (hT : 0 ≤ T) (hM : 0 ≤ M)
    (hbound : ∀ t ∈ Icc 0 T, ∀ i j, |J t i j| ≤ M)
    (hinit : Φ 0 = 1)
    (hΦ : ∀ t ∈ Icc 0 T, ∀ i j : Fin 3,
      HasDerivAt (fun s => Φ s i j) ((J t * Φ t) i j) t)
    (hv : ∀ t ∈ Icc 0 T, ∀ i : Fin 3,
      HasDerivAt (fun s => v s i) (∑ j : Fin 3, J t i j * v t j) t) :
    ∀ i : Fin 3, (∑ j : Fin 3, Φ T i j * v 0 j) = v T i := by
  let d : ℝ → Fin 3 → ℝ := fun t i => v t i -
    (Φ t i 0 * v 0 0 + Φ t i 1 * v 0 1 + Φ t i 2 * v 0 2)
  have hd (t : ℝ) (ht : t ∈ Icc 0 T) (i : Fin 3) :
      HasDerivAt (fun s => d s i) (∑ j : Fin 3, J t i j * d t j) t := by
    have h0 := (hΦ t ht i 0).mul_const (v 0 0)
    have h1 := (hΦ t ht i 1).mul_const (v 0 1)
    have h2 := (hΦ t ht i 2).mul_const (v 0 2)
    convert (hv t ht i).sub ((h0.add h1).add h2) using 1
    all_goals
      first
      | rfl
      | (funext u; rfl)
      | (simp only [Matrix.mul_apply, Fin.sum_univ_three]; dsimp [d]; ring)
  have hzero : ∀ i, d 0 i = 0 := by
    intro i
    fin_cases i <;> norm_num [d, hinit, Matrix.one_apply]
  have hz := linear_zero_endpoint J d T M hT hM hbound hd hzero
  intro i
  have hi := hz i
  simp only [d] at hi
  simp only [Fin.sum_univ_three]
  linarith only [hi]

-- The unit mode is derived from endpoint periodicity of the state;
-- no eigenmode assumption is used.
theorem physical_tangent_mode
    (R : ℝ) (g H I : ℝ → ℝ) (Φ : ℝ → MatR) (T M : ℝ)
    (hT : 0 ≤ T) (hM : 0 ≤ M)
    (hbound : ∀ t ∈ Icc 0 T, ∀ i j, |jac R g H I t i j| ≤ M)
    (hinit : Φ 0 = 1)
    (hΦ : ∀ t ∈ Icc 0 T, ∀ i j : Fin 3,
      HasDerivAt (fun s => Φ s i j) ((jac R g H I t * Φ t) i j) t)
    (hg : ∀ t ∈ Icc 0 T, HasDerivAt g (Grate (g t) (I t)) t)
    (hH : ∀ t ∈ Icc 0 T, HasDerivAt H (Hrate R (g t) (H t)) t)
    (hI : ∀ t ∈ Icc 0 T, HasDerivAt I (Irate R (g t) (H t) (I t)) t)
    (hperiod : g T = g 0 ∧ H T = H 0 ∧ I T = I 0)
    (hnonzero : ∃ i, velocity R g H I 0 i ≠ 0) :
    ∃ u : VecC, (∃ i, u i ≠ 0) ∧ mv (complexify (Φ T)) u = u := by
  have hvel := tangent_transport Φ (jac R g H I) (velocity R g H I)
    T M hT hM hbound hinit hΦ
    (fun t ht i => velocity_derivative R g H I t (hg t ht) (hH t ht) (hI t ht) i)
  have hp : ∀ i, velocity R g H I T i = velocity R g H I 0 i := by
    intro i
    simp only [velocity, hperiod.1, hperiod.2.1, hperiod.2.2]
  refine ⟨fun i => (velocity R g H I 0 i : ℂ), ?_, ?_⟩
  · obtain ⟨i, hi⟩ := hnonzero
    refine ⟨i, ?_⟩
    change (↑(velocity R g H I 0 i) : ℂ) ≠ 0
    exact_mod_cast hi
  · funext i
    have hh := (hvel i).trans (hp i)
    simp only [Fin.sum_univ_three] at hh
    change (↑(Φ T i 0) : ℂ) * ↑(velocity R g H I 0 0) +
      ↑(Φ T i 1) * ↑(velocity R g H I 0 1) +
      ↑(Φ T i 2) * ↑(velocity R g H I 0 2) = ↑(velocity R g H I 0 i)
    exact_mod_cast hh

#print axioms tanh_derivative
#print axioms velocity_derivative
#print axioms energy_term
#print axioms linear_zero_endpoint
#print axioms tangent_transport
#print axioms physical_tangent_mode
end FloquetPhysical


namespace FloquetPhysicalCertificate
open Matrix Set MeasureTheory
open FloquetSpectral FloquetPhysical
set_option maxHeartbeats 12000000

theorem tanh_nonnegative (x : ℝ) (hx : 0 ≤ x) :
    0 ≤ Real.tanh x := by
  rw [Real.tanh_eq_sinh_div_cosh]
  exact div_nonneg (Real.sinh_nonneg_iff.mpr hx) (Real.cosh_pos x).le

theorem tanh_slope_nonnegative (x : ℝ) :
    0 ≤ 1 - Real.tanh x ^ 2 := by
  exact sub_nonneg.mpr (le_of_lt ((sq_lt_one_iff_abs_lt_one (Real.tanh x)).mpr
    (Real.abs_tanh_lt_one x)))

-- Directional derivative along an arbitrary differentiable state curve,
-- not just along an ODE solution.
theorem physical_directional_derivative
    (R : ℝ) (g H I : ℝ → ℝ) (t dg dh di : ℝ)
    (hg : HasDerivAt g dg t)
    (hH : HasDerivAt H dh t)
    (hI : HasDerivAt I di t)
    (i : Fin 3) :
    HasDerivAt (fun u => velocity R g H I u i)
      (∑ j : Fin 3, jac R g H I t i j * (![dg, -dh, -di] : Fin 3 → ℝ) j) t := by
  have d1 := (hI.mul ((hasDerivAt_const t (1 : ℝ)).sub hg)).sub hg
  have dH := (tanh_derivative (H t)).comp t hH
  have dI := (tanh_derivative (I t)).comp t hI
  have d2 := (hg.mul ((hasDerivAt_const t (2 : ℝ)).sub hH)).sub
    ((hasDerivAt_const t R).mul dH)
  have d3 := ((((hasDerivAt_const t (20 : ℝ)).mul dI).mul d2).add
    (hasDerivAt_const t (1 : ℝ))).sub hI
  fin_cases i
  · convert d1 using 1
    all_goals
      first
      | rfl
      | (funext u; simp [velocity, Grate, Hrate, Irate, Function.comp_def] <;> ring)
      | (simp [velocity, jac, FloquetClosure.signedJacobian,
          Grate, Hrate, Irate, Fin.sum_univ_three, Function.comp_def] <;> ring)
  · convert d2.neg using 1
    all_goals
      first
      | rfl
      | (funext u; simp [velocity, Grate, Hrate, Irate, Function.comp_def] <;> ring)
      | (simp [velocity, jac, FloquetClosure.signedJacobian,
          Grate, Hrate, Irate, Fin.sum_univ_three, Function.comp_def] <;> ring)
  · convert d3.neg using 1
    all_goals
      first
      | rfl
      | (funext u; simp [velocity, Grate, Hrate, Irate, Function.comp_def] <;> ring)
      | (simp [velocity, jac, FloquetClosure.signedJacobian,
          Grate, Hrate, Irate, Fin.sum_univ_three, Function.comp_def] <;> ring)

theorem domain_metzler
    (R : ℝ) (g H I : ℝ → ℝ) (t : ℝ)
    (hR : 0 ≤ R) (hg0 : 0 ≤ g t) (hg1 : g t ≤ 1)
    (hH : H t ≤ 2) (hI : 0 ≤ I t)
    (i j : Fin 3) (hij : i ≠ j) :
    0 ≤ FloquetCompound.generator (jac R g H I t) i j := by
  unfold jac
  apply FloquetClosure.physical_metzler
  · exact add_nonneg hg0 (mul_nonneg hR (tanh_slope_nonnegative (H t)))
  · exact sub_nonneg.mpr hg1
  · exact sub_nonneg.mpr hH
  · exact tanh_nonnegative (I t) hI
  · exact hij

-- Unnormalized column inequalities: no division by a weight is needed.
noncomputable def physicalColumn
    (R : ℝ) (g H I : ℝ → ℝ) (w dw : ℝ → Fin 3 → ℝ)
    (t : ℝ) (j : Fin 3) : ℝ :=
  let a := 1 + I t
  let d := g t + R * (1 - Real.tanh (H t)^2)
  let p := 1 - g t
  let r := 2 - H t
  let s := Real.tanh (I t)
  let h := Hrate R (g t) (H t)
  let sp := 1 - Real.tanh (I t)^2
  (![dw t 0 + w t 0 * (-d-1+20*sp*h) + w t 2 * p,
     dw t 1 + w t 0 * r + w t 1 * (-a-1+20*sp*h),
     dw t 2 + w t 0 * (20*s*r) + w t 1 * (20*s*d) - w t 2 * (a+d)]
       : Fin 3 → ℝ) j

theorem physical_column_identity
    (R : ℝ) (g H I : ℝ → ℝ) (w dw : ℝ → Fin 3 → ℝ)
    (t : ℝ) (j : Fin 3) :
    FloquetGronwall.columnRate
      (fun u => FloquetCompound.generator (jac R g H I u)) w dw t j =
      physicalColumn R g H I w dw t j := by
  fin_cases j <;>
    simp [FloquetGronwall.columnRate, jac, FloquetClosure.physical_generator,
      physicalColumn] <;> ring

-- Unified conditional certificate for the actual e=20 equations.
-- The periodic orbit, fundamental matrix, bounds and integral are inputs,
-- not claimed to be constructed here.
theorem physical_spectral_certificate
    (R : ℝ) (g H I : ℝ → ℝ) (Φ : ℝ → MatR)
    (w dw : ℝ → Fin 3 → ℝ) (q : ℝ → ℝ) (T M K : ℝ)
    (hT : 0 ≤ T) (hM : 0 ≤ M) (hR : 0 ≤ R)
    (hq : Continuous q) (hinit : Φ 0 = 1)
    (hdom : ∀ t ∈ Icc 0 T, 0 ≤ g t ∧ g t ≤ 1 ∧ H t ≤ 2 ∧ 0 ≤ I t)
    (hbound : ∀ t ∈ Icc 0 T, ∀ i j, |jac R g H I t i j| ≤ M)
    (hrow : ∀ t ∈ Icc 0 T, ∀ i,
      (∑ j : Fin 3, FloquetCompound.generator (jac R g H I t) i j) < K)
    (hΦ : ∀ t ∈ Icc 0 T, ∀ i j : Fin 3,
      HasDerivAt (fun s => Φ s i j) ((jac R g H I t * Φ t) i j) t)
    (hg : ∀ t ∈ Icc 0 T, HasDerivAt g (Grate (g t) (I t)) t)
    (hH : ∀ t ∈ Icc 0 T, HasDerivAt H (Hrate R (g t) (H t)) t)
    (hI : ∀ t ∈ Icc 0 T, HasDerivAt I (Irate R (g t) (H t) (I t)) t)
    (hperiod : g T = g 0 ∧ H T = H 0 ∧ I T = I 0)
    (hnonzero : ∃ i, velocity R g H I 0 i ≠ 0)
    (hw : ∀ t ∈ Icc 0 T, ∀ i : Fin 3, HasDerivAt (fun s => w s i) (dw t i) t)
    (hwT : ∀ i, w T i = w 0 i)
    (hwpos : ∀ i, 0 < w 0 i)
    (hcol : ∀ t ∈ Icc 0 T, ∀ j : Fin 3,
      physicalColumn R g H I w dw t j ≤ q t * w t j)
    (hneg : (∫ t in (0 : ℝ)..T, q t) < 0) :
    ((∀ z : ℂ, (z • (1 : MatC) - complexify (Φ T)).det =
      (z - 1) * (z^2 + (1 - Matrix.trace (complexify (Φ T))) * z + (complexify (Φ T)).det)) ∧
    2 - Matrix.trace (complexify (Φ T)) + (complexify (Φ T)).det ≠ 0) ∧
    (∀ (v : VecC) (lam : ℂ), (∃ i, v i ≠ 0) → lam ≠ 1 →
      mv (complexify (Φ T)) v = (fun i => lam * v i) →
      ‖lam‖ ≤ Real.exp (∫ t in (0 : ℝ)..T, q t) ∧ ‖lam‖ < 1) := by
  obtain ⟨u, hu, hAu⟩ := physical_tangent_mode R g H I Φ T M
    hT hM hbound hinit hΦ hg hH hI hperiod hnonzero
  have hoff : ∀ t ∈ Icc 0 T, ∀ i j, i ≠ j →
      0 ≤ FloquetCompound.generator (jac R g H I t) i j := by
    intro t ht i j hij
    obtain ⟨h0, h1, h2, h3⟩ := hdom t ht
    exact domain_metzler R g H I t hR h0 h1 h2 h3 i j hij
  have hc : ∀ t ∈ Icc 0 T, ∀ j : Fin 3,
      FloquetGronwall.columnRate (fun s => FloquetCompound.generator (jac R g H I s))
        w dw t j ≤ q t * w t j := by
    intro t ht j
    rw [physical_column_identity]
    exact hcol t ht j
  exact FloquetClosure.continuous_spectral_certificate Φ (jac R g H I) w dw q T K u
    hT hq hinit hoff hrow hΦ hw hwT hwpos hc hneg hu hAu

-- Rational interface to the numerical integral, not a verification of it.
theorem integral_margin (q : ℝ → ℝ) (T : ℝ)
    (h : (∫ t in (0 : ℝ)..T, q t) ≤ -(309 : ℝ)/100) :
    (∫ t in (0 : ℝ)..T, q t) < 0 ∧
    Real.exp (∫ t in (0 : ℝ)..T, q t) ≤ Real.exp (-(309 : ℝ)/100) := by
  constructor
  · linarith
  · exact Real.exp_le_exp.mpr h

#print axioms tanh_nonnegative
#print axioms tanh_slope_nonnegative
#print axioms physical_directional_derivative
#print axioms domain_metzler
#print axioms physical_column_identity
#print axioms physical_spectral_certificate
#print axioms integral_margin
end FloquetPhysicalCertificate
