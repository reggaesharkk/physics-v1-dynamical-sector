module
public import TangentTransport
public import Mathlib.Analysis.Calculus.FDeriv.Prod

@[expose] public section


/-! Identify the Fréchet derivative of the wall field with its coordinate Jacobian. -/
namespace FloquetBridge

noncomputable section
open scoped BigOperators

def stateVec : State →L[ℝ] Vec3 := ContinuousLinearMap.pi
  ![ContinuousLinearMap.fst ℝ ℝ (ℝ × ℝ),
    (ContinuousLinearMap.fst ℝ ℝ ℝ).comp (ContinuousLinearMap.snd ℝ ℝ (ℝ × ℝ)),
    (ContinuousLinearMap.snd ℝ ℝ ℝ).comp (ContinuousLinearMap.snd ℝ ℝ (ℝ × ℝ))]

def vecState : Vec3 →L[ℝ] State :=
  (ContinuousLinearMap.proj 0).prod ((ContinuousLinearMap.proj 1).prod (ContinuousLinearMap.proj 2))

def stateMatrix (M : RMat3) : State →L[ℝ] State :=
  vecState.comp ((jacMap M).comp stateVec)

theorem stateVec_apply (z : State) : stateVec z = ![z.1, z.2.1, z.2.2] := by
  funext j
  fin_cases j <;> rfl

theorem stateField_fderiv (r : ℝ) (z : State) :
    fderiv ℝ (stateField r) z = stateMatrix (jac3 r z.1 z.2.1 z.2.2) := by
  apply ContinuousLinearMap.ext
  intro v
  have hl : HasDerivAt (fun t : ℝ => z + t • v) v 0 := by
    simpa only [id_eq, one_smul] using
      (((hasDerivAt_id (0:ℝ)).smul_const v).const_add z)
  have hf := ((stateField_contDiff r : ContDiff ℝ 1 (stateField r)).differentiable
    (by norm_num) z).hasFDerivAt
  have hf' : HasFDerivAt (stateField r) (fderiv ℝ (stateField r) z)
      ((fun t : ℝ => z + t • v) 0) := by simpa using hf
  have hd : HasDerivAt (fun t : ℝ => stateField r (z + t • v))
      ((fderiv ℝ (stateField r) z) v) 0 := by
    simpa only [Function.comp_def] using (hf'.comp_hasDerivAt 0 hl)
  obtain ⟨h1, h2, h3⟩ := jac3_directional hl.fst hl.snd.fst hl.snd.snd (r := r)
  have d1 : HasDerivAt (fun t : ℝ => (stateField r (z + t • v)).1)
      (((fderiv ℝ (stateField r) z) v).1) 0 := by
    simpa using hd.hasFDerivAt.fst.hasDerivAt
  have d2 : HasDerivAt (fun t : ℝ => (stateField r (z + t • v)).2.1)
      (((fderiv ℝ (stateField r) z) v).2.1) 0 := by
    simpa using hd.hasFDerivAt.snd.fst.hasDerivAt
  have d3 : HasDerivAt (fun t : ℝ => (stateField r (z + t • v)).2.2)
      (((fderiv ℝ (stateField r) z) v).2.2) 0 := by
    simpa using hd.hasFDerivAt.snd.snd.hasDerivAt
  have e1 := d1.unique h1
  have e2 := d2.unique h2
  have e3 := d3.unique h3
  simp only [zero_smul, add_zero] at e1 e2 e3
  apply Prod.ext
  · change _ = (jacMap (jac3 r z.1 z.2.1 z.2.2) (stateVec v)) 0
    rw [jacMap_apply, stateVec_apply]
    exact e1
  · apply Prod.ext
    · change _ = (jacMap (jac3 r z.1 z.2.1 z.2.2) (stateVec v)) 1
      rw [jacMap_apply, stateVec_apply]
      exact e2
    · change _ = (jacMap (jac3 r z.1 z.2.1 z.2.2) (stateVec v)) 2
      rw [jacMap_apply, stateVec_apply]
      exact e3

#print axioms stateVec_apply
#print axioms stateField_fderiv
end
end FloquetBridge
end
