module
public import IntervalAffine

@[expose] public section


/-! A single locally defined wall endpoint map, independent of the
variational certificate chosen at each initial point. -/
namespace FloquetBridge

noncomputable section
open Set Filter
open scoped Topology

theorem wall_solution_in_box (X T G : FloquetV45.Vec) (H : Iv) (y : State)
    {a b : ℝ} (hab : a < b) (hy : StateRel (FloquetTube.inflate X) y)
    (hh : Contains FloquetV45.S H (b-a))
    (hm : FloquetTube.marginCheck (FloquetTube.inflate X) T G H)
    (ht : FloquetTube.rangeCheck T) (hf : FloquetV45.field T FloquetV45.wallR = G) :
    ∃ α : ℝ → State, α a = y ∧ ∀ t ∈ Icc a b,
      α t ∈ stateBox T ∧ HasDerivAt α (stateField wall (α t)) t := by
  obtain ⟨δ, hδ, α, ha, hd⟩ := wall_solution_from_margin (FloquetTube.inflate X) T G H y
    hab hy hh hm ht hf
  have hsub : Icc a b ⊆ Ioo (a-δ) (b+δ) := by
    intro t ht'
    exact ⟨by linarith [ht'.1], by linarith [ht'.2]⟩
  have hT := wall_tube_invariance (FloquetTube.inflate X) T G H α isOpen_Ioo hab.le hsub
    hd (ha.symm ▸ hy) hh (marginCheck_sound _ _ _ _ hm) (rangeCheck_sound _ ht) hf
  exact ⟨α, ha, fun t ht' => ⟨stateRel_mem_box (hT t ht'), hd t (hsub ht')⟩⟩

def wallRun (X T G : FloquetV45.Vec) (H : Iv) {a b : ℝ} (hab : a < b)
    (hh : Contains FloquetV45.S H (b-a))
    (hm : FloquetTube.marginCheck (FloquetTube.inflate X) T G H)
    (ht : FloquetTube.rangeCheck T) (hf : FloquetV45.field T FloquetV45.wallR = G) :
    State → ℝ → State := by
  classical
  exact fun y => if hy : StateRel (FloquetTube.inflate X) y then
    (wall_solution_in_box X T G H y hab hy hh hm ht hf).choose
  else fun _ => y

theorem wallRun_spec (X T G : FloquetV45.Vec) (H : Iv) {a b : ℝ} (hab : a < b)
    (hh : Contains FloquetV45.S H (b-a))
    (hm : FloquetTube.marginCheck (FloquetTube.inflate X) T G H)
    (ht : FloquetTube.rangeCheck T) (hf : FloquetV45.field T FloquetV45.wallR = G)
    (y : State) (hy : StateRel (FloquetTube.inflate X) y) :
    let φ := wallRun X T G H hab hh hm ht hf
    φ y a = y ∧ ∀ t ∈ Icc a b,
      φ y t ∈ stateBox T ∧ HasDerivAt (φ y) (stateField wall (φ y t)) t := by
  classical
  dsimp only [wallRun]
  rw [dif_pos hy]
  exact (wall_solution_in_box X T G H y hab hy hh hm ht hf).choose_spec

theorem wallRun_derivative_of_matrix (X T G : FloquetV45.Vec) (H : Iv) {a b : ℝ}
    (hab : a < b) (hh : Contains FloquetV45.S H (b-a))
    (hm : FloquetTube.marginCheck (FloquetTube.inflate X) T G H)
    (ht : FloquetTube.rangeCheck T) (hf : FloquetV45.field T FloquetV45.wallR = G)
    {x : State} (hx : StateRel X x) (α : ℝ → State) (ha : α a = x)
    (hα : ∀ t ∈ Icc a b, α t ∈ stateBox T ∧ HasDerivAt α (stateField wall (α t)) t)
    (A : Fin 3 → Fin 3 → ℝ → ℝ)
    (hAa : ∀ i j, A i j a = if i = j then 1 else 0)
    (hA : ∀ i j t, t ∈ Icc a b → HasDerivAt (A i j)
      (∑ l, jac3 wall (α t).1 (α t).2.1 (α t).2.2 i l * A l j t) t) :
    HasFDerivAt (fun y => wallRun X T G H hab hh hm ht hf y b)
      (stateMatrix (fun i j => A i j b)) x := by
  let φ := wallRun X T G H hab hh hm ht hf
  have hn := stateRel_inflate_nhds hx
  have hφ := wallRun_spec X T G H hab hh hm ht hf x hn.self_of_nhds
  have hy : ∀ᶠ y in 𝓝 x, φ y a = y ∧ ∀ t ∈ Icc a b,
      φ y t ∈ stateBox T ∧ HasDerivAt (φ y) (stateField wall (φ y t)) t := by
    filter_upwards [hn] with y hy
    exact wallRun_spec X T G H hab hh hm ht hf y hy
  have he : EqOn (φ x) α (Icc a b) := wall_solution_unique T hφ.2 hα (hφ.1.trans ha.symm)
  have hA' : ∀ i j t, t ∈ Icc a b → HasDerivAt (A i j)
      (∑ l, jac3 wall (φ x t).1 (φ x t).2.1 (φ x t).2.2 i l * A l j t) t := by
    intro i j t ht'
    rw [he ht']
    exact hA i j t ht'
  exact wall_endpoint_derivative_of_matrix T φ A hab.le hφ.1 hφ.2 hy hAa hA'

#print axioms wall_solution_in_box
#print axioms wallRun_spec
#print axioms wallRun_derivative_of_matrix
end
end FloquetBridge
end
