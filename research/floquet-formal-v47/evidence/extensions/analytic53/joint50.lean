import SignedCapDerivative
import Mathlib.Analysis.Calculus.MeanValue
import Mathlib.Analysis.Calculus.Deriv.Basic
import Mathlib.Analysis.Calculus.FDeriv.OfCompLeft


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
    df'.segment_of_prod_nhds hw hv
  replace cf' : ∀ᶠ χ in l, ∀ z ∈ [w χ -[ℝ] v χ], ‖f' χ z - φ‖ < ε := by
    simp_rw [Metric.tendsto_nhds, dist_eq_norm_sub] at cf'
    exact (cf' ε hε).segment_of_prod_nhds hw hv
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


/-! Joint continuity of the canonical signed cap at interior times. -/
namespace FloquetReturnData
open FloquetBridge FloquetV45 Set Filter
open scoped Topology
noncomputable section

private theorem cap_fixed_time_continuous {x : State} (hx : StateRel endBox x)
    {t : ℝ} (ht : t ∈ Ioo (-capD) capD) :
    ContinuousAt (fun y => signedCap y t) x := by
  by_cases h : 0 ≤ t
  · obtain ⟨M, hM, _⟩ := signed_cap_spatial_derivative hx (σ := 1) (t := t)
      (Or.inl rfl) h ht.2
    simpa only [one_mul] using hM.continuousAt
  · have hn : 0 ≤ -t := by linarith
    obtain ⟨M, hM, _⟩ := signed_cap_spatial_derivative hx (σ := -1) (t := -t)
      (Or.inr rfl) hn (by linarith [ht.1])
    have he : (-1 : ℝ) * (-t) = t := by ring
    rw [he] at hM
    exact hM.continuousAt

theorem signedCap_joint_continuousAt {x : State} (hx : StateRel endBox x)
    {t : ℝ} (ht : t ∈ Ioo (-capD) capD) :
    ContinuousAt (fun p : State × ℝ => signedCap p.1 p.2) (x,t) := by
  have hc := (stateBox_compact capTube).exists_bound_of_continuousOn
    (stateField_contDiff wall : ContDiff ℝ 1 _).continuous.continuousOn
  obtain ⟨C₀, hC₀⟩ := hc
  let C := max 0 C₀
  have hC : 0 ≤ C := le_max_left _ _
  have hCb (z : State) (hz : z ∈ stateBox capTube) : ‖stateField wall z‖ ≤ C :=
    (hC₀ z hz).trans (le_max_right _ _)
  have htime (y : State) (hy : StateRel (FloquetTube.inflate endBox) y)
      (s : ℝ) (hs : s ∈ Icc (-capD) capD) :
      ‖signedCap y s - signedCap y t‖ ≤ C * ‖s - t‖ := by
    have hh := signedCap_inflated_spec hy
    exact (convex_Icc (-capD) capD).norm_image_sub_le_of_norm_hasDerivWithin_le
      (fun u hu => (hh.2.2 u hu).hasDerivWithinAt)
      (fun u _ => hCb _ (hh.2.1 u)) ⟨ht.1.le, ht.2.le⟩ hs
  rw [Metric.continuousAt_iff]
  intro ε hε
  obtain ⟨δ₁, hδ₁, h₁⟩ := Metric.continuousAt_iff.mp
    (cap_fixed_time_continuous hx ht) (ε/2) (by linarith)
  obtain ⟨δ₂, hδ₂, h₂⟩ := Metric.mem_nhds_iff.mp (stateRel_inflate_nhds hx)
  let δ := min δ₁ (min δ₂ (min (capD-t) (min (t+capD) (ε/(2*(C+1))))))
  have hδ : 0 < δ := by
    dsimp only [δ]
    exact lt_min hδ₁ (lt_min hδ₂ (lt_min (by linarith [ht.2])
      (lt_min (by linarith [ht.1]) (by positivity))))
  refine ⟨δ, hδ, ?_⟩
  intro p hp
  have hp' : max (dist p.1 x) (dist p.2 t) < δ := by
    simpa only [Prod.dist_eq] using hp
  have hp₁ : dist p.1 x < δ := lt_of_le_of_lt (le_max_left _ _) hp'
  have hp₂ : dist p.2 t < δ := lt_of_le_of_lt (le_max_right _ _) hp'
  have hd₁ : dist p.1 x < δ₁ := hp₁.trans_le (min_le_left _ _)
  have hd₂ : dist p.1 x < δ₂ := hp₁.trans_le ((min_le_right _ _).trans (min_le_left _ _))
  have hd₃ : dist p.2 t < min (capD-t) (min (t+capD) (ε/(2*(C+1)))) :=
    hp₂.trans_le ((min_le_right _ _).trans (min_le_right _ _))
  have hs : p.2 ∈ Icc (-capD) capD := by
    have hh := abs_lt.mp (show |p.2 - t| < capD-t by
      simpa only [Real.dist_eq] using hd₃.trans_le (min_le_left _ _))
    have hh' := abs_lt.mp (show |p.2 - t| < t+capD by
      simpa only [Real.dist_eq] using hd₃.trans_le ((min_le_right _ _).trans (min_le_left _ _)))
    exact ⟨by linarith [hh'.1], by linarith [hh.2]⟩
  have hsmall : dist p.2 t < ε/(2*(C+1)) :=
    hd₃.trans_le ((min_le_right _ _).trans (min_le_right _ _))
  have hsmall' : C * dist p.2 t < ε/2 := by
    have hh := (lt_div_iff₀ (by positivity : 0 < 2*(C+1))).mp hsmall
    nlinarith [dist_nonneg (x := p.2) (y := t)]
  have hy := h₂ (Metric.mem_ball.mpr hd₂)
  have htime' : dist (signedCap p.1 p.2) (signedCap p.1 t) ≤ C * dist p.2 t := by
    simpa only [dist_eq_norm] using htime p.1 hy p.2 hs
  have hsp := h₁ hd₁
  exact lt_of_le_of_lt (dist_triangle _ (signedCap p.1 t) _)
    (by linarith)

#print axioms signedCap_joint_continuousAt
end
end FloquetReturnData

/-! The cap has a joint state and time derivative at every certified interior
point. The spatial derivative is the same matrix enclosed by the certificate. -/
namespace FloquetReturnData
open FloquetBridge FloquetV45 Set Filter
open scoped Topology
noncomputable section

theorem signedCap_joint_hasFDerivAt {x : State} (hx : StateRel endBox x)
    {t : ℝ} (ht : t ∈ Ioo (-capD) capD) :
    ∃ M : RMat3, HasFDerivAt (fun p : State × ℝ => signedCap p.1 p.2)
        ((stateMatrix M).coprod (ContinuousLinearMap.toSpanSingleton ℝ
          (stateField wall (signedCap x t)))) (x,t) ∧
      MatRel (remainderMatrix capE) (matrixList M) := by
  have hs : ∃ M : RMat3, HasFDerivAt (fun z => signedCap z t) (stateMatrix M) x ∧
      MatRel (remainderMatrix capE) (matrixList M) := by
    by_cases h : 0 ≤ t
    · obtain ⟨M, hM, hR, _⟩ := signed_cap_spatial_derivative hx (σ := 1) (t := t)
        (Or.inl rfl) h ht.2
      exact ⟨M, by simpa only [one_mul] using hM, hR⟩
    · have hn : 0 ≤ -t := by linarith
      obtain ⟨M, hM, hR, _⟩ := signed_cap_spatial_derivative hx (σ := -1) (t := -t)
        (Or.inr rfl) hn (by linarith [ht.1])
      have he : (-1 : ℝ) * (-t) = t := by ring
      rw [he] at hM
      exact ⟨M, hM, hR⟩
  obtain ⟨M, hM, hR⟩ := hs
  have hd : ∀ᶠ p in 𝓝 (x,t), HasDerivAt (fun s => signedCap p.1 s)
      (stateField wall (signedCap p.1 p.2)) p.2 := by
    have hx' := (continuous_fst.tendsto (x,t)).eventually (stateRel_inflate_nhds hx)
    have ht' := (continuous_snd.tendsto (x,t)).eventually (isOpen_Ioo.mem_nhds ht)
    filter_upwards [hx', ht'] with p hp hp'
    exact (signedCap_inflated_spec hp).2.2 p.2 ⟨hp'.1.le, hp'.2.le⟩
  have hv : ContinuousAt (fun p : State × ℝ => stateField wall (signedCap p.1 p.2)) (x,t) :=
    (stateField_contDiff wall : ContDiff ℝ 1 _).continuous.continuousAt.comp
      (signedCap_joint_continuousAt hx ht)
  exact ⟨M, hasFDerivAt_uncurry_of_time hM hd hv, hR⟩

#print axioms signedCap_joint_hasFDerivAt
end
end FloquetReturnData
