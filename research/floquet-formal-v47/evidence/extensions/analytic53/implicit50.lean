import Mathlib.Analysis.Calculus.FDeriv.OfCompLeft
import Mathlib.Analysis.Calculus.Deriv.Basic
import Mathlib.Analysis.Calculus.FDeriv.Prod

/-! Differentiation of an existing continuous implicit solution at a point.
The joint derivative and nonzero time derivative suffice. -/
namespace FloquetBridge
noncomputable section
open Filter Set
open scoped Topology

variable {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]

theorem hasFDerivAt_implicit_of_continuous {f : E × ℝ → ℝ} {τ : E → ℝ}
    {x : E} {t b : ℝ} {A : E →L[ℝ] ℝ}
    (hτ : τ x = t) (hc : ContinuousAt τ x)
    (hf : HasFDerivAt f (A.coprod (ContinuousLinearMap.toSpanSingleton ℝ b)) (x,t))
    (hb : b ≠ 0) (he : ∀ᶠ y in 𝓝 x, f (y,τ y) = f (x,t)) :
    HasFDerivAt τ ((-b⁻¹) • A) x := by
  let B := ContinuousLinearMap.toSpanSingleton ℝ b
  let D : (E × ℝ) →L[ℝ] (E × ℝ) :=
    (ContinuousLinearMap.fst ℝ E ℝ).prod (A.coprod B)
  let I : (E × ℝ) →L[ℝ] (E × ℝ) :=
    (ContinuousLinearMap.fst ℝ E ℝ).prod
      (b⁻¹ • ((ContinuousLinearMap.snd ℝ E ℝ) - A.comp (ContinuousLinearMap.fst ℝ E ℝ)))
  let G : E → E × ℝ := fun y => (y,τ y)
  let F : E × ℝ → E × ℝ := fun p => (p.1,f p)
  let H : E → E × ℝ := fun y => (y,f (x,t))
  have hG : ContinuousAt G x := continuousAt_id.prodMk hc
  have hGx : G x = (x,t) := by simp only [G, hτ]
  have hF : HasFDerivAt F D (G x) := by
    rw [hGx]
    exact hasFDerivAt_fst.prodMk hf
  have hH : HasFDerivAt H ((ContinuousLinearMap.id ℝ E).prod 0) x :=
    (hasFDerivAt_id x).prodMk (hasFDerivAt_const (f (x,t)) x)
  have hcomp : F ∘ G =ᶠ[𝓝 x] H := by
    filter_upwards [he] with y hy
    exact congrArg (fun r : ℝ => (y,r)) hy
  have hleft : Function.LeftInverse I D := by
    intro p
    apply Prod.ext
    · rfl
    · change b⁻¹ * ((A p.1 + B p.2) - A p.1) = p.2
      simp only [B, ContinuousLinearMap.toSpanSingleton_apply, smul_eq_mul]
      field_simp
      <;> ring
  have hGd := hF.of_comp_of_leftInverse hG hH hcomp hleft
  have ht := (hasFDerivAt_snd (p := G x)).comp x hGd
  have hd : (ContinuousLinearMap.snd ℝ E ℝ).comp
      (I.comp ((ContinuousLinearMap.id ℝ E).prod 0)) = (-b⁻¹) • A := by
    ext v
    change b⁻¹ * (0 - A v) = (-b⁻¹) * A v
    ring
  rw [hd] at ht
  exact ht

#print axioms hasFDerivAt_implicit_of_continuous
end
end FloquetBridge
