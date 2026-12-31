module
public import CapJacobian
public import CapSpectrumCheck
public import CanonicalWallFlow
public import LinearExistenceOn

@[expose] public section


/-! The short return cap is an actual wall-flow segment. Its derivative is
enclosed using a real variational solution and the checked exponential bound. -/
namespace FloquetReturnData
open FloquetBridge FloquetV45 Set
open scoped BigOperators

noncomputable section

private theorem interval_abs_bound {I : FloquetV45.Iv} {x : ℝ} {m : ℤ}
    (hx : Contains S I x) (hl : -m*S ≤ I.1) (hu : I.2 ≤ m*S) : |x| ≤ (m:ℝ) := by
  have hs : (0:ℝ) < (S:ℝ) := by exact_mod_cast (show (0:ℤ) < S by decide)
  have hl' : (-(m:ℝ))*(S:ℝ) ≤ (I.1:ℝ) := by exact_mod_cast hl
  have hu' : (I.2:ℝ) ≤ (m:ℝ)*(S:ℝ) := by exact_mod_cast hu
  apply abs_le.mpr
  constructor <;> nlinarith only [hl', hu', hx.1, hx.2, hs]

private theorem cap_bounds {z : State} (hz : StateRel capTube z) :
    |z.1| ≤ 2 ∧ |z.2.1| ≤ 2 ∧ |z.2.2| ≤ 6 := by
  exact ⟨interval_abs_bound hz.1 (by decide : -(2:ℤ)*S ≤ (atV capTube 0).1)
      (by decide : (atV capTube 0).2 ≤ 2*S),
    interval_abs_bound hz.2.1 (by decide : -(2:ℤ)*S ≤ (atV capTube 1).1)
      (by decide : (atV capTube 1).2 ≤ 2*S),
    interval_abs_bound hz.2.2 (by decide : -(6:ℤ)*S ≤ (atV capTube 2).1)
      (by decide : (atV capTube 2).2 ≤ 6*S)⟩

theorem cap_field_rel {z : State} (hz : StateRel capTube z) :
    StateRel capG (stateField wall z) := by
  have hr := rangeCheck_sound capTube cap_checks.2.1
  have hf := wall_field_sound capTube z.1 z.2.1 z.2.2 hz.1 hz.2.1 hz.2.2
    hr.1 hr.2.1 hr.2.2.1 hr.2.2.2
  exact ⟨hf.1, hf.2.1, hf.2.2⟩

private theorem cap_exp : Contains S capE (Real.exp (1/10000)) := by
  have he := (exp_enclosure (x := (1:ℝ)/10000) (by norm_num) (by norm_num)
    (n := 2) (by norm_num))
  have hlo : (1:ℝ) ≤ Real.exp (1/10000) := Real.one_le_exp_iff.mpr (by norm_num)
  have hhi : Real.exp (1/10000) ≤ (1001:ℝ)/1000 := by
    have hh := he.2
    norm_num [expPartial, Finset.sum_range_succ] at hh ⊢
    linarith
  have hs : (0:ℝ) < (S:ℝ) := by exact_mod_cast (show (0:ℤ) < S by decide)
  have hu : (S:ℝ) ≤ 1000 * ((((S+999)/1000):ℤ):ℝ) := by
    exact_mod_cast (show S ≤ 1000 * ((S+999)/1000) by decide)
  change (S:ℝ) ≤ Real.exp (1/10000)*(S:ℝ) ∧
    Real.exp (1/10000)*(S:ℝ) ≤ ((S + (S+999)/1000:ℤ):ℝ)
  push_cast
  constructor <;> nlinarith only [mul_nonneg (sub_nonneg.mpr hlo) hs.le,
    mul_nonneg (sub_nonneg.mpr hhi) hs.le, hu]

def capD : ℝ := 1/10^7
theorem cap_pos : (0:ℝ) < capD := by norm_num [capD]
theorem cap_hh : Contains S capH (capD-0) := by simpa [capD] using cap_duration

def capRun : State → ℝ → State := wallRun endBox capTube capG capH cap_pos cap_hh
  cap_checks.1 cap_checks.2.1 rfl

private theorem velocity_coordinates (z : State) : velocityVec wall z = stateVec (stateField wall z) := by
  funext i
  fin_cases i <;> rfl

theorem cap_run_derivative {x : State} (hx : StateRel endBox x) :
    ∃ M : RMat3, HasFDerivAt (fun y => capRun y capD) (stateMatrix M) x ∧
      MatRel (remainderMatrix capE) (matrixList M) ∧
      stateMatrix M (stateField wall x) = stateField wall (capRun x capD) := by
  have hn := (stateRel_inflate_nhds hx).self_of_nhds
  obtain ⟨δ, hδ, α, ha, hd⟩ := wall_solution_from_margin (FloquetTube.inflate endBox)
    capTube capG capH x cap_pos hn cap_hh cap_checks.1 cap_checks.2.1 rfl
  have hsub : Icc (0:ℝ) capD ⊆ Ioo (0-δ) (capD+δ) := by
    intro t ht
    exact ⟨by linarith [ht.1], by linarith [ht.2]⟩
  have hT := wall_tube_invariance (FloquetTube.inflate endBox) capTube capG capH α
    isOpen_Ioo cap_pos.le hsub hd (ha.symm ▸ hn) cap_hh
    (marginCheck_sound _ _ _ _ cap_checks.1) (rangeCheck_sound _ cap_checks.2.1) rfl
  let J : ℝ → RMat3 := fun t => jac3 wall (α t).1 (α t).2.1 (α t).2.2
  have hc := flow_contDiffOn (r := wall) isOpen_Ioo hd 1
  have hj := jac3_contDiffOn wall _ _ _ 1 hc.fst hc.snd.fst hc.snd.snd
  have hj' : ContinuousOn J (Ioo (0-δ) (capD+δ)) := continuousOn_pi.mpr fun i =>
    continuousOn_pi.mpr fun j => (hj i j).continuousOn
  have hC : ContinuousOn (fun t => jacMap (J t)) (Ioo (0-δ) (capD+δ)) :=
    jacMapLinear.continuous_of_finiteDimensional.comp_continuousOn hj'
  have hJ : ∀ t ∈ Icc (0:ℝ) capD, ‖jacMap (J t)‖ ≤ 1000 := by
    intro t ht
    have hb := cap_bounds (hT t ht)
    exact jacobian_coarse_bound _ _ _ _ wall_abs_le_one hb.1 hb.2.1 hb.2.2
  obtain ⟨η, hη, hηsub, A, hA0, hA⟩ := fundamental_small_on J isOpen_Ioo cap_pos hsub
    (by norm_num : (0:ℝ) ≤ 1000) hC hJ (by norm_num [capD])
  have hsub' : Icc (0:ℝ) capD ⊆ Ioo (0-η) (capD+η) := by
    intro t ht
    exact ⟨by linarith [ht.1], by linarith [ht.2]⟩
  have hA' : ∀ i j t, t ∈ Icc (0:ℝ) capD → HasDerivAt (A i j)
      (∑ l, J t i l * A l j t) t := fun i j t ht => hA i j t (hsub' ht)
  have hs : (S:ℝ) ≠ 0 := by exact_mod_cast (show S ≠ 0 by decide)
  have hscale : ((1000*S:ℤ):ℝ)/(S:ℝ) = 1000 := by push_cast; field_simp
  have hE : Contains S capE (Real.exp ((((1000*S:ℤ):ℝ)/(S:ℝ))*(capD-0))) := by
    rw [hscale]
    convert cap_exp using 2 <;> norm_num [capD]
  have hM := remainderMatrix_sound A J (1000*S) capE (by decide) hA' hA0
    (by simpa only [hscale] using hJ) hE (fun _ _ => capD) (fun _ _ => ⟨cap_pos.le, le_rfl⟩)
  have hd' : ∀ t ∈ Icc (0:ℝ) capD, α t ∈ stateBox capTube ∧
      HasDerivAt α (stateField wall (α t)) t :=
    fun t ht => ⟨stateRel_mem_box (hT t ht), hd t (hsub ht)⟩
  have hder := wallRun_derivative_of_matrix endBox capTube capG capH cap_pos cap_hh
    cap_checks.1 cap_checks.2.1 rfl hx α ha hd' A hA0 hA'
  have hn' := neutral_tangent_transport wall α isOpen_Ioo
    (fun t ht => hd t (hηsub ⟨ht.1.le, ht.2.le⟩)) cap_pos.le hsub' A hA hA0
    capD ⟨cap_pos.le, le_rfl⟩
  have ht' : stateMatrix (fun i j => A i j capD) (stateField wall (α 0)) =
      stateField wall (α capD) := by
    rw [stateMatrix_transport, ← velocity_coordinates, hn', velocity_coordinates, vecState_stateVec]
  have hs := wallRun_spec endBox capTube capG capH cap_pos cap_hh cap_checks.1
    cap_checks.2.1 rfl x hn
  have hu := wall_solution_unique capTube hs.2 hd' (hs.1.trans ha.symm)
  rw [ha, ← hu ⟨cap_pos.le, le_rfl⟩] at ht'
  exact ⟨fun i j => A i j capD, hder, hM, ht'⟩

#print axioms cap_field_rel
#print axioms cap_run_derivative
end
end FloquetReturnData
end
