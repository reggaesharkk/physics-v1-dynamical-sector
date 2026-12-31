module
public import ScaledWallFlow

@[expose] public section


/-! The integer tube margins yield an actual solution for every initial point. -/
namespace FloquetBridge

noncomputable section
open Set Metric
open scoped NNReal

def tubeWidth (T : FloquetV45.Vec) (y : State) (i : Fin 3) : ℝ :=
  min (stateCoord i y - ((FloquetV45.atV T i.val).1:ℝ)/(FloquetV45.S:ℝ))
      (((FloquetV45.atV T i.val).2:ℝ)/(FloquetV45.S:ℝ) - stateCoord i y)

private theorem coord_contains {X : FloquetV45.Vec} {y : State} (hy : StateRel X y)
    (i : Fin 3) : Contains FloquetV45.S (FloquetV45.atV X i.val) (stateCoord i y) := by
  fin_cases i
  · exact hy.1
  · exact hy.2.1
  · exact hy.2.2

theorem tubeWidth_gap (X T G : FloquetV45.Vec) (H : Iv) (y : State) (d : ℝ)
    (hy : StateRel X y) (hh : Contains FloquetV45.S H d) (hd : 0 ≤ d)
    (hm : FloquetTube.marginCheck X T G H) :
    (∀ i, 0 < tubeWidth T y i) ∧
      ∀ i, ((boundI G i:ℝ)/(FloquetV45.S:ℝ))*d < tubeWidth T y i := by
  have hs : (0:ℝ) < (FloquetV45.S:ℝ) := by
    exact_mod_cast (show (0:ℤ) < FloquetV45.S by decide)
  have hm' := marginCheck_sound X T G H hm
  have hb (i : Fin 3) : (0:ℝ) ≤ (boundI G i:ℝ) := by
    exact_mod_cast ((abs_nonneg _).trans (le_max_left _ _) : 0 ≤ boundI G i)
  have hg (i : Fin 3) : ((boundI G i:ℝ)/(FloquetV45.S:ℝ))*d < tubeWidth T y i := by
    have hl : ((FloquetV45.atV T i.val).1:ℝ)*(FloquetV45.S:ℝ) +
        (boundI G i:ℝ)*(H.2:ℝ) < ((FloquetV45.atV X i.val).1:ℝ)*(FloquetV45.S:ℝ) := by
      exact_mod_cast (hm' i).1
    have hu : ((FloquetV45.atV X i.val).2:ℝ)*(FloquetV45.S:ℝ) +
        (boundI G i:ℝ)*(H.2:ℝ) < ((FloquetV45.atV T i.val).2:ℝ)*(FloquetV45.S:ℝ) := by
      exact_mod_cast (hm' i).2
    have hc := coord_contains hy i
    have hmul := mul_le_mul_of_nonneg_left hh.2 (hb i)
    have hcl := mul_le_mul_of_nonneg_right hc.1 hs.le
    have hcu := mul_le_mul_of_nonneg_right hc.2 hs.le
    unfold tubeWidth
    apply lt_min
    · have hlow : ((FloquetV45.atV T i.val).1:ℝ)/(FloquetV45.S:ℝ) +
          ((boundI G i:ℝ)/(FloquetV45.S:ℝ))*d < stateCoord i y := by
        apply (mul_lt_mul_iff_left₀ hs).mp
        calc
          _ = ((FloquetV45.atV T i.val).1:ℝ) + (boundI G i:ℝ)*d := by
            field_simp
          _ < stateCoord i y * (FloquetV45.S:ℝ) := by
            apply (mul_lt_mul_iff_left₀ hs).mp
            nlinarith only [hl, hmul, hcl]
      linarith only [hlow]
    · have hhi : stateCoord i y + ((boundI G i:ℝ)/(FloquetV45.S:ℝ))*d <
          ((FloquetV45.atV T i.val).2:ℝ)/(FloquetV45.S:ℝ) := by
        apply (mul_lt_mul_iff_left₀ hs).mp
        calc
          _ = stateCoord i y * (FloquetV45.S:ℝ) + (boundI G i:ℝ)*d := by field_simp
          _ < ((FloquetV45.atV T i.val).2:ℝ)/(FloquetV45.S:ℝ) * (FloquetV45.S:ℝ) := by
            rw [div_mul_cancel₀ _ (ne_of_gt hs)]
            apply (mul_lt_mul_iff_left₀ hs).mp
            nlinarith only [hu, hmul, hcu]
      linarith only [hhi]
  exact ⟨fun i => (mul_nonneg (div_nonneg (hb i) hs.le) hd).trans_lt (hg i), hg⟩

theorem scaledPoint_in_tube (T : FloquetV45.Vec) (y : State)
    (hw : ∀ i, 0 < tubeWidth T y i) (v : Vec3) (hv : v ∈ closedBall (0:Vec3) 1) :
    StateRel T (scaledPoint y (tubeWidth T y) v) := by
  have hs : (0:ℝ) < (FloquetV45.S:ℝ) := by
    exact_mod_cast (show (0:ℤ) < FloquetV45.S by decide)
  have hv' : ‖v‖ ≤ 1 := by simpa [mem_closedBall, dist_eq_norm] using hv
  have hc (i : Fin 3) : Contains FloquetV45.S (FloquetV45.atV T i.val)
      (stateCoord i (scaledPoint y (tubeWidth T y) v)) := by
    have he : stateCoord i (scaledPoint y (tubeWidth T y) v) =
        stateCoord i y + tubeWidth T y i * v i := by fin_cases i <;> rfl
    rw [he]
    have hi : |v i| ≤ 1 := by
      simpa only [Real.norm_eq_abs] using (norm_le_pi_norm v i).trans hv'
    have hl := mul_le_mul_of_nonneg_left (abs_le.mp hi).1 (hw i).le
    have hu := mul_le_mul_of_nonneg_left (abs_le.mp hi).2 (hw i).le
    have hwl : tubeWidth T y i ≤ stateCoord i y -
        ((FloquetV45.atV T i.val).1:ℝ)/(FloquetV45.S:ℝ) := min_le_left _ _
    have hwu : tubeWidth T y i ≤
        ((FloquetV45.atV T i.val).2:ℝ)/(FloquetV45.S:ℝ) - stateCoord i y := min_le_right _ _
    have hlow : ((FloquetV45.atV T i.val).1:ℝ)/(FloquetV45.S:ℝ) ≤
        stateCoord i y + tubeWidth T y i * v i := by linarith
    have hhigh : stateCoord i y + tubeWidth T y i * v i ≤
        ((FloquetV45.atV T i.val).2:ℝ)/(FloquetV45.S:ℝ) := by linarith
    exact ⟨(div_le_iff₀ hs).mp hlow, (le_div_iff₀ hs).mp hhigh⟩
  exact ⟨hc 0, hc 1, hc 2⟩

theorem wall_solution_from_margin (X T G : FloquetV45.Vec) (H : Iv) (y : State)
    {a b : ℝ} (hab : a < b) (hy : StateRel X y)
    (hh : Contains FloquetV45.S H (b-a)) (hm : FloquetTube.marginCheck X T G H)
    (htr : FloquetTube.rangeCheck T) (hfield : FloquetV45.field T FloquetV45.wallR = G) :
    ∃ δ > (0:ℝ), ∃ α : ℝ → State, α a = y ∧
      ∀ t ∈ Ioo (a-δ) (b+δ), HasDerivAt α (stateField wall (α t)) t := by
  obtain ⟨hw, hg⟩ := tubeWidth_gap X T G H y (b-a) hy hh (sub_nonneg.mpr hab.le) hm
  have hs : (0:ℝ) < (FloquetV45.S:ℝ) := by
    exact_mod_cast (show (0:ℤ) < FloquetV45.S by decide)
  let B : Fin 3 → ℝ := fun i => (boundI G i:ℝ)/(FloquetV45.S:ℝ)
  let w := tubeWidth T y
  let m := Finset.univ.sup' Finset.univ_nonempty (fun i : Fin 3 => B i / w i)
  have hb (i : Fin 3) : 0 ≤ B i := by
    apply div_nonneg _ hs.le
    exact_mod_cast ((abs_nonneg _).trans (le_max_left _ _) : 0 ≤ boundI G i)
  have hm0 : 0 ≤ m := (div_nonneg (hb 0) (hw 0).le).trans
    (Finset.le_sup' (fun i : Fin 3 => B i / w i) (Finset.mem_univ 0))
  have hm1 : m < 1/(b-a) := by
    apply (Finset.sup'_lt_iff _).2
    intro i hi
    apply (lt_div_iff₀ (sub_pos.mpr hab)).2
    rw [div_mul_eq_mul_div]
    exact (div_lt_iff₀ (hw i)).2 (by simpa only [one_mul] using hg i)
  let L : ℝ≥0 := ⟨m, hm0⟩
  apply wall_solution_on_box y w hw T G htr hfield (scaledPoint_in_tube T y hw) hab L
  · intro i
    exact (div_le_iff₀ (hw i)).mp
      (Finset.le_sup' (fun j : Fin 3 => B j / w j) (Finset.mem_univ i))
  · exact (lt_div_iff₀ (sub_pos.mpr hab)).mp hm1

#print axioms tubeWidth_gap
#print axioms scaledPoint_in_tube
#print axioms wall_solution_from_margin
end
end FloquetBridge
end
