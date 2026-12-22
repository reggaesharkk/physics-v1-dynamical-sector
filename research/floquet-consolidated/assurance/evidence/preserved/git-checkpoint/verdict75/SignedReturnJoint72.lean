module
public import SignedCapDerivative
public import SectionClosure
public import Mathlib.Analysis.Calculus.MeanValue
public import Mathlib.Analysis.Calculus.Deriv.Basic
public import Mathlib.Analysis.Calculus.FDeriv.OfCompLeft
public import Mathlib.Analysis.Calculus.FDeriv.Prod

@[expose] public section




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

/-! The actual crossing time varies differentiably along a differentiable endpoint map. -/
namespace FloquetReturnData
open FloquetBridge FloquetV45 Set Filter
open scoped Topology
noncomputable section

private theorem crossing_residual_bound {y : State} (hy : StateRel endBox y)
    {t : ℝ} (ht : t ∈ Ioo (-capD) capD) :
    |crossingTime y - t| ≤ 4 * |sectionCoord (signedCap y t) - 1| := by
  obtain ⟨_, hT, hd⟩ := signedCap_spec hy
  let f := fun s => (signedCap y s).2.1
  let f' := fun s => (stateField wall (signedCap y s)).2.1
  have hf : ∀ s ∈ Icc (-capD) capD, HasDerivAt f (f' s) s := by
    intro s hs
    simpa [f, f'] using (hd s hs).hasFDerivAt.snd.fst.hasDerivAt
  have hg {a b : ℝ} (ha : a ∈ Icc (-capD) capD) (hb : b ∈ Icc (-capD) capD)
      (hab : a ≤ b) : (b-a)/4 ≤ f b - f a :=
    speed_growth f f' hab (fun s hs => hf s ⟨ha.1.trans hs.1, hs.2.trans hb.2⟩)
      (fun s _ => cap_speed (hT s))
  have hτ := crossingTime_spec hy
  have hτ' : crossingTime y ∈ Icc (-capD) capD := ⟨hτ.1.1.le, hτ.1.2.le⟩
  have ht' : t ∈ Icc (-capD) capD := ⟨ht.1.le, ht.2.le⟩
  have he : f (crossingTime y) = 1 := hτ.2
  change |crossingTime y - t| ≤ 4 * |f t - 1|
  rcases le_total t (crossingTime y) with h | h
  · rw [abs_of_nonneg (sub_nonneg.mpr h)]
    have hh := hg ht' hτ' h
    rw [he] at hh
    linarith [neg_le_abs (f t - 1)]
  · rw [abs_of_nonpos (sub_nonpos.mpr h)]
    have hh := hg hτ' ht' h
    rw [he] at hh
    linarith [le_abs_self (f t - 1)]

theorem crossingTime_hasFDerivAt (P : State → State) {u : SectionPlane}
    {M : State →L[ℝ] State} (hP : HasFDerivAt P M (sectionEmbed u))
    (hy : StateRel endBox (P (sectionEmbed u)))
    (hbox : ∀ᶠ v in 𝓝 u, StateRel endBox (P (sectionEmbed v))) :
    DifferentiableAt ℝ (fun v => crossingTime (P (sectionEmbed v))) u := by
  have hemb : HasFDerivAt sectionEmbed sectionLift u := by
    have he : sectionEmbed = fun v => sectionLift v + (0, 1, 0) := by
      funext v
      change (v.1, 1, v.2) = (v.1 + 0, 0 + 1, v.2 + 0)
      simp
    rw [he]
    exact sectionLift.hasFDerivAt.add_const _
  let Q := fun v : SectionPlane => P (sectionEmbed v)
  let τ := fun v : SectionPlane => crossingTime (Q v)
  let t := τ u
  have hQ : HasFDerivAt Q (M.comp sectionLift) u := hP.comp u hemb
  have ht : t ∈ Ioo (-capD) capD := (crossingTime_spec hy).1
  have hs : sectionCoord (signedCap (Q u) t) = 1 := (crossingTime_spec hy).2
  let r := fun v => sectionCoord (signedCap (Q v) t) - 1
  have hr : ContinuousAt r u := by
    have hp : ContinuousAt (fun v => (Q v,t)) u := hQ.continuousAt.prodMk continuousAt_const
    exact (sectionCoord.continuous.continuousAt.comp
      ((signedCap_joint_continuousAt hy ht).comp (f := fun v : SectionPlane => (Q v,t)) hp)).sub continuousAt_const
  have hc : ContinuousAt τ u := by
    rw [Metric.continuousAt_iff]
    intro ε hε
    obtain ⟨δ₁, hδ₁, h₁⟩ := Metric.continuousAt_iff.mp hr (ε/4) (by linarith)
    obtain ⟨δ₂, hδ₂, h₂⟩ := Metric.mem_nhds_iff.mp hbox
    refine ⟨min δ₁ δ₂, lt_min hδ₁ hδ₂, ?_⟩
    intro v hv
    have hb := h₂ (Metric.mem_ball.mpr (hv.trans_le (min_le_right _ _)))
    have hh := crossing_residual_bound hb ht
    have hh' : |sectionCoord (signedCap (Q v) t) - 1| < ε/4 := by
      have h0 : r u = 0 := sub_eq_zero.mpr hs
      simpa only [Real.dist_eq, h0, sub_zero] using h₁ (hv.trans_le (min_le_left _ _))
    change dist (crossingTime (Q v)) (crossingTime (Q u)) < ε
    rw [Real.dist_eq]
    exact lt_of_le_of_lt hh (by linarith)
  obtain ⟨N, hN, _⟩ := signedCap_joint_hasFDerivAt hy ht
  let b := sectionCoord (stateField wall (signedCap (Q u) t))
  let A := (sectionCoord.comp (stateMatrix N)).comp (M.comp sectionLift)
  let f := fun p : SectionPlane × ℝ => sectionCoord (signedCap (Q p.1) p.2)
  have hp : HasFDerivAt (fun p : SectionPlane × ℝ => (Q p.1,p.2))
      (((M.comp sectionLift).comp (ContinuousLinearMap.fst ℝ SectionPlane ℝ)).prod
        (ContinuousLinearMap.snd ℝ SectionPlane ℝ)) (u,t) :=
    by
      have hfst : HasFDerivAt (fun p : SectionPlane × ℝ => p.1)
          (ContinuousLinearMap.fst ℝ SectionPlane ℝ) (u,t) := hasFDerivAt_fst
      have hsnd : HasFDerivAt (fun p : SectionPlane × ℝ => p.2)
          (ContinuousLinearMap.snd ℝ SectionPlane ℝ) (u,t) := hasFDerivAt_snd
      exact (hQ.comp (u,t) hfst).prodMk hsnd
  have hf0 := sectionCoord.hasFDerivAt.comp (u,t) (hN.comp (u,t) hp)
  have hf : HasFDerivAt f (A.coprod (ContinuousLinearMap.toSpanSingleton ℝ b)) (u,t) := by
    have he : sectionCoord.comp
        (((stateMatrix N).coprod (ContinuousLinearMap.toSpanSingleton ℝ
          (stateField wall (signedCap (P (sectionEmbed u)) t)))).comp
            (((M.comp sectionLift).comp (ContinuousLinearMap.fst ℝ SectionPlane ℝ)).prod
              (ContinuousLinearMap.snd ℝ SectionPlane ℝ))) =
        A.coprod (ContinuousLinearMap.toSpanSingleton ℝ b) := by
      apply ContinuousLinearMap.ext
      intro p
      change sectionCoord (stateMatrix N (M (sectionLift p.1)) +
        p.2 • stateField wall (signedCap (Q u) t)) = A p.1 + p.2 • b
      simp only [map_add, map_smul, A, b, ContinuousLinearMap.comp_apply]
    rw [he] at hf0
    exact hf0
  have hb : b ≠ 0 := by
    have hh := cap_speed ((signedCap_spec hy).2.1 t)
    change (stateField wall (signedCap (Q u) t)).2.1 ≠ 0
    linarith
  have he : ∀ᶠ v in 𝓝 u, f (v,τ v) = f (u,t) := by
    filter_upwards [hbox] with v hv
    exact (crossingTime_spec hv).2.trans hs.symm
  exact (hasFDerivAt_implicit_of_continuous rfl hc hf hb he).differentiableAt

#print axioms crossingTime_hasFDerivAt
end
end FloquetReturnData

/-! Differentiate the actual section return using the certified cap and crossing. -/
namespace FloquetBridge
open FloquetReturnData FloquetV45 Set Filter
open scoped Topology
noncomputable section

theorem returnOnSection_certified_joint (P : State → State) {u : SectionPlane}
    {M : State →L[ℝ] State} (hP : HasFDerivAt P M (sectionEmbed u))
    (hy : StateRel endBox (P (sectionEmbed u)))
    (hbox : ∀ᶠ v in 𝓝 u, StateRel endBox (P (sectionEmbed v))) :
    ∃ A : RMat3, MatRel (remainderMatrix capE) (matrixList A) ∧
      HasFDerivAt (returnOnSection P)
        ((alongProjection (stateField wall
          (signedCap (P (sectionEmbed u)) (crossingTime (P (sectionEmbed u)))))).comp
          (((stateMatrix A).comp M).comp sectionLift)) u := by
  let τ := fun v : SectionPlane => crossingTime (P (sectionEmbed v))
  let t := τ u
  have ht : t ∈ Ioo (-capD) capD := (crossingTime_spec hy).1
  have hv : (stateField wall (signedCap (P (sectionEmbed u)) t)).2.1 ≠ 0 := by
    have hh := cap_speed ((signedCap_spec hy).2.1 t)
    linarith
  obtain ⟨N, hN, hR⟩ := signedCap_joint_hasFDerivAt hy ht
  have hτ : HasFDerivAt τ (fderiv ℝ τ u) u :=
    (crossingTime_hasFDerivAt P hP hy hbox).hasFDerivAt
  have hemb : HasFDerivAt (fun v => P (sectionEmbed v)) (M.comp sectionLift) u := by
    have he : sectionEmbed = fun v => sectionLift v + (0, 1, 0) := by
      funext v
      change (v.1, 1, v.2) = (v.1 + 0, 0 + 1, v.2 + 0)
      simp
    have hd : HasFDerivAt sectionEmbed sectionLift u := by
      rw [he]
      exact sectionLift.hasFDerivAt.add_const _
    exact hP.comp u hd
  let H : ℝ × SectionPlane → State := fun p => signedCap (P (sectionEmbed p.2)) p.1
  let V := stateField wall (signedCap (P (sectionEmbed u)) t)
  let K := (stateMatrix N).coprod (ContinuousLinearMap.toSpanSingleton ℝ V)
  let D : (ℝ × SectionPlane) →L[ℝ] (State × ℝ) :=
    ((M.comp sectionLift).comp (ContinuousLinearMap.snd ℝ ℝ SectionPlane)).prod
      (ContinuousLinearMap.fst ℝ ℝ SectionPlane)
  let L := K.comp D
  have hsnd : HasFDerivAt (fun p : ℝ × SectionPlane => p.2)
      (ContinuousLinearMap.snd ℝ ℝ SectionPlane) (t,u) := hasFDerivAt_snd
  have hfst : HasFDerivAt (fun p : ℝ × SectionPlane => p.1)
      (ContinuousLinearMap.fst ℝ ℝ SectionPlane) (t,u) := hasFDerivAt_fst
  have hp' : HasFDerivAt (fun p : ℝ × SectionPlane => P (sectionEmbed p.2))
      ((M.comp sectionLift).comp (ContinuousLinearMap.snd ℝ ℝ SectionPlane)) (t,u) :=
    hemb.comp (f := fun p : ℝ × SectionPlane => p.2) (t,u) hsnd
  have hp : HasFDerivAt (fun p : ℝ × SectionPlane => (P (sectionEmbed p.2),p.1)) D (t,u) :=
    hp'.prodMk hfst
  have hH : HasFDerivAt H L (τ u,u) :=
    hN.comp (f := fun p : ℝ × SectionPlane => (P (sectionEmbed p.2),p.1)) (t,u) hp
  have hLt : L (1,0) = V := by
    change stateMatrix N (M (sectionLift 0)) + (1:ℝ) • V = V
    simp
  have hLz : ∀ w, L (0,w) = ((stateMatrix N).comp M) (sectionLift w) := by
    intro w
    change stateMatrix N (M (sectionLift w)) + (0:ℝ) • V = _
    simp
  have hsec : ∀ᶠ v in 𝓝 u, sectionCoord (H (τ v,v)) = 1 := by
    filter_upwards [hbox] with v hv'
    exact (crossingTime_spec hv').2
  have hd := section_projection_derivative H τ hH hτ hLt hLz hv hsec
  exact ⟨N, hR, hd⟩

#print axioms returnOnSection_certified_joint
end
end FloquetBridge
end
