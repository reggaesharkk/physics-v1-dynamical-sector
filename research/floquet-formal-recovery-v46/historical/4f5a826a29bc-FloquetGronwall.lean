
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
