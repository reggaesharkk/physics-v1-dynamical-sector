import Mathlib.Analysis.Calculus.MeanValue
import Mathlib.Analysis.Calculus.Deriv.Basic

/-! A pointwise spatial derivative and a continuous time derivative give a
joint derivative. The spatial derivative need not be continuous nearby. -/
namespace FloquetBridge
noncomputable section
open Set Filter Asymptotics
open scoped Topology Convex

variable {E F : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
  [NormedAddCommGroup F] [NormedSpace ℝ F]

/-! The following estimate is the real, unrestricted specialization of the
auxiliary lemma in mathlib's FDeriv/Partial.lean, by A Tucker, Apache 2.0. -/
private theorem littleO_sub_sub_fderiv {α : Type*} {u : ℝ} {v w : α → ℝ}
    {l : Filter α} (hv : Tendsto v l (𝓝 u)) (hw : Tendsto w l (𝓝 u))
    {f : α → ℝ → F} {f' : α → ℝ → ℝ →L[ℝ] F}
    (df' : ∀ᶠ p in l ×ˢ 𝓝 u, HasFDerivWithinAt (f p.1) (f' p.1 p.2) univ p.2)
    {φ : ℝ →L[ℝ] F} (cf' : Tendsto ↿f' (l ×ˢ 𝓝 u) (𝓝 φ)) :
    (fun χ => f χ (v χ) - f χ (w χ) - φ (v χ - w χ)) =o[l] (fun χ => v χ - w χ) := by
  rw [isLittleO_iff]
  intro ε hε
  replace df' : ∀ᶠ χ in l, ∀ z ∈ [w χ -[ℝ] v χ], HasFDerivWithinAt (f χ) (f' χ z) univ z :=
    df'.segment_of_prod_nhdsWithin hw hv (by simp)
  replace cf' : ∀ᶠ χ in l, ∀ z ∈ [w χ -[ℝ] v χ], ‖f' χ z - φ‖ < ε := by
    simp_rw [Metric.tendsto_nhds, dist_eq_norm_sub] at cf'
    exact (cf' ε hε).segment_of_prod_nhdsWithin hw hv (by simp)
  filter_upwards [df', cf'] with χ hd hc
  exact Convex.norm_image_sub_le_of_norm_hasFDerivWithin_le'
    (fun z hz => (hd z hz).mono (by simp)) (fun z hz => (hc z hz).le)
    (convex_segment ..) (left_mem_segment ..) (right_mem_segment ..)

theorem hasFDerivAt_uncurry_of_time {f V : E × ℝ → F} {x : E} {t : ℝ}
    {A : E →L[ℝ] F}
    (hx : HasFDerivAt (fun y => f (y,t)) A x)
    (ht : ∀ᶠ p in 𝓝 (x,t), HasDerivAt (fun s => f (p.1,s)) (V p) p.2)
    (hV : ContinuousAt V (x,t)) :
    HasFDerivAt f (A.coprod (ContinuousLinearMap.toSpanSingleton ℝ (V (x,t)))) (x,t) := by
  let B := ContinuousLinearMap.toSpanSingleton ℝ (V (x,t))
  have hm : Tendsto (fun p : (E × ℝ) × ℝ => (p.1.1,p.2))
      (𝓝 (x,t) ×ˢ 𝓝 t) (𝓝 (x,t)) :=
    ((continuous_fst.tendsto (x,t)).comp tendsto_fst).prodMk_nhds tendsto_snd
  have hV' : ContinuousAt (fun p => ContinuousLinearMap.toSpanSingleton ℝ (V p)) (x,t) :=
    (ContinuousLinearMap.toSpanSingletonCLE (𝕜 := ℝ) (E := F)).continuous.continuousAt.comp hV
  have htime : (fun p : E × ℝ => f p - f (p.1,t) - B (p.2-t)) =o[𝓝 (x,t)]
      (fun p : E × ℝ => p.2-t) := by
    apply littleO_sub_sub_fderiv (v := Prod.snd) (w := fun _ => t)
      (continuous_snd.tendsto (x,t)) tendsto_const_nhds
      (f := fun (p : E × ℝ) s => f (p.1,s))
      (f' := fun p s => ContinuousLinearMap.toSpanSingleton ℝ (V (p.1,s)))
    · filter_upwards [hm.eventually ht] with p hp
      exact hp.hasFDerivAt.hasFDerivWithinAt
    · exact hV'.tendsto.comp hm
  have hspace : (fun p : E × ℝ => f (p.1,t) - f (x,t) - A (p.1-x)) =o[𝓝 (x,t)]
      (fun p : E × ℝ => p.1-x) :=
    hx.isLittleO.comp_tendsto (continuous_fst.tendsto (x,t))
  have hspace' : (fun p : E × ℝ => f (p.1,t) - f (x,t) - A (p.1-x)) =o[𝓝 (x,t)]
      (fun p : E × ℝ => p - (x,t)) :=
    hspace.trans_isBigO (isBigO_of_le _ (fun p : E × ℝ => norm_fst_le (p - (x,t))))
  have htime' : (fun p : E × ℝ => f p - f (p.1,t) - B (p.2-t)) =o[𝓝 (x,t)]
      (fun p : E × ℝ => p - (x,t)) :=
    htime.trans_isBigO (isBigO_of_le _ (fun p : E × ℝ => norm_snd_le (p - (x,t))))
  apply HasFDerivAt.of_isLittleO
  have he : (fun p : E × ℝ => f p - f (x,t) - (A.coprod B) (p - (x,t))) =
      (fun p => f (p.1,t) - f (x,t) - A (p.1-x)) +
      (fun p => f p - f (p.1,t) - B (p.2-t)) := by
    funext p
    change f p - f (x,t) - (A (p.1-x) + B (p.2-t)) = _
    dsimp only [Pi.add_apply]
    abel
  change (fun p : E × ℝ => f p - f (x,t) - (A.coprod B) (p - (x,t))) =o[𝓝 (x,t)] _
  rw [he]
  exact hspace'.add htime'

#print axioms hasFDerivAt_uncurry_of_time
end
end FloquetBridge
