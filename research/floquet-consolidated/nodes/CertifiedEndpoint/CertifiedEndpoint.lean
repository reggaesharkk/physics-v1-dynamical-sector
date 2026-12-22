module
public import MatrixSensitivity

@[expose] public section


/-! Identify the certified variational solution with the derivative of a
locally defined endpoint map for the real wall equation. -/
namespace FloquetBridge

noncomputable section
open Set Filter
open scoped Topology

theorem wall_solution_unique (T : FloquetV45.Vec) {a b : ℝ} {α β : ℝ → State}
    (hα : ∀ t ∈ Icc a b, α t ∈ stateBox T ∧ HasDerivAt α (stateField wall (α t)) t)
    (hβ : ∀ t ∈ Icc a b, β t ∈ stateBox T ∧ HasDerivAt β (stateField wall (β t)) t)
    (ha : α a = β a) : EqOn α β (Icc a b) := by
  have hF1 : ContDiff ℝ 1 (stateField wall) := stateField_contDiff wall
  obtain ⟨K, hK⟩ := hF1.contDiffOn.exists_lipschitzOnWith
    (by norm_num : (1 : WithTop ℕ∞) ≠ 0) (stateBox_convex T) (stateBox_compact T)
  have hle (t : ℝ) (ht : t ∈ Icc a b) : dist (α t) (β t) ≤ 0 * Real.exp ((K:ℝ)*(t-a)) :=
    dist_le_of_trajectories_ODE_of_mem
      (v := fun _ => stateField wall) (s := fun _ => stateBox T)
      (fun _ _ => hK)
      (fun u hu => (hα u hu).2.continuousAt.continuousWithinAt)
      (fun u hu => (hα u ⟨hu.1, hu.2.le⟩).2.hasDerivWithinAt)
      (fun u hu => (hα u ⟨hu.1, hu.2.le⟩).1)
      (fun u hu => (hβ u hu).2.continuousAt.continuousWithinAt)
      (fun u hu => (hβ u ⟨hu.1, hu.2.le⟩).2.hasDerivWithinAt)
      (fun u hu => (hβ u ⟨hu.1, hu.2.le⟩).1) (dist_le_zero.2 ha) t ht
  intro t ht
  exact dist_eq_zero.mp (le_antisymm (by simpa using hle t ht) dist_nonneg)

theorem certified_wall_endpoint (X T G : FloquetV45.Vec) (H : Iv)
    {a b : ℝ} {x : State} (hab : a < b) (hx : StateRel X x)
    (hh : Contains FloquetV45.S H (b-a))
    (hm : FloquetTube.marginCheck (FloquetTube.inflate X) T G H)
    (ht : FloquetTube.rangeCheck T) (hf : FloquetV45.field T FloquetV45.wallR = G)
    (α : ℝ → State) (ha : α a = x)
    (hα : ∀ t ∈ Icc a b, α t ∈ stateBox T ∧ HasDerivAt α (stateField wall (α t)) t)
    (A : Fin 3 → Fin 3 → ℝ → ℝ)
    (hAa : ∀ i j, A i j a = if i = j then 1 else 0)
    (hA : ∀ i j t, t ∈ Icc a b → HasDerivAt (A i j)
      (∑ l, jac3 wall (α t).1 (α t).2.1 (α t).2.2 i l * A l j t) t) :
    ∃ φ : State → ℝ → State, (∀ t ∈ Icc a b, φ x t = α t) ∧
      (∀ᶠ y in 𝓝 x, φ y a = y ∧ ∀ t ∈ Icc a b,
        φ y t ∈ stateBox T ∧ HasDerivAt (φ y) (stateField wall (φ y t)) t) ∧
      HasFDerivAt (fun y => φ y b) (stateMatrix (fun i j => A i j b)) x := by
  obtain ⟨φ, hφa, hφ, hy⟩ := wall_flow_family X T G H x hab hx hh hm ht hf
  have he : EqOn (φ x) α (Icc a b) := wall_solution_unique T hφ hα (hφa.trans ha.symm)
  have hA' : ∀ i j t, t ∈ Icc a b → HasDerivAt (A i j)
      (∑ l, jac3 wall (φ x t).1 (φ x t).2.1 (φ x t).2.2 i l * A l j t) t := by
    intro i j t ht'
    rw [he ht']
    exact hA i j t ht'
  exact ⟨φ, he, hy, wall_endpoint_derivative_of_matrix T φ A hab.le hφa hφ hy hAa hA'⟩

#print axioms wall_solution_unique
#print axioms certified_wall_endpoint
end
end FloquetBridge
end
