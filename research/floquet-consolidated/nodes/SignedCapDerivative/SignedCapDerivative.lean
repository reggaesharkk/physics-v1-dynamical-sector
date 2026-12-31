module
public import SignedReturn
public import SmoothSensitivity

@[expose] public section


/-! Spatial derivatives of the centered cap for either direction of time. -/
namespace FloquetBridge
noncomputable section
open Set
open scoped BigOperators Topology

theorem stateMatrix_smul (c : ℝ) (M : RMat3) : stateMatrix (c • M) = c • stateMatrix M := by
  apply ContinuousLinearMap.ext
  intro v
  change vecState (jacMap (c • M) (stateVec v)) = c • vecState (jacMap M (stateVec v))
  change vecState ((jacMapLinear (c • M)) (stateVec v)) = _
  rw [map_smul]
  simp only [ContinuousLinearMap.smul_apply, map_smul]
  rfl

end
end FloquetBridge

namespace FloquetReturnData
open FloquetBridge FloquetV45 Set
noncomputable section
open scoped BigOperators Topology

private theorem cap_interval_abs {I : FloquetV45.Iv} {x : ℝ} {m : ℤ}
    (hx : Contains S I x) (hl : -m*S ≤ I.1) (hu : I.2 ≤ m*S) : |x| ≤ (m:ℝ) := by
  have hs : (0:ℝ) < (S:ℝ) := by exact_mod_cast (show (0:ℤ) < S by decide)
  have hl' : -(m:ℝ)*(S:ℝ) ≤ (I.1:ℝ) := by exact_mod_cast hl
  have hu' : (I.2:ℝ) ≤ (m:ℝ)*(S:ℝ) := by exact_mod_cast hu
  apply abs_le.mpr
  constructor <;> nlinarith only [hl', hu', hx.1, hx.2, hs]

private theorem cap_jac_bound (z : State) (hz : z ∈ stateBox capTube) :
    ‖jacMap (jac3 wall z.1 z.2.1 z.2.2)‖ ≤ 1000 := by
  have h := stateRel_of_box hz
  exact jacobian_coarse_bound _ _ _ _ wall_abs_le_one
    (cap_interval_abs h.1 (by decide : -(2:ℤ)*S ≤ (atV capTube 0).1)
      (by decide : (atV capTube 0).2 ≤ 2*S))
    (cap_interval_abs h.2.1 (by decide : -(2:ℤ)*S ≤ (atV capTube 1).1)
      (by decide : (atV capTube 1).2 ≤ 2*S))
    (cap_interval_abs h.2.2 (by decide : -(6:ℤ)*S ≤ (atV capTube 2).1)
      (by decide : (atV capTube 2).2 ≤ 6*S))

private theorem cap_exp_at {t : ℝ} (ht : 0 ≤ t) (ht' : t ≤ capD) :
    Contains S capE (Real.exp (1000*t)) := by
  have hs : (0:ℝ) < (S:ℝ) := by exact_mod_cast (show (0:ℤ) < S by decide)
  have hlo : (1:ℝ) ≤ Real.exp (1000*t) := Real.one_le_exp_iff.mpr (by positivity)
  have hhi : Real.exp (1000*t) ≤ Real.exp (1/10000) := by
    apply Real.exp_le_exp.mpr
    dsimp [capD] at ht'
    linarith
  have he := (exp_enclosure (x := (1:ℝ)/10000) (by norm_num) (by norm_num)
    (n := 2) (by norm_num)).2
  have he' : Real.exp (1/10000) ≤ (1001:ℝ)/1000 := by
    norm_num [expPartial, Finset.sum_range_succ] at he ⊢
    linarith
  have hu : (S:ℝ) ≤ 1000 * ((((S+999)/1000):ℤ):ℝ) := by
    exact_mod_cast (show S ≤ 1000*((S+999)/1000) by decide)
  change (S:ℝ) ≤ Real.exp (1000*t)*(S:ℝ) ∧
    Real.exp (1000*t)*(S:ℝ) ≤ ((S+(S+999)/1000:ℤ):ℝ)
  push_cast
  constructor <;> nlinarith only [mul_nonneg (sub_nonneg.mpr hlo) hs.le,
    mul_le_mul_of_nonneg_right (hhi.trans he') hs.le, hu]

theorem signed_cap_spatial_derivative {x : State} (hx : StateRel endBox x)
    {σ t : ℝ} (hσ : σ = 1 ∨ σ = -1) (ht : 0 ≤ t) (ht' : t < capD) :
    ∃ M : RMat3, HasFDerivAt (fun y => signedCap y (σ*t)) (stateMatrix M) x ∧
      MatRel (remainderMatrix capE) (matrixList M) ∧
      stateMatrix M (stateField wall x) = stateField wall (signedCap x (σ*t)) := by
  have hnorm : |σ| = 1 := by rcases hσ with rfl | rfl <;> norm_num
  have hs : ∀ u ∈ Ioo (-capD) capD, σ*u ∈ Ioo (-capD) capD := by
    intro u hu
    rcases hσ with rfl | rfl <;> constructor <;> linarith [hu.1, hu.2]
  have h0 : ∀ u ∈ Icc (0:ℝ) t, σ*u ∈ Icc (-capD) capD := by
    intro u hu
    rcases hσ with rfl | rfl <;> constructor <;> linarith [hu.1, hu.2, cap_pos]
  let φ : State → ℝ → State := fun y u => signedCap y (σ*u)
  let V : State → State := fun z => σ • stateField wall z
  have hV : ContDiff ℝ 2 V := by
    change ContDiff ℝ 2 (fun z : State => σ • stateField wall z)
    exact (stateField_contDiff wall : ContDiff ℝ 2 _).const_smul σ
  have hVd (z : State) : HasFDerivAt V
      (σ • stateMatrix (jac3 wall z.1 z.2.1 z.2.2)) z := by
    have hf := ((stateField_contDiff wall : ContDiff ℝ 1 (stateField wall)).differentiable
      (by norm_num) z).hasFDerivAt
    rw [stateField_fderiv] at hf
    exact hf.const_smul σ
  have hφ (y : State) (hy : StateRel (FloquetTube.inflate endBox) y) :
      φ y 0 = y ∧ ∀ u ∈ Icc 0 t,
        φ y u ∈ stateBox capTube ∧ HasDerivAt (φ y) (V (φ y u)) u := by
    obtain ⟨hy0, hyT, hyd⟩ := signedCap_inflated_spec hy
    refine ⟨by simpa [φ] using hy0, ?_⟩
    intro u hu
    have hd := (hyd (σ*u) (h0 u hu)).scomp u
      (show HasDerivAt (fun v : ℝ => σ*v) σ u by
        simpa using (hasDerivAt_id u).const_mul σ)
    exact ⟨hyT _, by simpa only [φ, V, Function.comp_def] using hd⟩
  have hx' := (stateRel_inflate_nhds hx).self_of_nhds
  have hxφ := hφ x hx'
  have hyφ : ∀ᶠ y in 𝓝 x, φ y 0 = y ∧ ∀ u ∈ Icc 0 t,
      φ y u ∈ stateBox capTube ∧ HasDerivAt (φ y) (V (φ y u)) u :=
    (stateRel_inflate_nhds hx).mono fun y hy => hφ y hy
  let J : ℝ → RMat3 := fun u => σ • jac3 wall (φ x u).1 (φ x u).2.1 (φ x u).2.2
  have hc : ContDiffOn ℝ 1 (fun u => signedCap x u) (Ioo (-capD) capD) :=
    flow_contDiffOn isOpen_Ioo (fun u hu => (signedCap_spec hx).2.2 u ⟨hu.1.le, hu.2.le⟩) 1
  have hj := jac3_contDiffOn wall _ _ _ 1 hc.fst hc.snd.fst hc.snd.snd
  have hj' : ContinuousOn (fun u => jac3 wall (signedCap x u).1
      (signedCap x u).2.1 (signedCap x u).2.2) (Ioo (-capD) capD) :=
    continuousOn_pi.mpr fun i => continuousOn_pi.mpr fun j => (hj i j).continuousOn
  have hjc : ContinuousOn J (Ioo (-capD) capD) := by
    have hconst : ContinuousOn (fun _ : ℝ => σ) (Ioo (-capD) capD) := continuousOn_const
    exact hconst.smul (hj'.comp (continuous_const.mul continuous_id).continuousOn hs)
  have hC : ContinuousOn (fun u => jacMap (J u)) (Ioo (-capD) capD) :=
    jacMapLinear.continuous_of_finiteDimensional.comp_continuousOn hjc
  let b := (t+capD)/2
  have hb : 0 < b := by dsimp [b]; linarith [cap_pos]
  have hb' : b < capD := by dsimp [b]; linarith
  have htb : t ≤ b := by dsimp [b]; linarith
  have hsub : Icc (0:ℝ) b ⊆ Ioo (-capD) capD := by
    intro u hu
    exact ⟨by linarith [hu.1, cap_pos], hu.2.trans_lt hb'⟩
  have hJ : ∀ u ∈ Icc (0:ℝ) b, ‖jacMap (J u)‖ ≤ 1000 := by
    intro u hu
    have he : jacMap (J u) = σ • jacMap (jac3 wall (φ x u).1 (φ x u).2.1 (φ x u).2.2) :=
      map_smul jacMapLinear σ _
    rw [he, norm_smul, Real.norm_eq_abs, hnorm, one_mul]
    exact cap_jac_bound _ ((signedCap_spec hx).2.1 _)
  obtain ⟨δ, hδ, hδsub, A, hA0, hA⟩ := fundamental_small_on J isOpen_Ioo hb hsub
    (by norm_num : (0:ℝ) ≤ 1000) hC hJ (by
      have : 2*(1000:ℝ)*(b-0) < 1 := by dsimp [capD] at hb'; linarith
      exact this)
  have hA' : ∀ i j u, u ∈ Icc (0:ℝ) t → HasDerivAt (A i j)
      (∑ l, J u i l * A l j u) u := by
    intro i j u hu
    apply hA i j u
    exact ⟨by linarith [hu.1], by linarith [hu.2]⟩
  have hscale : ((1000*S:ℤ):ℝ)/(S:ℝ) = 1000 := by
    have hs' : (S:ℝ) ≠ 0 := by exact_mod_cast (show S ≠ 0 by decide)
    push_cast
    field_simp
  have hM := remainderMatrix_sound A J (1000*S) capE (by decide) hA' hA0
    (fun u hu => by
      rw [hscale]
      apply hJ u
      exact ⟨hu.1, hu.2.trans htb⟩)
    (by simpa only [hscale, sub_zero] using cap_exp_at ht ht'.le)
    (fun _ _ => t) (fun _ _ => ⟨ht, le_rfl⟩)
  have hB0 := stateMatrix_identity A hA0
  have hB : ∀ u ∈ Icc (0:ℝ) t, ∀ v : State,
      HasDerivAt (fun w => stateMatrix (fun i j => A i j w) v)
        ((fderiv ℝ V (φ x u)) (stateMatrix (fun i j => A i j u) v)) u := by
    intro u hu v
    rw [(hVd (φ x u)).fderiv]
    have he : stateMatrix (J u) = σ • stateMatrix
        (jac3 wall (φ x u).1 (φ x u).2.1 (φ x u).2.2) := stateMatrix_smul σ _
    rw [← he]
    exact stateMatrix_variation_deriv A J hA' hu v
  have hd := smooth_flow_endpoint_hasFDerivAt V φ (fun u => stateMatrix (fun i j => A i j u))
    ht (stateBox_convex capTube) (stateBox_compact capTube) hV hxφ.1 hxφ.2 hyφ hB0 hB
  have hv (u : ℝ) (hu : u ∈ Icc (0:ℝ) t) :
      HasDerivAt (fun v => velocityVec wall (φ x v))
        (jacMap (J u) (velocityVec wall (φ x u))) u := by
    have hd' := (velocityVec_deriv ((signedCap_inflated_spec hx').2.2 (σ*u) (h0 u hu))).scomp u
      (show HasDerivAt (fun v : ℝ => σ*v) σ u by
        simpa using (hasDerivAt_id u).const_mul σ)
    have he : jacMap (J u) = σ • jacMap
        (jac3 wall (φ x u).1 (φ x u).2.1 (φ x u).2.2) := map_smul jacMapLinear σ _
    rw [he]
    simpa only [φ, Function.comp_def, ContinuousLinearMap.smul_apply] using hd'
  let u := transportVec A (velocityVec wall x)
  let v := fun s => velocityVec wall (φ x s)
  have hu : ∀ s ∈ Icc (0:ℝ) t, HasDerivAt u (jacMap (J s) (u s)) s :=
    fun s hs => transportVec_deriv A J _ hA' hs
  have hinit : u 0 = v 0 := by
    funext i
    simp [u, v, φ, (signedCap_spec hx).1, transportVec, hA0, ite_mul]
  let w := u-v
  have hw : ∀ s ∈ Icc (0:ℝ) t, HasDerivAt w (jacMap (J s) (w s)) s := by
    intro s hs
    simpa only [w, Pi.sub_apply, map_sub] using (hu s hs).sub (hv s hs)
  have hz := eq_zero_of_abs_deriv_le_mul_abs_self_of_eq_zero_right
    (f := w) (f' := fun s => jacMap (J s) (w s)) (K := 1000) (a := 0) (b := t)
    (fun s hs => (hw s hs).continuousAt.continuousWithinAt)
    (fun s hs => (hw s ⟨hs.1, hs.2.le⟩).hasDerivWithinAt) (by simp [w, hinit]) (by
      intro s hs
      exact ((jacMap (J s)).le_opNorm _).trans
        (mul_le_mul_of_nonneg_right (hJ s ⟨hs.1, hs.2.le.trans htb⟩) (norm_nonneg _)))
  have he : transportVec A (velocityVec wall x) t = velocityVec wall (φ x t) :=
    sub_eq_zero.mp (hz t ⟨ht, le_rfl⟩)
  have hcoord (z : State) : velocityVec wall z = stateVec (stateField wall z) := by
    funext i
    fin_cases i <;> rfl
  have hn : stateMatrix (fun i j => A i j t) (stateField wall x) =
      stateField wall (signedCap x (σ*t)) := by
    rw [stateMatrix_transport, ← hcoord, he, hcoord, vecState_stateVec]
  exact ⟨fun i j => A i j t, hd, hM, hn⟩

#print axioms signed_cap_spatial_derivative
end
end FloquetReturnData
end
