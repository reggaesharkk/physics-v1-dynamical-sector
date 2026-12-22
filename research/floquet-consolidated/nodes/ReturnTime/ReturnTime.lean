module
public import ReturnProjection
public import Mathlib.Analysis.Calculus.ImplicitContDiff

@[expose] public section


/-! A transverse section gives a differentiable local crossing time. -/
namespace FloquetBridge

noncomputable section
open Filter
open scoped Topology

theorem real_map_invertible (D : ℝ →L[ℝ] ℝ) (hd : D 1 ≠ 0) : D.IsInvertible := by
  have he (a : ℝ) : D a = a * D 1 := by
    calc
      D a = D (a • (1:ℝ)) := by simp
      _ = _ := by rw [map_smul]; rfl
  have hi : (D : ℝ →ₗ[ℝ] ℝ).ker = ⊥ := LinearMap.ker_eq_bot.mpr (by
    intro a b hab
    change D a = D b at hab
    rw [he a, he b] at hab
    exact mul_right_cancel₀ hd hab)
  have hs : (D : ℝ →ₗ[ℝ] ℝ).range = ⊤ := LinearMap.range_eq_top.mpr (by
    intro b
    exact ⟨b / D 1, by change D (b / D 1) = b; rw [he, div_mul_cancel₀ _ hd]⟩)
  exact ⟨ContinuousLinearEquiv.ofBijective D hi hs, ContinuousLinearEquiv.coe_ofBijective D hi hs⟩

theorem exists_local_return_time (g : SectionPlane × ℝ → ℝ) {x : SectionPlane} {t : ℝ}
    (hg : ContDiffAt ℝ 1 g (x,t)) (hv : fderiv ℝ g (x,t) (0,1) ≠ 0) :
    ∃ τ : SectionPlane → ℝ, τ x = t ∧ DifferentiableAt ℝ τ x ∧
      ∀ᶠ y in 𝓝 x, g (y, τ y) = g (x,t) := by
  have hi : (fderiv ℝ g (x,t) ∘L ContinuousLinearMap.inr ℝ SectionPlane ℝ).IsInvertible := by
    apply real_map_invertible
    exact hv
  let τ := hg.implicitFunction (by norm_num) hi
  exact ⟨τ, hg.implicitFunction_apply_self (by norm_num) hi,
    (hg.hasStrictFDerivAt_implicitFunction (by norm_num) hi).hasFDerivAt.differentiableAt,
    hg.eventually_apply_implicitFunction (by norm_num) hi⟩

theorem exists_section_return (H : (ℝ × SectionPlane) → State)
    {x : SectionPlane} {t : ℝ} {L : (ℝ × SectionPlane) →L[ℝ] State}
    {M : State →L[ℝ] State} {v : State}
    (hC : ContDiffAt ℝ 1 H (t,x)) (hH : HasFDerivAt H L (t,x))
    (ht : L (1,0) = v) (hz : ∀ w, L (0,w) = M (sectionLift w))
    (hv : v.2.1 ≠ 0) :
    ∃ τ : SectionPlane → ℝ, τ x = t ∧ DifferentiableAt ℝ τ x ∧
      (∀ᶠ y in 𝓝 x, sectionCoord (H (τ y,y)) = sectionCoord (H (t,x))) ∧
      HasFDerivAt (fun y => sectionRead (H (τ y,y)))
        ((alongProjection v).comp (M.comp sectionLift)) x := by
  let swap : (SectionPlane × ℝ) →L[ℝ] (ℝ × SectionPlane) :=
    (ContinuousLinearMap.snd ℝ SectionPlane ℝ).prod
      (ContinuousLinearMap.fst ℝ SectionPlane ℝ)
  let g : SectionPlane × ℝ → ℝ := fun z => sectionCoord (H (z.2,z.1))
  have hg : ContDiffAt ℝ 1 g (x,t) := by
    have hc' : ContDiffAt ℝ 1 H (swap (x,t)) := hC
    have := sectionCoord.contDiff.contDiffAt.comp (x,t) (hc'.comp (x,t) swap.contDiff.contDiffAt)
    exact this
  have hd : HasFDerivAt g (sectionCoord.comp (L.comp swap)) (x,t) := by
    have hH' : HasFDerivAt H L (swap (x,t)) := hH
    exact sectionCoord.hasFDerivAt.comp (x,t) (hH'.comp (f := ⇑swap) (x,t) swap.hasFDerivAt)
  have htrans : fderiv ℝ g (x,t) (0,1) ≠ 0 := by
    rw [hd.fderiv]
    change sectionCoord (L (1,0)) ≠ 0
    rw [ht]
    exact hv
  obtain ⟨τ, hτ, hdiff, hsec⟩ := exists_local_return_time g hg htrans
  have hs : ∀ᶠ y in 𝓝 x, sectionCoord (H (τ y,y)) = sectionCoord (H (t,x)) := hsec
  have hτ' : HasFDerivAt τ (fderiv ℝ τ x) x := hdiff.hasFDerivAt
  have hp := section_projection_derivative H τ (hτ ▸ hH) hτ' ht hz hv
    (s := sectionCoord (H (t,x))) (by simpa only [hτ] using hs)
  exact ⟨τ, hτ, hdiff, hs, hp⟩

#print axioms real_map_invertible
#print axioms exists_local_return_time
#print axioms exists_section_return
end
end FloquetBridge
end
