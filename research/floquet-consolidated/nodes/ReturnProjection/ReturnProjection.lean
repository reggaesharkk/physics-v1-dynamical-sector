module
public import ValidatedDerivativeChain
public import ReturnStability

@[expose] public section


/-! Derive the section return derivative from the space-time derivative and
    the local section constraint.  This does not assume a return derivative. -/
namespace FloquetBridge

noncomputable section
open Filter
open scoped Topology

abbrev SectionPlane := ℝ × ℝ

def sectionLift : SectionPlane →L[ℝ] State :=
  (ContinuousLinearMap.fst ℝ ℝ ℝ).prod
    ((0 : SectionPlane →L[ℝ] ℝ).prod (ContinuousLinearMap.snd ℝ ℝ ℝ))

def sectionRead : State →L[ℝ] SectionPlane :=
  (ContinuousLinearMap.fst ℝ ℝ (ℝ × ℝ)).prod
    ((ContinuousLinearMap.snd ℝ ℝ ℝ).comp (ContinuousLinearMap.snd ℝ ℝ (ℝ × ℝ)))

def sectionCoord : State →L[ℝ] ℝ :=
  (ContinuousLinearMap.fst ℝ ℝ ℝ).comp (ContinuousLinearMap.snd ℝ ℝ (ℝ × ℝ))

def alongProjection (v : State) : State →L[ℝ] SectionPlane :=
  ((ContinuousLinearMap.fst ℝ ℝ (ℝ × ℝ)) - (v.1/v.2.1) • sectionCoord).prod
    (((ContinuousLinearMap.snd ℝ ℝ ℝ).comp (ContinuousLinearMap.snd ℝ ℝ (ℝ × ℝ))) -
      (v.2.2/v.2.1) • sectionCoord)

theorem projection_cancel (v y : State) (t : ℝ) (hv : v.2.1 ≠ 0)
    (h : (y + t • v).2.1 = 0) : sectionRead (y + t • v) = alongProjection v y := by
  change y.2.1 + t*v.2.1 = 0 at h
  apply Prod.ext
  · change y.1 + t*v.1 = y.1 - (v.1/v.2.1)*y.2.1
    field_simp [hv]
    linear_combination v.1 * h
  · change y.2.2 + t*v.2.2 = y.2.2 - (v.2.2/v.2.1)*y.2.1
    field_simp [hv]
    linear_combination v.2.2 * h

theorem section_projection_derivative
    (H : (ℝ × SectionPlane) → State) (τ : SectionPlane → ℝ)
    {x : SectionPlane} {L : (ℝ × SectionPlane) →L[ℝ] State}
    {q : SectionPlane →L[ℝ] ℝ} {M : State →L[ℝ] State} {v : State} {s : ℝ}
    (hH : HasFDerivAt H L (τ x, x)) (hτ : HasFDerivAt τ q x)
    (ht : L (1, 0) = v) (hz : ∀ w, L (0, w) = M (sectionLift w))
    (hv : v.2.1 ≠ 0)
    (hs : ∀ᶠ y in 𝓝 x, sectionCoord (H (τ y, y)) = s) :
    HasFDerivAt (fun y => sectionRead (H (τ y, y)))
      ((alongProjection v).comp (M.comp sectionLift)) x := by
  have hpair : HasFDerivAt (fun y => (τ y, y))
      (q.prod (ContinuousLinearMap.id ℝ SectionPlane)) x :=
    hτ.prodMk (hasFDerivAt_id x)
  have hp : HasFDerivAt (fun y => H (τ y, y))
      (L.comp (q.prod (ContinuousLinearMap.id ℝ SectionPlane))) x :=
    hH.comp (f := fun y => (τ y, y)) x hpair
  have hcoord : sectionCoord.comp (L.comp (q.prod (ContinuousLinearMap.id ℝ SectionPlane))) = 0 :=
    (sectionCoord.hasFDerivAt.comp x hp).unique
      ((hasFDerivAt_const s x).congr_of_eventuallyEq hs)
  have hmap : sectionRead.comp (L.comp (q.prod (ContinuousLinearMap.id ℝ SectionPlane))) =
      (alongProjection v).comp (M.comp sectionLift) := by
    apply ContinuousLinearMap.ext
    intro w
    have he : L (q w, w) = M (sectionLift w) + (q w) • v := by
      have he' : (q w, w) = (0, w) + (q w) • ((1:ℝ), (0:SectionPlane)) := by
        ext <;> simp
      rw [he', map_add, map_smul, hz, ht]
    have hc : sectionCoord (L (q w, w)) = 0 := by
      simpa using DFunLike.congr_fun hcoord w
    rw [he] at hc
    change sectionRead (L (q w, w)) = alongProjection v (M (sectionLift w))
    rw [he]
    exact projection_cancel v (M (sectionLift w)) (q w) hv hc
  have hr := sectionRead.hasFDerivAt.comp x hp
  rw [hmap] at hr
  exact hr

#print axioms projection_cancel
#print axioms section_projection_derivative
end
end FloquetBridge
end
