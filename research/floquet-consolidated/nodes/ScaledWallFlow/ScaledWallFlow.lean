module
public import ShortFlow
public import TubeCertification
public import VariationBounds

@[expose] public section


/-! Existence of a wall trajectory from a rectangular field bound. -/
namespace FloquetBridge

noncomputable section
open Set Metric
open scoped NNReal

def scaledPoint (y : State) (w v : Vec3) : State :=
  (y.1 + w 0 * v 0, y.2.1 + w 1 * v 1, y.2.2 + w 2 * v 2)

def scaledField (r : ℝ) (y : State) (w v : Vec3) : Vec3 :=
  fun i => stateCoord i (stateField r (scaledPoint y w v)) / w i

theorem scaledField_contDiff (r : ℝ) (y : State) (w : Vec3) :
    ContDiff ℝ 1 (scaledField r y w) := by
  have hp : ContDiff ℝ 1 (scaledPoint y w) := by
    unfold scaledPoint
    fun_prop
  have hf := (stateField_contDiff r : ContDiff ℝ 1 (stateField r)).comp hp
  apply contDiff_pi.mpr
  intro i
  fin_cases i
  · exact hf.fst.div_const _
  · exact hf.snd.fst.div_const _
  · exact hf.snd.snd.div_const _

theorem scaledPoint_deriv (r : ℝ) (y : State) (w : Vec3) (hw : ∀ i, 0 < w i)
    (v : ℝ → Vec3) {t : ℝ} (hv : HasDerivAt v (scaledField r y w (v t)) t) :
    HasDerivAt (fun x => scaledPoint y w (v x))
      (stateField r (scaledPoint y w (v t))) t := by
  have he (i : Fin 3) : w i * scaledField r y w (v t) i =
      stateCoord i (stateField r (scaledPoint y w (v t))) := by
    unfold scaledField
    field_simp [ne_of_gt (hw i)]
  have hd (i : Fin 3) : HasDerivAt (fun x => stateCoord i (scaledPoint y w (v x)))
      (stateCoord i (stateField r (scaledPoint y w (v t)))) t := by
    fin_cases i
    · change HasDerivAt (fun x => y.1 + w 0 * v x 0) (stateField r (scaledPoint y w (v t))).1 t
      have he0 : w 0 * scaledField r y w (v t) 0 = (stateField r (scaledPoint y w (v t))).1 :=
        by simpa [stateCoord] using he 0
      rw [← he0, ← zero_add (w 0 * scaledField r y w (v t) 0)]
      exact (hasDerivAt_const t y.1).add ((hasDerivAt_pi.mp hv 0).const_mul (w 0))
    · change HasDerivAt (fun x => y.2.1 + w 1 * v x 1) (stateField r (scaledPoint y w (v t))).2.1 t
      have he1 : w 1 * scaledField r y w (v t) 1 = (stateField r (scaledPoint y w (v t))).2.1 :=
        by simpa [stateCoord] using he 1
      rw [← he1, ← zero_add (w 1 * scaledField r y w (v t) 1)]
      exact (hasDerivAt_const t y.2.1).add ((hasDerivAt_pi.mp hv 1).const_mul (w 1))
    · change HasDerivAt (fun x => y.2.2 + w 2 * v x 2) (stateField r (scaledPoint y w (v t))).2.2 t
      have he2 : w 2 * scaledField r y w (v t) 2 = (stateField r (scaledPoint y w (v t))).2.2 :=
        by simpa [stateCoord] using he 2
      rw [← he2, ← zero_add (w 2 * scaledField r y w (v t) 2)]
      exact (hasDerivAt_const t y.2.2).add ((hasDerivAt_pi.mp hv 2).const_mul (w 2))
  exact (hd 0).prodMk ((hd 1).prodMk (hd 2))

private theorem coord_bound {G : FloquetV45.Vec} {z : State} (hz : StateRel G z)
    (i : Fin 3) : |stateCoord i z| ≤ (boundI G i:ℝ)/(FloquetV45.S:ℝ) := by
  have hc : Contains FloquetV45.S (FloquetV45.atV G i.val) (stateCoord i z) := by
    fin_cases i
    · exact hz.1
    · exact hz.2.1
    · exact hz.2.2
  simpa only [boundI, FloquetV45.mag, abs_eq_max_neg] using magnitude_sound hc

theorem wall_solution_on_box (y : State) (w : Vec3) (hw : ∀ i, 0 < w i)
    (T G : FloquetV45.Vec) (htr : FloquetTube.rangeCheck T)
    (hfield : FloquetV45.field T FloquetV45.wallR = G)
    (hbox : ∀ v ∈ closedBall (0:Vec3) 1, StateRel T (scaledPoint y w v))
    {a b : ℝ} (hab : a < b) (L : ℝ≥0)
    (hbound : ∀ i, (boundI G i:ℝ)/(FloquetV45.S:ℝ) ≤ (L:ℝ)*w i)
    (hsmall : (L:ℝ)*(b-a) < 1) :
    ∃ δ > (0:ℝ), ∃ α : ℝ → State, α a = y ∧
      ∀ t ∈ Ioo (a-δ) (b+δ), HasDerivAt α (stateField wall (α t)) t := by
  have hf (v : Vec3) (hv : v ∈ closedBall (0:Vec3) 1) :
      StateRel G (stateField wall (scaledPoint y w v)) := by
    have hz := hbox v hv
    have ht := rangeCheck_sound T htr
    have h := wall_field_sound T _ _ _ hz.1 hz.2.1 hz.2.2 ht.1 ht.2.1 ht.2.2.1 ht.2.2.2
    rw [hfield] at h
    exact h
  have hb (v : Vec3) (hv : v ∈ closedBall (0:Vec3) 1) :
      ‖scaledField wall y w v‖ ≤ (L:ℝ) := by
    apply (pi_norm_le_iff_of_nonneg L.2).2
    intro i
    rw [Real.norm_eq_abs]
    change |stateCoord i (stateField wall (scaledPoint y w v)) / w i| ≤ _
    rw [abs_div, abs_of_pos (hw i)]
    exact (div_le_iff₀ (hw i)).2 ((coord_bound (hf v hv) i).trans (hbound i))
  obtain ⟨δ, hδ, v, hv, hd⟩ := solution_on_ball (scaledField wall y w)
    (scaledField_contDiff wall y w) hab L hb hsmall
  refine ⟨δ, hδ, fun t => scaledPoint y w (v t), ?_, ?_⟩
  · simp [hv, scaledPoint]
  · intro t ht
    exact scaledPoint_deriv wall y w hw v (hd t ht)

#print axioms scaledField_contDiff
#print axioms scaledPoint_deriv
#print axioms wall_solution_on_box
end
end FloquetBridge
end
