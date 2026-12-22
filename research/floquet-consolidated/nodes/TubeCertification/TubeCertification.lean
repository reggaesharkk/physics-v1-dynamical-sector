module
public import TaylorCertification
public import FieldEnclosure
public import TubeInteger
public import Mathlib.Analysis.Calculus.MeanValue
public import Mathlib.Topology.Order.Compact

@[expose] public section


/-! First-exit control for a rectangular tube, with integer margin checks. -/
namespace FloquetBridge

noncomputable section

def StrictTube (T : FloquetV45.Vec) : Set State :=
  {z | ∀ j : Fin 3, ((FloquetV45.atV T j.val).1 : ℝ) <
      stateCoord j z * (FloquetV45.S : ℝ) ∧
    stateCoord j z * (FloquetV45.S : ℝ) < ((FloquetV45.atV T j.val).2 : ℝ)}

private theorem scale_pos : (0:ℝ) < (FloquetV45.S:ℝ) := by
  exact_mod_cast (show (0:ℤ) < FloquetV45.S by decide)

private theorem coord_continuous (j : Fin 3) :
    Continuous (fun z : State => stateCoord j z * (FloquetV45.S:ℝ)) := by
  fin_cases j <;> simp [stateCoord] <;> fun_prop

theorem strictTube_open (T : FloquetV45.Vec) : IsOpen (StrictTube T) := by
  have he : StrictTube T = ⋂ j : Fin 3,
      {z : State | ((FloquetV45.atV T j.val).1:ℝ) < stateCoord j z * (FloquetV45.S:ℝ)} ∩
      {z : State | stateCoord j z * (FloquetV45.S:ℝ) < ((FloquetV45.atV T j.val).2:ℝ)} := by
    ext z
    simp [StrictTube]
  rw [he]
  exact isOpen_iInter_of_finite (fun j =>
    (isOpen_lt continuous_const (coord_continuous j)).inter
      (isOpen_lt (coord_continuous j) continuous_const))

private theorem strict_state {T : FloquetV45.Vec} {z : State} (h : z ∈ StrictTube T) :
    StateRel T z := by
  have hj (j : Fin 3) : Contains FloquetV45.S (FloquetV45.atV T j.val) (stateCoord j z) :=
    ⟨le_of_lt (h j).1, le_of_lt (h j).2⟩
  exact ⟨hj 0, hj 1, hj 2⟩

private theorem state_coord {T : FloquetV45.Vec} {z : State} (h : StateRel T z)
    (j : Fin 3) : Contains FloquetV45.S (FloquetV45.atV T j.val) (stateCoord j z) := by
  fin_cases j
  · exact h.1
  · exact h.2.1
  · exact h.2.2

private theorem coord_deriv {α : ℝ → State} {r x : ℝ}
    (h : HasDerivAt α (stateField r (α x)) x) (j : Fin 3) :
    HasDerivAt (fun y => stateCoord j (α y)) (stateCoord j (stateField r (α x))) x := by
  fin_cases j
  · exact h.fst
  · exact h.snd.fst
  · exact h.snd.snd

def boundI (G : FloquetV45.Vec) (j : Fin 3) : ℤ :=
  max |(FloquetV45.atV G j.val).1| |(FloquetV45.atV G j.val).2|

def TubeMargin (C T G : FloquetV45.Vec) (H : Iv) : Prop :=
  ∀ j : Fin 3,
    (FloquetV45.atV T j.val).1 * FloquetV45.S + boundI G j * H.2 <
      (FloquetV45.atV C j.val).1 * FloquetV45.S ∧
    (FloquetV45.atV C j.val).2 * FloquetV45.S + boundI G j * H.2 <
      (FloquetV45.atV T j.val).2 * FloquetV45.S

theorem rangeCheck_sound (X : FloquetV45.Vec) (h : FloquetTube.rangeCheck X) :
    TanhRange X := by
  simpa only [FloquetTube.rangeCheck, FloquetTube.iabs, ← abs_eq_max_neg, TanhRange] using h

theorem marginCheck_sound (C T G : FloquetV45.Vec) (H : Iv)
    (h : FloquetTube.marginCheck C T G H) : TubeMargin C T G H := by
  intro j
  fin_cases j
  · simpa [FloquetTube.marginCheck, FloquetTube.marginAt, FloquetTube.bound,
      FloquetTube.iabs, boundI, abs_eq_max_neg] using h.1
  · simpa [FloquetTube.marginCheck, FloquetTube.marginAt, FloquetTube.bound,
      FloquetTube.iabs, boundI, abs_eq_max_neg] using h.2.1
  · simpa [FloquetTube.marginCheck, FloquetTube.marginAt, FloquetTube.bound,
      FloquetTube.iabs, boundI, abs_eq_max_neg] using h.2.2

private theorem boundI_nonneg (G : FloquetV45.Vec) (j : Fin 3) : 0 ≤ boundI G j :=
  (abs_nonneg _).trans (le_max_left _ _)

private theorem state_abs_bound {G : FloquetV45.Vec} {z : State} (h : StateRel G z)
    (j : Fin 3) : |stateCoord j z| ≤ (boundI G j:ℝ) / (FloquetV45.S:ℝ) := by
  have hc := state_coord h j
  apply (le_div_iff₀ scale_pos).2
  calc
    |stateCoord j z| * (FloquetV45.S:ℝ) = |stateCoord j z * (FloquetV45.S:ℝ)| := by
      rw [abs_mul, abs_of_pos scale_pos]
    _ ≤ (boundI G j:ℝ) := by
      rw [abs_le]
      have hl : -(boundI G j:ℝ) ≤ ((FloquetV45.atV G j.val).1:ℝ) := by
        exact_mod_cast neg_le_of_abs_le (le_max_left
          |(FloquetV45.atV G j.val).1| |(FloquetV45.atV G j.val).2|)
      have hu : ((FloquetV45.atV G j.val).2:ℝ) ≤ (boundI G j:ℝ) := by
        exact_mod_cast (le_abs_self (FloquetV45.atV G j.val).2).trans
          (le_max_right |(FloquetV45.atV G j.val).1| |(FloquetV45.atV G j.val).2|)
      exact ⟨hl.trans hc.1, hc.2.trans hu⟩

private theorem margin_real {C T G : FloquetV45.Vec} {H : Iv} {d : ℝ}
    (hm : TubeMargin C T G H) (hh : Contains FloquetV45.S H d) (hd : 0 ≤ d)
    (j : Fin 3) :
    ((FloquetV45.atV T j.val).1:ℝ) <
      ((FloquetV45.atV C j.val).1:ℝ) - (boundI G j:ℝ)*d ∧
    ((FloquetV45.atV C j.val).2:ℝ) + (boundI G j:ℝ)*d <
      ((FloquetV45.atV T j.val).2:ℝ) := by
  have hl : ((FloquetV45.atV T j.val).1:ℝ) * (FloquetV45.S:ℝ) +
      (boundI G j:ℝ) * (H.2:ℝ) <
      ((FloquetV45.atV C j.val).1:ℝ) * (FloquetV45.S:ℝ) := by
    exact_mod_cast (hm j).1
  have hu : ((FloquetV45.atV C j.val).2:ℝ) * (FloquetV45.S:ℝ) +
      (boundI G j:ℝ) * (H.2:ℝ) <
      ((FloquetV45.atV T j.val).2:ℝ) * (FloquetV45.S:ℝ) := by
    exact_mod_cast (hm j).2
  have hb : (0:ℝ) ≤ (boundI G j:ℝ) := by exact_mod_cast boundI_nonneg G j
  have hh' := mul_le_mul_of_nonneg_left hh.2 hb
  constructor
  · apply (mul_lt_mul_iff_left₀ scale_pos).mp
    nlinarith only [hl, hh']
  · apply (mul_lt_mul_iff_left₀ scale_pos).mp
    nlinarith only [hu, hh']

theorem tube_invariance (C T G : FloquetV45.Vec) (H : Iv) (r : ℝ)
    (α : ℝ → State) {s : Set ℝ} (hs : IsOpen s) {a b : ℝ}
    (hab : a ≤ b) (hsub : Set.Icc a b ⊆ s)
    (hα : ∀ x ∈ s, HasDerivAt α (stateField r (α x)) x)
    (hc : StateRel C (α a)) (hh : Contains FloquetV45.S H (b-a))
    (hm : TubeMargin C T G H)
    (hG : ∀ z, StateRel T z → StateRel G (stateField r z)) :
    ∀ x ∈ Set.Icc a b, StateRel T (α x) := by
  have hmar := fun j => margin_real hm hh (sub_nonneg.mpr hab) j
  have hαc : ContinuousOn α s := fun x hx => (hα x hx).continuousAt.continuousWithinAt
  have hU : IsOpen (s ∩ α ⁻¹' StrictTube T) :=
    hαc.isOpen_inter_preimage hs (strictTube_open T)
  have hstart : α a ∈ StrictTube T := by
    intro j
    have hc' := state_coord hc j
    have hb : (0:ℝ) ≤ (boundI G j:ℝ) * (b-a) := mul_nonneg
      (by exact_mod_cast boundI_nonneg G j) (sub_nonneg.mpr hab)
    exact ⟨by linarith only [(hmar j).1, hc'.1, hb],
      by linarith only [(hmar j).2, hc'.2, hb]⟩
  have good : ∀ x ∈ Set.Icc a b, α x ∈ StrictTube T := by
    intro x hx
    by_contra hn
    have hbad : (Set.Icc a b \ (s ∩ α ⁻¹' StrictTube T)).Nonempty :=
      ⟨x, hx, fun h => hn h.2⟩
    obtain ⟨c, hcmin, hleast⟩ := (isCompact_Icc.diff hU).exists_isLeast hbad
    have stay : ∀ y ∈ Set.Ico a c, α y ∈ StrictTube T := by
      intro y hy
      by_contra hy'
      have hybad : y ∈ Set.Icc a b \ (s ∩ α ⁻¹' StrictTube T) :=
        ⟨⟨hy.1, (le_of_lt hy.2).trans hcmin.1.2⟩, fun h => hy' h.2⟩
      exact (not_lt_of_ge (hleast hybad)) hy.2
    have hcgood : α c ∈ StrictTube T := by
      intro j
      let f : ℝ → ℝ := fun y => stateCoord j (α y)
      let f' : ℝ → ℝ := fun y => stateCoord j (stateField r (α y))
      let M : ℝ := (boundI G j:ℝ) / (FloquetV45.S:ℝ)
      have hdf : ∀ y ∈ Set.Icc a c, HasDerivAt f (f' y) y := by
        intro y hy
        exact coord_deriv (hα y (hsub ⟨hy.1, hy.2.trans hcmin.1.2⟩)) j
      have hbound : ∀ y ∈ Set.Ico a c, ‖f' y‖ ≤ M := by
        intro y hy
        rw [Real.norm_eq_abs]
        exact state_abs_bound (hG _ (strict_state (stay y hy))) j
      have hdiff := norm_image_sub_le_of_norm_deriv_right_le_segment
        (fun y hy => (hdf y hy).continuousAt.continuousWithinAt)
        (fun y hy => (hdf y ⟨hy.1, le_of_lt hy.2⟩).hasDerivWithinAt) hbound
        c ⟨hcmin.1.1, le_rfl⟩
      rw [Real.norm_eq_abs] at hdiff
      have hscaled : |(f c - f a) * (FloquetV45.S:ℝ)| ≤ (boundI G j:ℝ)*(b-a) := by
        rw [abs_mul, abs_of_pos scale_pos]
        calc
          |f c - f a| * (FloquetV45.S:ℝ) ≤ (M * (c-a)) * (FloquetV45.S:ℝ) :=
            mul_le_mul_of_nonneg_right hdiff (le_of_lt scale_pos)
          _ = (boundI G j:ℝ) * (c-a) := by
            dsimp [M]
            field_simp [ne_of_gt scale_pos] <;> ring
          _ ≤ (boundI G j:ℝ) * (b-a) :=
            mul_le_mul_of_nonneg_left (sub_le_sub_right hcmin.1.2 a)
              (by exact_mod_cast boundI_nonneg G j)
      have hca := state_coord hc j
      rw [abs_le] at hscaled
      exact ⟨by dsimp [f] at hscaled; nlinarith only [(hmar j).1, hca.1, hscaled.1],
        by dsimp [f] at hscaled; nlinarith only [(hmar j).2, hca.2, hscaled.2]⟩
    exact hcmin.2 ⟨hsub hcmin.1, hcgood⟩
  exact fun x hx => strict_state (good x hx)

theorem wall_tube_invariance (C T G : FloquetV45.Vec) (H : Iv)
    (α : ℝ → State) {s : Set ℝ} (hs : IsOpen s) {a b : ℝ}
    (hab : a ≤ b) (hsub : Set.Icc a b ⊆ s)
    (hα : ∀ x ∈ s, HasDerivAt α (stateField wall (α x)) x)
    (hc : StateRel C (α a)) (hh : Contains FloquetV45.S H (b-a))
    (hm : TubeMargin C T G H) (ht : TanhRange T)
    (hfield : FloquetV45.field T FloquetV45.wallR = G) :
    ∀ x ∈ Set.Icc a b, StateRel T (α x) := by
  apply tube_invariance C T G H wall α hs hab hsub hα hc hh hm
  intro z hz
  have hf := wall_field_sound T z.1 z.2.1 z.2.2 hz.1 hz.2.1 hz.2.2
    ht.1 ht.2.1 ht.2.2.1 ht.2.2.2
  rw [hfield] at hf
  exact hf

theorem wall_row_state_sound (A D : FloquetV45.Jet)
    (C T G E M : FloquetV45.Vec) (H : Iv) (α : ℝ → State)
    {s : Set ℝ} (hs : IsOpen s) {a b : ℝ} (hab : a < b) (hsub : Set.Icc a b ⊆ s)
    (hα : ∀ x ∈ s, HasDerivAt α (stateField wall (α x)) x)
    (hc : StateRel C (α a)) (hh : Contains FloquetV45.S H (b-a))
    (hm : TubeMargin C T G H) (hcr : TanhRange C) (htr : TanhRange T)
    (hfield : FloquetV45.field T FloquetV45.wallR = G)
    (hAi : FloquetV45.jetInit A C 24 false = true)
    (hDi : FloquetV45.jetInit D T 24 true = true)
    (hAs : ∀ k < 24, FloquetV45.jetStep A FloquetV45.wallR false k = true)
    (hDs : ∀ k < 24, FloquetV45.jetStep D FloquetV45.wallR true k = true)
    (hrem : FloquetV45.coeffs D 24 = M)
    (hend : FloquetV45.hornerV (((List.range 24).map (FloquetV45.coeffs A)) ++ [M]) H = E) :
    StateRel E (α b) := by
  have hseg : Set.uIcc a b ⊆ s := by simpa only [Set.uIcc_of_le (le_of_lt hab)] using hsub
  have ht := wall_tube_invariance C T G H α hs (le_of_lt hab) hsub hα hc hh hm htr hfield
  have ht' : ∀ x ∈ Set.uIcc a b, StateRel T (α x) := by
    simpa only [Set.uIcc_of_le (le_of_lt hab)] using ht
  have h := checked_state_step A D FloquetV45.wallR wall C T H α hs
    (ne_of_lt hab) hseg hα wall_certificate hh hc ht' hcr htr hAi hDi hAs hDs
  rw [hrem, hend] at h
  exact ⟨h 0, h 1, h 2⟩

theorem wall_center_step_sound (A D : FloquetV45.Jet)
    (X C T G E M : FloquetV45.Vec) (H : Iv) (α : ℝ → State)
    {s : Set ℝ} (hs : IsOpen s) {a b : ℝ} (hab : a < b) (hsub : Set.Icc a b ⊆ s)
    (hα : ∀ x ∈ s, HasDerivAt α (stateField wall (α x)) x)
    (hx : StateRel X (α a)) (hc : StateRel C (α a))
    (hh : Contains FloquetV45.S H (b-a))
    (hm : FloquetTube.marginCheck X T G H)
    (hcr : FloquetTube.rangeCheck C) (htr : FloquetTube.rangeCheck T)
    (hfield : FloquetV45.field T FloquetV45.wallR = G)
    (hAi : FloquetV45.jetInit A C 24 false = true)
    (hDi : FloquetV45.jetInit D T 24 true = true)
    (hAs : ∀ k < 24, FloquetV45.jetStep A FloquetV45.wallR false k = true)
    (hDs : ∀ k < 24, FloquetV45.jetStep D FloquetV45.wallR true k = true)
    (hrem : FloquetV45.coeffs D 24 = M)
    (hend : FloquetV45.hornerV (((List.range 24).map (FloquetV45.coeffs A)) ++ [M]) H = E) :
    StateRel E (α b) := by
  have hseg : Set.uIcc a b ⊆ s := by simpa only [Set.uIcc_of_le (le_of_lt hab)] using hsub
  have ht := wall_tube_invariance X T G H α hs (le_of_lt hab) hsub hα hx hh
    (marginCheck_sound X T G H hm) (rangeCheck_sound T htr) hfield
  have ht' : ∀ x ∈ Set.uIcc a b, StateRel T (α x) := by
    simpa only [Set.uIcc_of_le (le_of_lt hab)] using ht
  have h := checked_state_step A D FloquetV45.wallR wall C T H α hs
    (ne_of_lt hab) hseg hα wall_certificate hh hc ht' (rangeCheck_sound C hcr)
    (rangeCheck_sound T htr) hAi hDi hAs hDs
  rw [hrem, hend] at h
  exact ⟨h 0, h 1, h 2⟩

#print axioms strictTube_open
#print axioms rangeCheck_sound
#print axioms marginCheck_sound
#print axioms tube_invariance
#print axioms wall_tube_invariance
#print axioms wall_row_state_sound
#print axioms wall_center_step_sound
end
end FloquetBridge
end
