module
public import VariationBounds
public import IntervalHyperbolic

@[expose] public section


/-! The V45 matrix remainder enclosure follows from the real variational
equation and the checked exponential bound. -/
namespace FloquetBridge

noncomputable section
open scoped BigOperators

private theorem spos : (0:ℝ) < (FloquetV45.S:ℝ) := by
  exact_mod_cast (show (0:ℤ) < FloquetV45.S by decide)

theorem fundamental_entry_deviation (A : Fin 3 → Fin 3 → ℝ → ℝ)
    (J : ℝ → RMat3) {a b L : ℝ} (hL : 0 ≤ L)
    (hA : ∀ i j x, x ∈ Set.Icc a b → HasDerivAt (A i j)
      (∑ l, J x i l * A l j x) x)
    (h0 : ∀ i j, A i j a = if i = j then 1 else 0)
    (hJ : ∀ x ∈ Set.Icc a b, ‖jacMap (J x)‖ ≤ L) :
    ∀ x ∈ Set.Icc a b, ∀ i j,
      |A i j x - (if i = j then 1 else 0)| ≤ Real.exp (L*(x-a)) - 1 := by
  intro x hx i j
  let v : Vec3 := fun l => if l = j then 1 else 0
  let u : ℝ → Vec3 := fun y l => A l j y
  have hv : ‖v‖ ≤ 1 := by
    apply (pi_norm_le_iff_of_nonneg (by norm_num : (0:ℝ) ≤ 1)).2
    intro l
    by_cases hl : l = j <;> simp [v, hl]
  have hu0 : u a = v := by funext l; exact h0 l j
  have hu : ∀ y ∈ Set.Icc a b, HasDerivAt u (jacMap (J y) (u y)) y := by
    intro y hy
    apply hasDerivAt_pi.mpr
    intro l
    simpa only [jacMap_apply, u] using hA l j y hy
  have hb := linear_deviation_bound (fun y => jacMap (J y)) u v hL hv hu0 hu hJ x hx
  have hi := (norm_le_pi_norm (u x - v) i).trans hb
  simpa only [u, v, Pi.sub_apply, Real.norm_eq_abs] using hi

private theorem matrix_intervals (I : Fin 3 → Fin 3 → Iv) (M : RMat3)
    (h : ∀ i j, Contains FloquetV45.S (I i j) (M i j)) :
    MatRel [[I 0 0,I 0 1,I 0 2],[I 1 0,I 1 1,I 1 2],[I 2 0,I 2 1,I 2 2]] (matrixList M) :=
  .cons (.cons (h 0 0) (.cons (h 0 1) (.cons (h 0 2) .nil)))
    (.cons (.cons (h 1 0) (.cons (h 1 1) (.cons (h 1 2) .nil)))
      (.cons (.cons (h 2 0) (.cons (h 2 1) (.cons (h 2 2) .nil))) .nil))

def remainderMatrix (E : Iv) : FloquetV45.Mat :=
  FloquetV45.ma FloquetV45.eye
    (List.replicate 3 (List.replicate 3 (FloquetV45.sym (E.2-FloquetV45.S))))

theorem remainderMatrix_sound (A : Fin 3 → Fin 3 → ℝ → ℝ) (J : ℝ → RMat3)
    {a b : ℝ} (L : ℤ) (E : Iv) (hL : 0 ≤ L)
    (hA : ∀ i j x, x ∈ Set.Icc a b → HasDerivAt (A i j)
      (∑ l, J x i l * A l j x) x)
    (h0 : ∀ i j, A i j a = if i = j then 1 else 0)
    (hJ : ∀ x ∈ Set.Icc a b, ‖jacMap (J x)‖ ≤ (L:ℝ)/(FloquetV45.S:ℝ))
    (hE : Contains FloquetV45.S E
      (Real.exp (((L:ℝ)/(FloquetV45.S:ℝ))*(b-a)))) :
    ∀ y : Fin 3 → Fin 3 → ℝ, (∀ i j, y i j ∈ Set.Icc a b) →
      MatRel (remainderMatrix E) (matrixList (fun i j => A i j (y i j))) := by
  have hL' : (0:ℝ) ≤ (L:ℝ)/(FloquetV45.S:ℝ) :=
    div_nonneg (by exact_mod_cast hL) spos.le
  intro y hy
  let I : Fin 3 → Fin 3 → Iv := fun i j =>
    FloquetV45.add (FloquetV45.q (if i = j then 1 else 0))
      (FloquetV45.sym (E.2-FloquetV45.S))
  have hi (i j : Fin 3) : Contains FloquetV45.S (I i j) (A i j (y i j)) := by
    have hd := fundamental_entry_deviation A J hL' hA h0 hJ (y i j) (hy i j) i j
    have he : Real.exp ((L:ℝ) / (FloquetV45.S:ℝ) * (y i j-a)) ≤
        Real.exp ((L:ℝ) / (FloquetV45.S:ℝ) * (b-a)) :=
      Real.exp_le_exp.mpr (mul_le_mul_of_nonneg_left (sub_le_sub_right (hy i j).2 a) hL')
    have hs : |A i j (y i j) - (if i = j then 1 else 0)| *
        (FloquetV45.S:ℝ) ≤ (E.2:ℝ) - (FloquetV45.S:ℝ) := by
      have hb := (mul_le_mul_of_nonneg_right (hd.trans (sub_le_sub_right he 1)) spos.le)
      nlinarith only [hb, hE.2]
    have hs' : Contains FloquetV45.S (FloquetV45.sym (E.2-FloquetV45.S))
        (A i j (y i j) - (if i = j then 1 else 0)) := by
      unfold Contains FloquetV45.sym
      push_cast
      have ha := (abs_le.mp (show |(A i j (y i j) - (if i = j then 1 else 0)) *
        (FloquetV45.S:ℝ)| ≤ (E.2:ℝ) - (FloquetV45.S:ℝ) by
          rwa [abs_mul, abs_of_pos spos]))
      constructor <;> linarith only [ha.1, ha.2]
    have hq : Contains FloquetV45.S (FloquetV45.q (if i = j then 1 else 0))
        (if i = j then 1 else 0) := by
      by_cases h : i = j <;> simp [h, Contains, FloquetV45.q]
    have hadd := addI_sound hq hs'
    change Contains FloquetV45.S
      (addI (FloquetV45.q (if i = j then 1 else 0)) (FloquetV45.sym (E.2-FloquetV45.S))) _
    simpa only [I, sub_add_cancel, add_sub_cancel_left, add_sub_cancel] using hadd
  have heq : remainderMatrix E =
      [[I 0 0,I 0 1,I 0 2],[I 1 0,I 1 1,I 1 2],[I 2 0,I 2 1,I 2 2]] := rfl
  rw [heq]
  exact matrix_intervals I _ hi

theorem exp_step_sound (L : ℤ) (H : Iv) (d : ℝ)
    (hh : Contains FloquetV45.S H d)
    (hl : |(FloquetV45.mul (FloquetV45.pt L) H).1| ≤ (FloquetV45.S/2)*2^32)
    (hu : |(FloquetV45.mul (FloquetV45.pt L) H).2| ≤ (FloquetV45.S/2)*2^32) :
    Contains FloquetV45.S (FloquetV45.expI (FloquetV45.mul (FloquetV45.pt L) H))
      (Real.exp (((L:ℝ)/(FloquetV45.S:ℝ))*d)) := by
  have hp : Contains FloquetV45.S (FloquetV45.pt L) ((L:ℝ)/(FloquetV45.S:ℝ)) := by
    unfold Contains FloquetV45.pt
    rw [div_mul_cancel₀ _ (ne_of_gt spos)]
    exact ⟨le_rfl, le_rfl⟩
  exact expI_sound (mulI_sound (by decide : 0 < FloquetV45.S) hp hh) hl hu

#print axioms fundamental_entry_deviation
#print axioms remainderMatrix_sound
#print axioms exp_step_sound
end
end FloquetBridge
end
