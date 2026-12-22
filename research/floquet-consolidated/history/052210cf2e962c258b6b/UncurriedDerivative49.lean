import Mathlib.Analysis.Calculus.FDeriv.Partial
import Mathlib.Analysis.Calculus.Deriv.Basic

/-! A pointwise spatial derivative and a continuous time derivative give a
joint derivative. The spatial derivative need not be continuous nearby. -/
namespace FloquetBridge
noncomputable section
open Set Filter Asymptotics
open scoped Topology

variable {E F : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
  [NormedAddCommGroup F] [NormedSpace ℝ F]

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
    apply isLittleO_sub_sub_fderiv (v := Prod.snd) (w := fun _ => t)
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
