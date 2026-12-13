import Floquet

namespace PeriodicBounds

/-- First component of the original Physics v1.5 vector field. -/
def physicsGammaRhs (k G b I x : ℝ) : ℝ :=
  k * I * (1 - x / G) - b * x

/-- Second component of the original Physics v1.5 vector field. -/
def physicsEntropyRhs (c K R epsH γ x : ℝ) : ℝ :=
  c * γ * (K - x) - R * gate epsH x

/-- Third component, using the second component as H-dot. -/
def physicsProcessingRhs (e g q epsI c K R epsH γ H x : ℝ) : ℝ :=
  e * gate epsI x * physicsEntropyRhs c K R epsH γ H + g * (q - x)

theorem physics_gamma_partial (k G b I x : ℝ) :
    deriv (fun y : ℝ => physicsGammaRhs k G b I y) x = -(k * I / G) - b := by
  have h : HasDerivAt (fun y : ℝ => physicsGammaRhs k G b I y)
      (-(k * I / G) - b) x := by
    unfold physicsGammaRhs
    have h1 : HasDerivAt (fun y : ℝ => (1 - y / G)) (-1 / G) x := by
      fun_prop
    have h2 := (h1.const_mul (k * I)).sub ((hasDerivAt_id' x).const_mul b)
    convert h2 using 1 <;> dsimp <;> ring
  exact h.deriv

theorem physics_entropy_partial (c K R epsH γ H : ℝ) :
    deriv (fun y : ℝ => physicsEntropyRhs c K R epsH γ y) H =
      -(c * γ) - R * ((1 - gate epsH H ^ 2) / epsH) := by
  have h1 : HasDerivAt (fun y : ℝ => c * γ * (K - y)) (-(c * γ)) H := by
    have hlin : HasDerivAt (fun y : ℝ => K - y) (-1) H := by fun_prop
    have hh := hlin.const_mul (c * γ)
    convert hh using 1 <;> ring
  have h2 : HasDerivAt (fun y : ℝ => R * gate epsH y)
      (R * ((1 - gate epsH H ^ 2) / epsH)) H := by
    have hh := (gate_derivative epsH H).const_mul R
    convert hh using 1 <;> ring
  have h := h1.sub h2
  unfold physicsEntropyRhs
  have h' : HasDerivAt (fun y : ℝ => c * γ * (K - y) - R * gate epsH y)
      (-(c * γ) - R * ((1 - gate epsH H ^ 2) / epsH)) H := by
    convert h using 1 <;> ring
  exact h'.deriv

theorem physics_processing_partial (e g q epsI c K R epsH γ H I : ℝ) :
    deriv (fun y : ℝ => physicsProcessingRhs e g q epsI c K R epsH γ H y) I =
      e * ((1 - gate epsI I ^ 2) / epsI) *
        physicsEntropyRhs c K R epsH γ H - g := by
  have h1 : HasDerivAt (fun y : ℝ => e * gate epsI y *
      physicsEntropyRhs c K R epsH γ H)
      (e * ((1 - gate epsI I ^ 2) / epsI) *
        physicsEntropyRhs c K R epsH γ H) I := by
    have hh := (gate_derivative epsI I).const_mul e
    convert hh.const_mul (physicsEntropyRhs c K R epsH γ H) using 1 <;> ring
  have h2 : HasDerivAt (fun y : ℝ => g * (q - y)) (-g) I := by
    have hlin : HasDerivAt (fun y : ℝ => q - y) (-1) I := by fun_prop
    have hh := hlin.const_mul g
    convert hh using 1 <;> ring
  have h := h1.add h2
  unfold physicsProcessingRhs
  have h' : HasDerivAt (fun y : ℝ =>
      e * gate epsI y * physicsEntropyRhs c K R epsH γ H + g * (q - y))
      (e * ((1 - gate epsI I ^ 2) / epsI) *
        physicsEntropyRhs c K R epsH γ H - g) I := by
    convert h using 1 <;> ring
  exact h'.deriv

/-- The trace of the Jacobian is computed directly from all three original ODEs.
    This is an exact derivative identity; Liouville's formula remains separate. -/
theorem physics_divergence_formula (k G b c K R epsH γ H I e g q epsI : ℝ) :
    deriv (fun x : ℝ => physicsGammaRhs k G b I x) γ +
      deriv (fun x : ℝ => physicsEntropyRhs c K R epsH x H) H +
      deriv (fun x : ℝ => physicsProcessingRhs e g q epsI c K R epsH γ H x) I =
      (-(b + k * I / G)) -
        (c * γ + R * ((1 - gate epsH H ^ 2) / epsH)) - g +
        e * ((1 - gate epsI I ^ 2) / epsI) *
          physicsEntropyRhs c K R epsH γ H := by
  rw [physics_gamma_partial, physics_entropy_partial, physics_processing_partial]
  ring

#print axioms physics_divergence_formula

end PeriodicBounds
