module
public import InflatedInteger
public import WallTubeExistence
public import SmoothSensitivity

@[expose] public section


/-! A common family of real wall trajectories near each certified initial point. -/
namespace FloquetBridge

noncomputable section
open Set Filter
open scoped Topology

def stateBox (T : FloquetV45.Vec) : Set State :=
  let v := fun j => FloquetV45.atV T j
  let S := (FloquetV45.S:ℝ)
  Icc (((v 0).1:ℝ)/S) (((v 0).2:ℝ)/S) ×ˢ
    (Icc (((v 1).1:ℝ)/S) (((v 1).2:ℝ)/S) ×ˢ
     Icc (((v 2).1:ℝ)/S) (((v 2).2:ℝ)/S))

theorem stateRel_mem_box {T : FloquetV45.Vec} {z : State} (hz : StateRel T z) :
    z ∈ stateBox T := by
  have hs : (0:ℝ) < (FloquetV45.S:ℝ) := by
    exact_mod_cast (show (0:ℤ) < FloquetV45.S by decide)
  exact ⟨⟨(div_le_iff₀ hs).2 hz.1.1, (le_div_iff₀ hs).2 hz.1.2⟩,
    ⟨⟨(div_le_iff₀ hs).2 hz.2.1.1, (le_div_iff₀ hs).2 hz.2.1.2⟩,
     ⟨(div_le_iff₀ hs).2 hz.2.2.1, (le_div_iff₀ hs).2 hz.2.2.2⟩⟩⟩

theorem stateBox_compact (T : FloquetV45.Vec) : IsCompact (stateBox T) :=
  isCompact_Icc.prod (isCompact_Icc.prod isCompact_Icc)

theorem stateBox_convex (T : FloquetV45.Vec) : Convex ℝ (stateBox T) :=
  (convex_Icc _ _).prod ((convex_Icc _ _).prod (convex_Icc _ _))

theorem stateRel_inflate_nhds {X : FloquetV45.Vec} {x : State} (hx : StateRel X x) :
    ∀ᶠ y in 𝓝 x, StateRel (FloquetTube.inflate X) y := by
  have hc (j : Fin 3) : Contains FloquetV45.S (FloquetV45.atV X j.val) (stateCoord j x) := by
    fin_cases j
    · exact hx.1
    · exact hx.2.1
    · exact hx.2.2
  have hi : x ∈ StrictTube (FloquetTube.inflate X) := by
    intro j
    rw [FloquetTube.atV_inflate]
    push_cast
    exact ⟨by linarith [(hc j).1], by linarith [(hc j).2]⟩
  filter_upwards [(strictTube_open (FloquetTube.inflate X)).mem_nhds hi] with y hy
  have hj (j : Fin 3) : Contains FloquetV45.S
      (FloquetV45.atV (FloquetTube.inflate X) j.val) (stateCoord j y) :=
    ⟨(hy j).1.le, (hy j).2.le⟩
  exact ⟨hj 0, hj 1, hj 2⟩

theorem wall_flow_family (X T G : FloquetV45.Vec) (H : Iv) (x : State)
    {a b : ℝ} (hab : a < b) (hx : StateRel X x)
    (hh : Contains FloquetV45.S H (b-a))
    (hm : FloquetTube.marginCheck (FloquetTube.inflate X) T G H)
    (ht : FloquetTube.rangeCheck T) (hf : FloquetV45.field T FloquetV45.wallR = G) :
    ∃ φ : State → ℝ → State, φ x a = x ∧
      (∀ t ∈ Icc a b, φ x t ∈ stateBox T ∧ HasDerivAt (φ x) (stateField wall (φ x t)) t) ∧
      (∀ᶠ y in 𝓝 x, φ y a = y ∧ ∀ t ∈ Icc a b,
        φ y t ∈ stateBox T ∧ HasDerivAt (φ y) (stateField wall (φ y t)) t) := by
  classical
  have sol (y : State) (hy : StateRel (FloquetTube.inflate X) y) :
      ∃ α : ℝ → State, α a = y ∧ ∀ t ∈ Icc a b,
        α t ∈ stateBox T ∧ HasDerivAt α (stateField wall (α t)) t := by
    obtain ⟨δ, hδ, α, ha, hd⟩ := wall_solution_from_margin (FloquetTube.inflate X) T G H y
      hab hy hh hm ht hf
    have hsub : Icc a b ⊆ Ioo (a-δ) (b+δ) := by
      intro t ht
      exact ⟨by linarith [ht.1], by linarith [ht.2]⟩
    have hα : ∀ t ∈ Icc a b, StateRel T (α t) := wall_tube_invariance
      (FloquetTube.inflate X) T G H α isOpen_Ioo hab.le hsub hd
      (ha.symm ▸ hy) hh (marginCheck_sound _ _ _ _ hm) (rangeCheck_sound T ht) hf
    exact ⟨α, ha, fun t h => ⟨stateRel_mem_box (hα t h), hd t (hsub h)⟩⟩
  let φ : State → ℝ → State := fun y =>
    if h : StateRel (FloquetTube.inflate X) y then (sol y h).choose else fun _ => y
  have hφ (y : State) (hy : StateRel (FloquetTube.inflate X) y) : φ y a = y ∧
      ∀ t ∈ Icc a b, φ y t ∈ stateBox T ∧ HasDerivAt (φ y) (stateField wall (φ y t)) t := by
    have he : φ y = (sol y hy).choose := by
      dsimp only [φ]
      rw [dif_pos hy]
    rw [he]
    exact (sol y hy).choose_spec
  have hn := stateRel_inflate_nhds hx
  have h0 := hφ x hn.self_of_nhds
  refine ⟨φ, h0.1, h0.2, ?_⟩
  filter_upwards [hn] with y hy
  exact hφ y hy

theorem wall_flow_endpoint_derivative (X T G : FloquetV45.Vec) (H : Iv) (x : State)
    {a b : ℝ} (hab : a < b) (hx : StateRel X x)
    (hh : Contains FloquetV45.S H (b-a))
    (hm : FloquetTube.marginCheck (FloquetTube.inflate X) T G H)
    (ht : FloquetTube.rangeCheck T) (hf : FloquetV45.field T FloquetV45.wallR = G) :
    ∃ φ : State → ℝ → State, φ x a = x ∧
      (∀ t ∈ Icc a b, φ x t ∈ stateBox T ∧ HasDerivAt (φ x) (stateField wall (φ x t)) t) ∧
      (∀ B : ℝ → State →L[ℝ] State, B a = ContinuousLinearMap.id ℝ State →
        (∀ t ∈ Icc a b, ∀ v, HasDerivAt (fun u => B u v)
          ((fderiv ℝ (stateField wall) (φ x t)) (B t v)) t) →
        HasFDerivAt (fun y => φ y b) (B b) x) := by
  obtain ⟨φ, ha, hφ, hy⟩ := wall_flow_family X T G H x hab hx hh hm ht hf
  refine ⟨φ, ha, hφ, ?_⟩
  intro B hB0 hB
  exact smooth_flow_endpoint_hasFDerivAt (stateField wall) φ B hab.le (stateBox_convex T)
    (stateBox_compact T) (stateField_contDiff wall) ha hφ hy hB0 hB

#print axioms stateRel_mem_box
#print axioms stateRel_inflate_nhds
#print axioms wall_flow_family
#print axioms wall_flow_endpoint_derivative
end
end FloquetBridge
end
