module
public import MatrixTaylor
public import Mathlib.Analysis.ODE.Gronwall

@[expose] public section


/-! Gronwall bounds for the actual variational equation. -/
namespace FloquetBridge

noncomputable section

theorem linear_deviation_bound {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
    (J : ℝ → E →L[ℝ] E) (u : ℝ → E) (v : E) {a b L : ℝ} (hL : 0 ≤ L)
    (hv : ‖v‖ ≤ 1) (hu0 : u a = v)
    (hu : ∀ x ∈ Set.Icc a b, HasDerivAt u (J x (u x)) x)
    (hJ : ∀ x ∈ Set.Icc a b, ‖J x‖ ≤ L) :
    ∀ x ∈ Set.Icc a b, ‖u x - v‖ ≤ Real.exp (L * (x-a)) - 1 := by
  let w : ℝ → E := fun x => u x - v
  have hw : ∀ x ∈ Set.Icc a b, HasDerivAt w (J x (u x)) x := by
    intro x hx
    change HasDerivAt (fun y => u y - v) (J x (u x)) x
    convert (hu x hx).sub (hasDerivAt_const x v) using 1 <;> first | rfl | simp
  have hd : ∀ x ∈ Set.Ico a b, ‖J x (u x)‖ ≤ L * ‖w x‖ + L := by
    intro x hx
    have hx' : x ∈ Set.Icc a b := ⟨hx.1, le_of_lt hx.2⟩
    have hn : ‖u x‖ ≤ ‖w x‖ + 1 := calc
      ‖u x‖ = ‖w x + v‖ := by simp [w]
      _ ≤ ‖w x‖ + ‖v‖ := norm_add_le _ _
      _ ≤ _ := add_le_add_right hv _
    calc
      ‖J x (u x)‖ ≤ ‖J x‖ * ‖u x‖ := (J x).le_opNorm _
      _ ≤ L * (‖w x‖ + 1) :=
        mul_le_mul (hJ x hx') hn (norm_nonneg _) hL
      _ = _ := by ring
  have hb := norm_le_gronwallBound_of_norm_deriv_right_le
    (f := w) (f' := fun x => J x (u x)) (δ := 0) (K := L) (ε := L) (a := a) (b := b)
    (fun x hx => (hw x hx).continuousAt.continuousWithinAt)
    (fun x hx => (hw x ⟨hx.1, le_of_lt hx.2⟩).hasDerivWithinAt)
    (by simp [w, hu0]) hd
  have he (d : ℝ) : gronwallBound 0 L L d = Real.exp (L*d) - 1 := by
    by_cases h : L = 0
    · simp [h, gronwallBound_K0]
    · simp [gronwallBound_of_K_ne_0 h, h]
  intro x hx
  simpa only [w, he] using hb x hx

theorem jacMap_norm_le (M : RMat3) {L : ℝ} (hL : 0 ≤ L)
    (hM : ∀ a, ∑ b, |M a b| ≤ L) : ‖jacMap M‖ ≤ L := by
  apply ContinuousLinearMap.opNorm_le_bound _ hL
  intro v
  apply (pi_norm_le_iff_of_nonneg (mul_nonneg hL (norm_nonneg _))).2
  intro a
  rw [jacMap_apply, Real.norm_eq_abs]
  calc
    |∑ b, M a b * v b| ≤ ∑ b, |M a b * v b| := Finset.abs_sum_le_sum_abs _ _
    _ ≤ (∑ b, |M a b|) * ‖v‖ := by
      rw [Finset.sum_mul]
      apply Finset.sum_le_sum
      intro b _
      rw [abs_mul]
      exact mul_le_mul_of_nonneg_left
        (by simpa only [Real.norm_eq_abs] using norm_le_pi_norm v b) (abs_nonneg _)
    _ ≤ L * ‖v‖ := mul_le_mul_of_nonneg_right (hM a) (norm_nonneg _)

private theorem scale_positive : (0:ℝ) < (FloquetV45.S:ℝ) := by
  exact_mod_cast (show (0:ℤ) < FloquetV45.S by decide)

theorem magnitude_sound {I : Iv} {x : ℝ} (h : Contains FloquetV45.S I x) :
    |x| ≤ (FloquetV45.mag I:ℝ) / (FloquetV45.S:ℝ) := by
  have hl : -FloquetV45.mag I ≤ I.1 := by
    unfold FloquetV45.mag
    omega
  have hu : I.2 ≤ FloquetV45.mag I := by
    unfold FloquetV45.mag
    omega
  have hl' : -(FloquetV45.mag I:ℝ) ≤ (I.1:ℝ) := by exact_mod_cast hl
  have hu' : (I.2:ℝ) ≤ (FloquetV45.mag I:ℝ) := by exact_mod_cast hu
  apply (le_div_iff₀ scale_positive).2
  rw [← abs_of_pos scale_positive, ← abs_mul, abs_le]
  exact ⟨hl'.trans h.1, h.2.trans hu'⟩

private def rowMag (r : FloquetV45.Vec) : ℤ :=
  r.foldl (fun n x => n + FloquetV45.mag x) 0

private theorem rowMagnitude {r : FloquetV45.Vec} (v : Vec3)
    (hr : VecRel r [v 0, v 1, v 2]) :
    (∑ j, |v j|) ≤ (rowMag r:ℝ) / (FloquetV45.S:ℝ) := by
  cases hr with
  | cons h0 ht =>
    cases ht with
    | cons h1 ht =>
      cases ht with
      | cons h2 ht =>
        cases ht
        have h0' := (le_div_iff₀ scale_positive).mp (magnitude_sound h0)
        have h1' := (le_div_iff₀ scale_positive).mp (magnitude_sound h1)
        have h2' := (le_div_iff₀ scale_positive).mp (magnitude_sound h2)
        apply (le_div_iff₀ scale_positive).2
        simp only [Fin.sum_univ_three, rowMag, List.foldl_cons, List.foldl_nil,
          zero_add, Int.cast_add] 
        linarith only [h0', h1', h2']

private theorem rowMag_le_norm (a b c : FloquetV45.Vec) :
    rowMag a ≤ FloquetV45.rowNorm [a,b,c] ∧
    rowMag b ≤ FloquetV45.rowNorm [a,b,c] ∧
    rowMag c ≤ FloquetV45.rowNorm [a,b,c] := by
  change rowMag a ≤ max (max (max 0 (rowMag a)) (rowMag b)) (rowMag c) ∧
    rowMag b ≤ max (max (max 0 (rowMag a)) (rowMag b)) (rowMag c) ∧
    rowMag c ≤ max (max (max 0 (rowMag a)) (rowMag b)) (rowMag c)
  omega

theorem rowNorm_sound {Q : FloquetV45.Mat} (M : RMat3)
    (h : MatRel Q (matrixList M)) :
    ∀ a, (∑ b, |M a b|) ≤ (FloquetV45.rowNorm Q:ℝ) / (FloquetV45.S:ℝ) := by
  change List.Forall₂ VecRel Q
    [[M 0 0, M 0 1, M 0 2], [M 1 0, M 1 1, M 1 2], [M 2 0, M 2 1, M 2 2]] at h
  cases h with
  | cons h0 ht =>
    cases ht with
    | cons h1 ht =>
      cases ht with
      | cons h2 ht =>
        cases ht
        rename_i r0 r1 r2
        have hn := rowMag_le_norm r0 r1 r2
        have h0' : (∑ j, |M 0 j|) ≤ (FloquetV45.rowNorm [r0,r1,r2]:ℝ) /
            (FloquetV45.S:ℝ) := (rowMagnitude (M 0) h0).trans
          (div_le_div_of_nonneg_right (by exact_mod_cast hn.1) (le_of_lt scale_positive))
        have h1' : (∑ j, |M 1 j|) ≤ (FloquetV45.rowNorm [r0,r1,r2]:ℝ) /
            (FloquetV45.S:ℝ) := (rowMagnitude (M 1) h1).trans
          (div_le_div_of_nonneg_right (by exact_mod_cast hn.2.1) (le_of_lt scale_positive))
        have h2' : (∑ j, |M 2 j|) ≤ (FloquetV45.rowNorm [r0,r1,r2]:ℝ) /
            (FloquetV45.S:ℝ) := (rowMagnitude (M 2) h2).trans
          (div_le_div_of_nonneg_right (by exact_mod_cast hn.2.2) (le_of_lt scale_positive))
        intro a
        fin_cases a
        · exact h0'
        · exact h1'
        · exact h2'

theorem jacMap_rowNorm_le {Q : FloquetV45.Mat} {M : RMat3}
    (h : MatRel Q (matrixList M)) :
    ‖jacMap M‖ ≤ (FloquetV45.rowNorm Q:ℝ) / (FloquetV45.S:ℝ) := by
  have hn : 0 ≤ (FloquetV45.rowNorm Q:ℝ) / (FloquetV45.S:ℝ) := by
    have h' := rowNorm_sound M h 0
    exact (Finset.sum_nonneg (fun j _ => abs_nonneg (M 0 j))).trans h'
  exact jacMap_norm_le M hn (rowNorm_sound M h)

#print axioms linear_deviation_bound
#print axioms jacMap_norm_le
#print axioms magnitude_sound
#print axioms rowNorm_sound
#print axioms jacMap_rowNorm_le
end
end FloquetBridge
end
