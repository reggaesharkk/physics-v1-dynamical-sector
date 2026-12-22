module
public import ValidatedFloquet
public import Mathlib.Analysis.ODE.Gronwall

@[expose] public section


/-! Identify the backward correction with the nominal trajectory. -/
namespace FloquetReturnData
open FloquetBridge FloquetV45 Set Metric Filter
noncomputable section
open scoped Topology

theorem wall_trajectory_unique_backwards {a b : ℝ} (_hab : a ≤ b) {α β : ℝ → State}
    (ha : ∀ t ∈ Icc a b, HasDerivWithinAt α (stateField wall (α t)) (Icc a b) t)
    (hb : ∀ t ∈ Icc a b, HasDerivWithinAt β (stateField wall (β t)) (Icc a b) t)
    (he : α b = β b) : EqOn α β (Icc a b) := by
  have ca : ContinuousOn α (Icc a b) := fun t ht => (ha t ht).continuousWithinAt
  have cb : ContinuousOn β (Icc a b) := fun t ht => (hb t ht).continuousWithinAt
  obtain ⟨R₁, hR₁⟩ := isCompact_Icc.exists_bound_of_continuousOn ca
  obtain ⟨R₂, hR₂⟩ := isCompact_Icc.exists_bound_of_continuousOn cb
  let R := max R₁ R₂
  have hK := (stateField_contDiff wall : ContDiff ℝ 1 (stateField wall)).contDiffOn.exists_lipschitzOnWith
    (by norm_num : (1 : WithTop ℕ∞) ≠ 0) (convex_closedBall (0:State) R) (isCompact_closedBall 0 R)
  obtain ⟨K, hK⟩ := hK
  have hm : MapsTo (fun t : ℝ => b-t) (Icc 0 (b-a)) (Icc a b) := by
    intro t ht
    constructor <;> linarith [ht.1, ht.2]
  have rev (f : ℝ → State)
      (hf : ∀ t ∈ Icc a b, HasDerivWithinAt f (stateField wall (f t)) (Icc a b) t)
      (t : ℝ) (ht : t ∈ Icc 0 (b-a)) :
      HasDerivWithinAt (fun u => f (b-u)) (-(stateField wall (f (b-t)))) (Icc 0 (b-a)) t := by
    have hd : HasDerivAt (fun u : ℝ => b-u) (-1) t := by
      simpa using (hasDerivAt_id t).const_sub b
    simpa only [Function.comp_def, neg_one_smul] using
      (hf (b-t) (hm ht)).scomp t hd.hasDerivWithinAt hm
  have right (f : ℝ → State)
      (hf : ∀ t ∈ Icc a b, HasDerivWithinAt f (stateField wall (f t)) (Icc a b) t)
      (t : ℝ) (ht : t ∈ Ico 0 (b-a)) :
      HasDerivWithinAt (fun u => f (b-u)) (-(stateField wall (f (b-t)))) (Ici t) t := by
    apply (rev f hf t ⟨ht.1, ht.2.le⟩).mono_of_mem_nhdsWithin
    filter_upwards [self_mem_nhdsWithin, mem_nhdsWithin_of_mem_nhds (Iio_mem_nhds ht.2)] with u hu hu'
    exact ⟨ht.1.trans hu, hu'.le⟩
  have ra (t : ℝ) (ht : t ∈ Ico 0 (b-a)) : (fun u => α (b-u)) t ∈ closedBall (0:State) R := by
    rw [mem_closedBall, dist_zero_right]
    exact (hR₁ _ (hm ⟨ht.1, ht.2.le⟩)).trans (le_max_left _ _)
  have rb (t : ℝ) (ht : t ∈ Ico 0 (b-a)) : (fun u => β (b-u)) t ∈ closedBall (0:State) R := by
    rw [mem_closedBall, dist_zero_right]
    exact (hR₂ _ (hm ⟨ht.1, ht.2.le⟩)).trans (le_max_right _ _)
  have hca : ContinuousOn (fun t => α (b-t)) (Icc 0 (b-a)) := ca.comp
    (continuous_const.sub continuous_id).continuousOn hm
  have hcb : ContinuousOn (fun t => β (b-t)) (Icc 0 (b-a)) := cb.comp
    (continuous_const.sub continuous_id).continuousOn hm
  have hh := dist_le_of_trajectories_ODE_of_mem (v := fun _ z => -(stateField wall z))
    (s := fun _ => closedBall (0:State) R) (K := K) (δ := 0)
    (fun _ _ => hK.neg) hca (right α ha) ra hcb (right β hb) rb (by simp [he])
  intro t ht
  have h := hh (b-t) (show b-t ∈ Icc 0 (b-a) by constructor <;> linarith [ht.1, ht.2])
  have : dist (α t) (β t) ≤ 0 := by simpa using h
  exact dist_eq_zero.mp (le_antisymm this dist_nonneg)

theorem trajectory_to_signed_endpoint {x y : State} {T t : ℝ} (hT : capD ≤ T)
    (ht : t ∈ Ioo (-capD) capD) (hy : StateRel endBox y)
    (α : ℝ → State) (ha : α 0 = x) (hb : α T = y)
    (hα : ∀ u ∈ Icc 0 T, HasDerivWithinAt α (stateField wall (α u)) (Icc 0 T) u) :
    ∃ β : ℝ → State, β 0 = x ∧ β (T+t) = signedCap y t ∧
      ∀ u ∈ Icc 0 (T+t), HasDerivWithinAt β (stateField wall (β u)) (Icc 0 (T+t)) u := by
  have hT' : 0 ≤ T := cap_pos.le.trans hT
  have ht' : 0 ≤ T+t := by linarith [ht.1]
  let γ : ℝ → State := fun u => signedCap y (u-T)
  have hg (u : ℝ) (hu : u-T ∈ Icc (-capD) capD) :
      HasDerivAt γ (stateField wall (γ u)) u := by
    have hd : HasDerivAt (fun r : ℝ => r-T) 1 u := (hasDerivAt_id u).sub_const T
    simpa only [γ, Function.comp_def, one_smul] using ((signedCap_spec hy).2.2 (u-T) hu).scomp u hd
  have hγT : γ T = y := by simpa [γ] using (signedCap_spec hy).1
  have hγend : γ (T+t) = signedCap y t := by simp [γ]
  rcases le_total 0 t with hp | hn
  · have hg' (u : ℝ) (hu : u ∈ Icc T (T+t)) :
        HasDerivWithinAt γ (stateField wall (γ u)) (Icc T (T+t)) u := by
      apply (hg u ?_).hasDerivWithinAt
      constructor <;> linarith [hu.1, hu.2, ht.2, cap_pos]
    obtain ⟨β, h0, h1, hd⟩ := autonomous_glue (stateField wall) hT' (by linarith) α γ
      (hb.trans hγT.symm) hα hg'
    exact ⟨β, h0.trans ha, h1.trans hγend, hd⟩
  · have hsub : Icc (T+t) T ⊆ Icc 0 T := fun _ hu => ⟨ht'.trans hu.1, hu.2⟩
    have ha' (u : ℝ) (hu : u ∈ Icc (T+t) T) :
        HasDerivWithinAt α (stateField wall (α u)) (Icc (T+t) T) u :=
      (hα u (hsub hu)).mono hsub
    have hg' (u : ℝ) (hu : u ∈ Icc (T+t) T) :
        HasDerivWithinAt γ (stateField wall (γ u)) (Icc (T+t) T) u := by
      apply (hg u ?_).hasDerivWithinAt
      constructor <;> linarith [hu.1, hu.2, ht.1, cap_pos]
    have he := wall_trajectory_unique_backwards (by linarith : T+t ≤ T) ha' hg' (hb.trans hγT.symm)
    have hend : α (T+t) = signedCap y t := (he ⟨le_rfl, by linarith⟩).trans hγend
    have hsub' : Icc 0 (T+t) ⊆ Icc 0 T := fun _ hu => ⟨hu.1, hu.2.trans (by linarith)⟩
    exact ⟨α, ha, hend, fun u hu => (hα u (hsub' hu)).mono hsub'⟩

theorem trajectory_from_signed_closure {x y : State} {T t : ℝ} (hT : capD ≤ T)
    (ht : t ∈ Ioo (-capD) capD) (hy : StateRel endBox y) (hclose : signedCap y t = x)
    (α : ℝ → State) (ha : α 0 = x) (hb : α T = y)
    (hα : ∀ u ∈ Icc 0 T, HasDerivWithinAt α (stateField wall (α u)) (Icc 0 T) u) :
    ∃ β : ℝ → State, β 0 = x ∧ β (T+t) = x ∧
      ∀ u ∈ Icc 0 (T+t), HasDerivWithinAt β (stateField wall (β u)) (Icc 0 (T+t)) u := by
  obtain ⟨β, h0, h1, hd⟩ := trajectory_to_signed_endpoint hT ht hy α ha hb hα
  exact ⟨β, h0, h1.trans hclose, hd⟩

#print axioms wall_trajectory_unique_backwards
#print axioms trajectory_to_signed_endpoint
#print axioms trajectory_from_signed_closure
end
end FloquetReturnData
end
