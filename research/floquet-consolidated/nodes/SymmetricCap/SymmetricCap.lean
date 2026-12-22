module
public import CapFlow
public import Mathlib.Analysis.ODE.ExistUnique

@[expose] public section


/-! A centered Picard solution retains its ball enclosure in both time directions. -/
namespace FloquetBridge
noncomputable section
open Set Metric ODE
open scoped NNReal

theorem solution_on_ball_centered (F : Vec3 → Vec3) (hF : ContDiff ℝ 1 F)
    {d : ℝ} (hd : 0 < d) (L : ℝ≥0)
    (hb : ∀ v ∈ closedBall (0:Vec3) 1, ‖F v‖ ≤ (L:ℝ)) (hs : (L:ℝ)*d < 1) :
    ∃ δ > (0:ℝ), ∃ w : ℝ → Vec3, w 0 = 0 ∧
      (∀ t, w t ∈ closedBall (0:Vec3) 1) ∧
      ∀ t ∈ Ioo (-d-δ) (d+δ), HasDerivAt w (F (w t)) t := by
  let δ := (1-(L:ℝ)*d)/(2*((L:ℝ)+1))
  have hδ : 0 < δ := div_pos (sub_pos.mpr hs) (by positivity)
  have he : δ*(2*((L:ℝ)+1)) = 1-(L:ℝ)*d := div_mul_cancel₀ _ (by positivity)
  have hle : (L:ℝ)*(d+δ) ≤ 1 := by
    nlinarith only [he, mul_nonneg hδ.le (show 0 ≤ (L:ℝ)+2 by positivity)]
  obtain ⟨K, hK⟩ := hF.contDiffOn.exists_lipschitzOnWith (by norm_num : (1:WithTop ℕ∞) ≠ 0)
    (convex_closedBall _ _) (isCompact_closedBall (0:Vec3) 1)
  let t₀ : Icc (-d-δ) (d+δ) := ⟨0, by constructor <;> linarith⟩
  have hp : IsPicardLindelof (fun _ v => F v) t₀ (0:Vec3) 1 0 L K := by
    refine ⟨?_, ?_, ?_, ?_⟩
    · intro t ht
      exact hK
    · intro v hv
      exact continuousOn_const
    · intro t ht v hv
      exact hb v hv
    · change (L:ℝ) * max (d+δ-0) (0-(-d-δ)) ≤ 1-0
      rw [show d+δ-0 = d+δ by ring, show 0-(-d-δ) = d+δ by ring, max_self]
      simpa using hle
  obtain ⟨v, hv⟩ := FunSpace.exists_isFixedPt_next hp (mem_closedBall_self le_rfl)
  have hv0 : v.compProj 0 = 0 := by
    change v.compProj (t₀:ℝ) = 0
    rw [FunSpace.compProj_val, ← hv, FunSpace.next_apply₀]
  have hvd (t : ℝ) (ht : t ∈ Icc (-d-δ) (d+δ)) :
      HasDerivWithinAt v.compProj (F (v.compProj t)) (Icc (-d-δ) (d+δ)) t := by
    apply hasDerivWithinAt_picard_Icc t₀.2 hp.continuousOn_uncurry
      v.continuous_compProj.continuousOn
      (fun _ _ => v.compProj_mem_closedBall hp.mul_max_le) 0 ht |>.congr_of_mem _ ht
    intro u hu
    nth_rw 1 [← hv]
    rw [FunSpace.compProj_of_mem hu, FunSpace.next_apply]
  refine ⟨δ, hδ, v.compProj, hv0, fun t => v.compProj_mem_closedBall hp.mul_max_le, ?_⟩
  intro t ht
  exact (hvd t ⟨ht.1.le, ht.2.le⟩).hasDerivAt (Icc_mem_nhds ht.1 ht.2)

private theorem scaled_field_bound {y : State} {w : Vec3} (hw : ∀ i, 0 < w i)
    {T G : FloquetV45.Vec} (ht : FloquetTube.rangeCheck T)
    (hf : FloquetV45.field T FloquetV45.wallR = G)
    (hbox : ∀ v ∈ closedBall (0:Vec3) 1, StateRel T (scaledPoint y w v))
    (L : ℝ≥0) (hb : ∀ i, (boundI G i:ℝ)/(FloquetV45.S:ℝ) ≤ (L:ℝ)*w i) :
    ∀ v ∈ closedBall (0:Vec3) 1, ‖scaledField wall y w v‖ ≤ (L:ℝ) := by
  intro v hv
  have hz := hbox v hv
  have hr := rangeCheck_sound T ht
  have h := wall_field_sound T _ _ _ hz.1 hz.2.1 hz.2.2 hr.1 hr.2.1 hr.2.2.1 hr.2.2.2
  rw [hf] at h
  have hc (i : Fin 3) : Contains FloquetV45.S (FloquetV45.atV G i.val)
      (stateCoord i (stateField wall (scaledPoint y w v))) := by
    fin_cases i
    · exact h.1
    · exact h.2.1
    · exact h.2.2
  apply (pi_norm_le_iff_of_nonneg L.2).2
  intro i
  rw [Real.norm_eq_abs]
  change |stateCoord i (stateField wall (scaledPoint y w v)) / w i| ≤ (L:ℝ)
  rw [abs_div, abs_of_pos (hw i)]
  apply (div_le_iff₀ (hw i)).2
  have hm := magnitude_sound (hc i)
  have he : FloquetV45.mag (FloquetV45.atV G i.val) = boundI G i := by
    simp only [FloquetV45.mag, boundI, abs_eq_max_neg]
  rw [he] at hm
  exact hm.trans (hb i)

theorem wall_solution_centered_from_margin (X T G : FloquetV45.Vec) (H : FloquetV45.Iv)
    (y : State) {d : ℝ} (hd : 0 < d) (hy : StateRel X y)
    (hh : Contains FloquetV45.S H d) (hm : FloquetTube.marginCheck X T G H)
    (ht : FloquetTube.rangeCheck T) (hf : FloquetV45.field T FloquetV45.wallR = G) :
    ∃ δ > (0:ℝ), ∃ α : ℝ → State, α 0 = y ∧ (∀ t, α t ∈ stateBox T) ∧
      ∀ t ∈ Ioo (-d-δ) (d+δ), HasDerivAt α (stateField wall (α t)) t := by
  obtain ⟨hw, hg⟩ := tubeWidth_gap X T G H y d hy hh hd.le hm
  have hs : (0:ℝ) < (FloquetV45.S:ℝ) := by exact_mod_cast (show (0:ℤ) < FloquetV45.S by decide)
  let B : Fin 3 → ℝ := fun i => (boundI G i:ℝ)/(FloquetV45.S:ℝ)
  let w := tubeWidth T y
  let m := Finset.univ.sup' Finset.univ_nonempty (fun i : Fin 3 => B i / w i)
  have hb (i : Fin 3) : 0 ≤ B i := by
    apply div_nonneg _ hs.le
    exact_mod_cast ((abs_nonneg _).trans (le_max_left _ _) : 0 ≤ boundI G i)
  have hm0 : 0 ≤ m := (div_nonneg (hb 0) (hw 0).le).trans
    (Finset.le_sup' (fun i : Fin 3 => B i / w i) (Finset.mem_univ 0))
  have hm1 : m < 1/d := by
    apply (Finset.sup'_lt_iff _).2
    intro i hi
    apply (lt_div_iff₀ hd).2
    rw [div_mul_eq_mul_div]
    exact (div_lt_iff₀ (hw i)).2 (by simpa only [one_mul] using hg i)
  let L : ℝ≥0 := ⟨m, hm0⟩
  have hb' : ∀ i, (boundI G i:ℝ)/(FloquetV45.S:ℝ) ≤ (L:ℝ)*w i := by
    intro i
    exact (div_le_iff₀ (hw i)).mp
      (Finset.le_sup' (fun j : Fin 3 => B j / w j) (Finset.mem_univ i))
  have hbox : ∀ v ∈ closedBall (0:Vec3) 1, StateRel T (scaledPoint y w v) :=
    fun v hv => scaledPoint_in_tube T y hw v hv
  obtain ⟨δ, hδ, v, hv0, hv, hvd⟩ := solution_on_ball_centered (scaledField wall y w)
    (scaledField_contDiff wall y w) hd L (scaled_field_bound hw ht hf hbox L hb')
    ((lt_div_iff₀ hd).mp hm1)
  refine ⟨δ, hδ, fun t => scaledPoint y w (v t), ?_, ?_, ?_⟩
  · simp [hv0, scaledPoint]
  · exact fun t => stateRel_mem_box (hbox _ (hv t))
  · exact fun t ht => scaledPoint_deriv wall y w hw v (hvd t ht)

#print axioms solution_on_ball_centered
#print axioms wall_solution_centered_from_margin
end
end FloquetBridge
end
