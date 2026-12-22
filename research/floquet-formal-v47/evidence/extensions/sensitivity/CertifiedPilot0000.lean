import CertifiedEndpoint
import Bind0000
import Inflated0000

open Set Filter FloquetV45 FloquetBridge
open FloquetV45.Row0000
open scoped Topology

namespace FloquetBound.Row0000

noncomputable section

theorem endpoint_derivative_certificate (x : State) {a b : ℝ} (hab : a < b)
    (hx : StateRel X x) (hh : Contains S h (b-a)) :
    ∃ φ : State → ℝ → State, ∃ A : Fin 3 → Fin 3 → ℝ → ℝ,
      φ x a = x ∧
      (∀ᶠ y in 𝓝 x, φ y a = y ∧ ∀ t ∈ Icc a b,
        φ y t ∈ stateBox tube ∧ HasDerivAt (φ y) (stateField wall (φ y t)) t) ∧
      HasFDerivAt (fun y => φ y b) (stateMatrix (fun i j => A i j b)) x ∧
      MatRel expectedU (matrixList (fun i j => A i j b)) := by
  have hc := FloquetStepRows.checked_0000
  obtain ⟨δ, hδ, α, ha, hα⟩ := wall_solution_from_margin X tube G h x hab hx hh
    hc.1 hc.2.2.2.1 field_ok.2
  have hsub : Icc a b ⊆ Ioo (a-δ) (b+δ) := by
    intro t ht
    constructor <;> linarith [ht.1, ht.2]
  have hi : StateRel X (α a) := ha.symm ▸ hx
  have hT := wall_tube_invariance X tube G h α isOpen_Ioo hab.le hsub hα hi hh
    (marginCheck_sound _ _ _ _ hc.1) (rangeCheck_sound _ hc.2.2.2.1) field_ok.2
  have hα' : ∀ t ∈ Icc a b, α t ∈ stateBox tube ∧
      HasDerivAt α (stateField wall (α t)) t :=
    fun t ht => ⟨stateRel_mem_box (hT t ht), hα t (hsub ht)⟩
  obtain ⟨A, hAa, hA, hU⟩ := variation α isOpen_Ioo hab hsub hα hi hh
  have hm : FloquetTube.marginCheck (FloquetTube.inflate X) tube G h :=
    FloquetInflatedRows.checked_0000
  obtain ⟨φ, he, hy, hd⟩ := certified_wall_endpoint X tube G h hab hx hh hm
    hc.2.2.2.1 field_ok.2 α ha hα' A hAa hA
  exact ⟨φ, A, (he a ⟨le_rfl, hab.le⟩).trans ha, hy, hd, hU⟩

#print axioms endpoint_derivative_certificate
end
end FloquetBound.Row0000
