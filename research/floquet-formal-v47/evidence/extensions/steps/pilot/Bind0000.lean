import WallVariationExistence
import WallTubeExistence
import StepBinding
import Row0000
import Step0000

open FloquetV45 FloquetBridge
open FloquetV45.Row0000
open scoped BigOperators

namespace FloquetBound.Row0000

noncomputable section

theorem variation (α : ℝ → State)
    {s : Set ℝ} (hs : IsOpen s) {a b : ℝ} (hab : a < b) (hsub : Set.Icc a b ⊆ s)
    (hα : ∀ x ∈ s, HasDerivAt α (stateField wall (α x)) x)
    (hx : StateRel X (α a)) (hh : Contains S h (b-a)) :
    ∃ B : Fin 3 → Fin 3 → ℝ → ℝ,
      (∀ i j, B i j a = if i = j then 1 else 0) ∧
      (∀ i j t, t ∈ Set.Icc a b → HasDerivAt (B i j)
        (∑ l, jac3 wall (α t).1 (α t).2.1 (α t).2.2 i l * B l j t) t) ∧
      MatRel expectedU (matrixList (fun i j => B i j b)) := by
  have hDs : ∀ k < 24, (fun i => jetStep D R true i) k = true := by
    intro k hk
    by_cases h0 : k < 4
    · exact block_index (fun i => jetStep D R true i) 4 0 jet_D_0 k (by omega) (by omega)
    by_cases h4 : k < 8
    · exact block_index (fun i => jetStep D R true i) 4 4 jet_D_4 k (by omega) (by omega)
    by_cases h8 : k < 12
    · exact block_index (fun i => jetStep D R true i) 4 8 jet_D_8 k (by omega) (by omega)
    by_cases h12 : k < 16
    · exact block_index (fun i => jetStep D R true i) 4 12 jet_D_12 k (by omega) (by omega)
    by_cases h16 : k < 20
    · exact block_index (fun i => jetStep D R true i) 4 16 jet_D_16 k (by omega) (by omega)
    exact block_index (fun i => jetStep D R true i) 4 20 jet_D_20 k (by omega) (by omega)
  have hZs : ∀ k < 23, (fun i => jetStep J R true i) k = true := by
    intro k hk
    by_cases h0 : k < 4
    · exact block_index (fun i => jetStep J R true i) 4 0 jet_J_0 k (by omega) (by omega)
    by_cases h4 : k < 8
    · exact block_index (fun i => jetStep J R true i) 4 4 jet_J_4 k (by omega) (by omega)
    by_cases h8 : k < 12
    · exact block_index (fun i => jetStep J R true i) 4 8 jet_J_8 k (by omega) (by omega)
    by_cases h12 : k < 16
    · exact block_index (fun i => jetStep J R true i) 4 12 jet_J_12 k (by omega) (by omega)
    by_cases h16 : k < 20
    · exact block_index (fun i => jetStep J R true i) 4 16 jet_J_16 k (by omega) (by omega)
    exact block_index (fun i => jetStep J R true i) 3 20 jet_J_20 k (by omega) (by omega)
  have hVs : ∀ k < 24, (fun i => varStep D.J V i) k = true := by
    intro k hk
    by_cases h0 : k < 2
    · exact block_index (fun i => varStep D.J V i) 2 0 var_V_0 k (by omega) (by omega)
    by_cases h2 : k < 4
    · exact block_index (fun i => varStep D.J V i) 2 2 var_V_2 k (by omega) (by omega)
    by_cases h4 : k < 6
    · exact block_index (fun i => varStep D.J V i) 2 4 var_V_4 k (by omega) (by omega)
    by_cases h6 : k < 8
    · exact block_index (fun i => varStep D.J V i) 2 6 var_V_6 k (by omega) (by omega)
    by_cases h8 : k < 10
    · exact block_index (fun i => varStep D.J V i) 2 8 var_V_8 k (by omega) (by omega)
    by_cases h10 : k < 12
    · exact block_index (fun i => varStep D.J V i) 2 10 var_V_10 k (by omega) (by omega)
    by_cases h12 : k < 14
    · exact block_index (fun i => varStep D.J V i) 2 12 var_V_12 k (by omega) (by omega)
    by_cases h14 : k < 16
    · exact block_index (fun i => varStep D.J V i) 2 14 var_V_14 k (by omega) (by omega)
    by_cases h16 : k < 18
    · exact block_index (fun i => varStep D.J V i) 2 16 var_V_16 k (by omega) (by omega)
    by_cases h18 : k < 20
    · exact block_index (fun i => varStep D.J V i) 2 18 var_V_18 k (by omega) (by omega)
    by_cases h20 : k < 22
    · exact block_index (fun i => varStep D.J V i) 2 20 var_V_20 k (by omega) (by omega)
    exact block_index (fun i => varStep D.J V i) 2 22 var_V_22 k (by omega) (by omega)
  have hWs : ∀ k < 23, (fun i => varStep J.J W i) k = true := by
    intro k hk
    by_cases h0 : k < 2
    · exact block_index (fun i => varStep J.J W i) 2 0 var_W_0 k (by omega) (by omega)
    by_cases h2 : k < 4
    · exact block_index (fun i => varStep J.J W i) 2 2 var_W_2 k (by omega) (by omega)
    by_cases h4 : k < 6
    · exact block_index (fun i => varStep J.J W i) 2 4 var_W_4 k (by omega) (by omega)
    by_cases h6 : k < 8
    · exact block_index (fun i => varStep J.J W i) 2 6 var_W_6 k (by omega) (by omega)
    by_cases h8 : k < 10
    · exact block_index (fun i => varStep J.J W i) 2 8 var_W_8 k (by omega) (by omega)
    by_cases h10 : k < 12
    · exact block_index (fun i => varStep J.J W i) 2 10 var_W_10 k (by omega) (by omega)
    by_cases h12 : k < 14
    · exact block_index (fun i => varStep J.J W i) 2 12 var_W_12 k (by omega) (by omega)
    by_cases h14 : k < 16
    · exact block_index (fun i => varStep J.J W i) 2 14 var_W_14 k (by omega) (by omega)
    by_cases h16 : k < 18
    · exact block_index (fun i => varStep J.J W i) 2 16 var_W_16 k (by omega) (by omega)
    by_cases h18 : k < 20
    · exact block_index (fun i => varStep J.J W i) 2 18 var_W_18 k (by omega) (by omega)
    by_cases h20 : k < 22
    · exact block_index (fun i => varStep J.J W i) 2 20 var_W_20 k (by omega) (by omega)
    exact block_index (fun i => varStep J.J W i) 1 22 var_W_22 k (by omega) (by omega)
  have hc := FloquetStepRows.checked_0000
  have hhe : FloquetStepRows.h_0000 = h := rfl
  have he : expI (mul (pt FloquetStepRows.L_0000) h) = expectedExp := radius_ok.2.1
  have hV : atM V 0 = remainderMatrix (expI (mul (pt FloquetStepRows.L_0000) h)) := by
    rw [var_init.2.2.1, he]
    exact radius_ok.2.2.2.2
  have hl : |(mul (pt FloquetStepRows.L_0000) h).1| ≤ (S/2)*2^32 := by
    rw [← hhe]
    simpa only [FloquetTube.iabs, ← abs_eq_max_neg] using hc.2.2.2.2.2.1
  have hu : |(mul (pt FloquetStepRows.L_0000) h).2| ≤ (S/2)*2^32 := by
    rw [← hhe]
    simpa only [FloquetTube.iabs, ← abs_eq_max_neg] using hc.2.2.2.2.2.2.1
  obtain ⟨B, hBa, hB, ht⟩ := wall_variation_exists_sound D J X tube G h
    FloquetStepRows.L_0000 V W α hs hab hsub hα hx hh hc.1 hc.2.1 hc.2.2.2.1 field_ok.2
    initial_ok.2.1 initial_ok.2.2 hDs hZs radius_ok.1 hc.2.2.2.2.1 hl hu hc.2.2.2.2.2.2.2 hV
    var_init.2.2.2 var_init.2.1 hVs hWs
  rw [endpoint_ok.2.1, endpoint_ok.2.2.2] at ht
  exact ⟨B, hBa, hB, ht⟩

theorem flow_variation (y : State) {a b : ℝ} (hab : a < b)
    (hy : StateRel X y) (hh : Contains S h (b-a)) :
    ∃ δ > (0:ℝ), ∃ α : ℝ → State, α a = y ∧
      (∀ t ∈ Set.Ioo (a-δ) (b+δ), HasDerivAt α (stateField wall (α t)) t) ∧
      ∃ B : Fin 3 → Fin 3 → ℝ → ℝ,
        (∀ i j, B i j a = if i = j then 1 else 0) ∧
        (∀ i j t, t ∈ Set.Icc a b → HasDerivAt (B i j)
          (∑ l, jac3 wall (α t).1 (α t).2.1 (α t).2.2 i l * B l j t) t) ∧
        MatRel expectedU (matrixList (fun i j => B i j b)) := by
  have hc := FloquetStepRows.checked_0000
  obtain ⟨δ, hδ, α, ha, hα⟩ := wall_solution_from_margin X tube G h y hab hy hh
    hc.1 hc.2.2.2.1 field_ok.2
  have hsub : Set.Icc a b ⊆ Set.Ioo (a-δ) (b+δ) := by
    intro t ht
    constructor <;> linarith [ht.1, ht.2]
  have hy' : StateRel X (α a) := ha.symm ▸ hy
  exact ⟨δ, hδ, α, ha, hα, variation α isOpen_Ioo hab hsub hα hy' hh⟩

#print axioms variation
#print axioms flow_variation
end
end FloquetBound.Row0000
