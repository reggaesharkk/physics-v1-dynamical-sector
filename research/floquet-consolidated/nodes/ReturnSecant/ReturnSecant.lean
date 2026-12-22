module
public import SignedReturnBounds
public import ReturnProjection
public import CertifiedSteps

@[expose] public section


/-! Finite differences at the signed section crossing. -/
namespace FloquetReturnData
open FloquetBridge FloquetV45 Set
noncomputable section

theorem signed_cap_fixed_derivative {y : State} (hy : StateRel endBox y)
    {t : ℝ} (ht : t ∈ Ioo (-capD) capD) :
    ∃ M : RMat3, HasFDerivAt (fun z => signedCap z t) (stateMatrix M) y ∧
      MatRel (remainderMatrix capE) (matrixList M) := by
  rcases le_total 0 t with h | h
  · obtain ⟨M, hd, hM, _⟩ := signed_cap_spatial_derivative hy (Or.inl rfl) h ht.2
    exact ⟨M, by simpa only [one_mul] using hd, hM⟩
  · obtain ⟨M, hd, hM, _⟩ := signed_cap_spatial_derivative hy (Or.inr rfl)
      (neg_nonneg.mpr h) (by linarith [ht.1] : -t < capD)
    exact ⟨M, by simpa only [neg_mul, one_mul, neg_neg] using hd, hM⟩

theorem cap_time_secant {y : State} (hy : StateRel endBox y) {t u : ℝ}
    (ht : t ∈ Icc (-capD) capD) (hu : u ∈ Icc (-capD) capD) :
    ∃ v : State, VecRel capG (stateList v) ∧
      signedCap y u - signedCap y t = (u-t) • v := by
  obtain ⟨h0, hT, hd⟩ := signedCap_spec hy
  have hv (i : Fin 3) : ∀ s ∈ Icc (-capD) capD,
      HasDerivAt (fun r => stateVec (signedCap y r) i)
        (stateVec (stateField wall (signedCap y s)) i) s := by
    intro s hs
    exact ((ContinuousLinearMap.proj i).comp stateVec).hasFDerivAt.comp_hasDerivAt s (hd s hs)
  have aux (a b : ℝ) (ha : a ∈ Icc (-capD) capD) (hb : b ∈ Icc (-capD) capD)
      (hab : a < b) : ∃ v : State, VecRel capG (stateList v) ∧
        signedCap y b - signedCap y a = (b-a) • v := by
    have hi (i : Fin 3) : ∃ v : ℝ, Contains S (atV capG i.val) v ∧
        stateVec (signedCap y b) i - stateVec (signedCap y a) i = (b-a)*v := by
      obtain ⟨c, hc, he⟩ := exists_hasDerivAt_eq_slope
        (fun r => stateVec (signedCap y r) i)
        (fun r => stateVec (stateField wall (signedCap y r)) i) hab
        (fun r hr => (hv i r ⟨ha.1.trans hr.1, hr.2.trans hb.2⟩).continuousAt.continuousWithinAt)
        (fun r hr => hv i r ⟨ha.1.trans hr.1.le, hr.2.le.trans hb.2⟩)
      refine ⟨_, stateList_at (cap_field_vec_rel (stateRel_of_box (hT c))) i, ?_⟩
      have hh := (eq_div_iff (sub_ne_zero.mpr (ne_of_gt hab))).mp he
      linarith only [hh]
    choose v hv' he using hi
    let w := vecState v
    have hw : StateRel capG w := by
      have hh (i : Fin 3) : Contains S (atV capG i.val) (stateVec w i) := by
        rw [show stateVec w = v from stateVec_vecState v]
        exact hv' i
      exact ⟨hh 0, hh 1, hh 2⟩
    refine ⟨w, vecRel_of_stateRel hw (by rfl), ?_⟩
    apply (Function.LeftInverse.injective vecState_stateVec)
    funext i
    rw [map_sub, map_smul, show stateVec w = v from stateVec_vecState v]
    exact he i
  rcases lt_trichotomy t u with h | h | h
  · exact aux t u ht hu h
  · subst u
    exact ⟨stateField wall (signedCap y t),
      cap_field_vec_rel (stateRel_of_box (hT t)), by simp⟩
  · obtain ⟨v, hv', he⟩ := aux u t hu ht h
    refine ⟨v, hv', ?_⟩
    calc
      _ = -(signedCap y t - signedCap y u) := by abel
      _ = _ := by rw [he, ← neg_smul]; congr 1; ring

theorem cap_vector_transverse {v : State} (hv : VecRel capG (stateList v)) :
    0 < v.2.1 := by
  have hs : (0:ℝ) < (S:ℝ) := by exact_mod_cast (show (0:ℤ) < S by decide)
  have hl : (0:ℝ) < (((atV capG 1).1:ℤ):ℝ) := by exact_mod_cast cap_transverse_check.1
  have hh := (stateList_at hv 1).1
  change (((atV capG 1).1:ℤ):ℝ) ≤ v.2.1*(S:ℝ) at hh
  by_contra! hn
  have := mul_nonpos_of_nonpos_of_nonneg hn hs.le
  linarith

theorem certified_return_secant {P : State → State} {s : Set State} (hs : Convex ℝ s)
    (hP : ∀ x ∈ s, ∃ M : RMat3, HasFDerivAt P (stateMatrix M) x ∧ MatRel finalW (matrixList M))
    (hbox : ∀ x ∈ s, StateRel endBox (P x)) {x z : State} (hx : x ∈ s) (hz : z ∈ s)
    {t u : ℝ} (ht : t ∈ Ioo (-capD) capD) (hu : u ∈ Ioo (-capD) capD)
    (hxt : (signedCap (P x) t).2.1 = 1) (hzu : (signedCap (P z) u).2.1 = 1) :
    ∃ (M : RMat3) (v : State), MatRel capN (matrixList M) ∧ VecRel capG (stateList v) ∧
      sectionRead (signedCap (P z) u - signedCap (P x) t) =
        alongProjection v (stateMatrix M (z-x)) := by
  classical
  let A : State → RMat3 := fun x => if hx : x ∈ s then (hP x hx).choose else 0
  have hd (x) (hx : x ∈ s) : HasFDerivAt P (stateMatrix (A x)) x := by
    simpa only [A, dif_pos hx] using (hP x hx).choose_spec.1
  have hA (x) (hx : x ∈ s) : MatRel finalW (matrixList (A x)) := by
    simpa only [A, dif_pos hx] using (hP x hx).choose_spec.2
  obtain ⟨W, hW, heW⟩ := enclosed_mean_value P A hs hd finalW hA hx hz
  let Q : State → RMat3 := fun y => if hy : y ∈ stateBox endBox then
    (signed_cap_fixed_derivative (stateRel_of_box hy) ht).choose else 0
  have hQd (y) (hy : y ∈ stateBox endBox) :
      HasFDerivAt (fun z => signedCap z t) (stateMatrix (Q y)) y := by
    simpa only [Q, dif_pos hy] using (signed_cap_fixed_derivative (stateRel_of_box hy) ht).choose_spec.1
  have hQ (y) (hy : y ∈ stateBox endBox) :
      MatRel (remainderMatrix capE) (matrixList (Q y)) := by
    simpa only [Q, dif_pos hy] using (signed_cap_fixed_derivative (stateRel_of_box hy) ht).choose_spec.2
  obtain ⟨R, hR, heR⟩ := enclosed_mean_value (fun y => signedCap y t) Q
    (stateBox_convex endBox) hQd (remainderMatrix capE) hQ
    (stateRel_mem_box (hbox x hx)) (stateRel_mem_box (hbox z hz))
  obtain ⟨v, hv, hev⟩ := cap_time_secant (hbox z hz) ⟨ht.1.le, ht.2.le⟩ ⟨hu.1.le, hu.2.le⟩
  have he : signedCap (P z) u - signedCap (P x) t =
      stateMatrix (product3 R W) (z-x) + (u-t) • v := by
    calc
      _ = (signedCap (P z) t - signedCap (P x) t) + (signedCap (P z) u - signedCap (P z) t) := by abel
      _ = _ := by rw [heR, heW, hev, stateMatrix_product, ContinuousLinearMap.comp_apply]
  have hzero : (stateMatrix (product3 R W) (z-x) + (u-t) • v).2.1 = 0 := by
    rw [← he]
    change (signedCap (P z) u).2.1 - (signedCap (P x) t).2.1 = 0
    rw [hzu, hxt, sub_self]
  refine ⟨product3 R W, v, intMatVec_product_sound hR hW, hv, ?_⟩
  rw [he]
  exact projection_cancel v _ _ (ne_of_gt (cap_vector_transverse hv)) hzero

theorem portedReturnSecant_cap_transverse_tenth_integer :
    10*(mag (transverseI capN capG 0 0) + mag (transverseI capN capG 0 2)) ≤ S ∧
    10*(mag (transverseI capN capG 2 0) + mag (transverseI capN capG 2 2)) ≤ S := by
  decide +kernel

theorem cap_transverse_tenth {M : RMat3} {v : State} (hM : MatRel capN (matrixList M))
    (hv : VecRel capG (stateList v)) :
    |transverseEntry M v 0 0| + |transverseEntry M v 0 2| ≤ 1/10 ∧
    |transverseEntry M v 2 0| + |transverseEntry M v 2 2| ≤ 1/10 := by
  have hs : (0:ℝ) < (S:ℝ) := by exact_mod_cast (show (0:ℤ) < S by decide)
  have aux (i : Fin 3) (hi : 10*(mag (transverseI capN capG i 0) +
      mag (transverseI capN capG i 2)) ≤ S) :
      |transverseEntry M v i 0| + |transverseEntry M v i 2| ≤ 1/10 := by
    have hh : (10:ℝ)*(((mag (transverseI capN capG i 0) + mag (transverseI capN capG i 2)):ℤ):ℝ) ≤
        (S:ℝ) := by exact_mod_cast hi
    calc
      _ ≤ (mag (transverseI capN capG i 0):ℝ)/(S:ℝ) +
          (mag (transverseI capN capG i 2):ℝ)/(S:ℝ) :=
        add_le_add (magnitude_sound (transverseI_sound hM hv cap_transverse_check.1 i 0))
          (magnitude_sound (transverseI_sound hM hv cap_transverse_check.1 i 2))
      _ = ((((mag (transverseI capN capG i 0) + mag (transverseI capN capG i 2)):ℤ):ℝ))/(S:ℝ) := by
        push_cast
        ring
      _ ≤ 1/10 := (div_le_iff₀ hs).2 (by linarith only [hh])
  exact ⟨aux 0 portedReturnSecant_cap_transverse_tenth_integer.1, aux 2 portedReturnSecant_cap_transverse_tenth_integer.2⟩

theorem transverse_projection_bound {M : RMat3} {v x z : State}
    (hM : MatRel capN (matrixList M)) (hv : VecRel capG (stateList v))
    (hsec : x.2.1 = z.2.1) :
    ‖alongProjection v (stateMatrix M (z-x))‖ ≤ (1/10:ℝ)*‖z-x‖ := by
  have hm (i : Fin 3) : stateVec (stateMatrix M (z-x)) i =
      M i 0 * (z.1-x.1) + M i 2 * (z.2.2-x.2.2) := by
    rw [stateVec_stateMatrix, Fin.sum_univ_three]
    change M i 0 * (z.1-x.1) + M i 1 * (z.2.1-x.2.1) + M i 2 * (z.2.2-x.2.2) = _
    rw [← hsec, sub_self, mul_zero, add_zero]
  have hm0 : (stateMatrix M (z-x)).1 = M 0 0 * (z.1-x.1) + M 0 2 * (z.2.2-x.2.2) := hm 0
  have hm1 : (stateMatrix M (z-x)).2.1 = M 1 0 * (z.1-x.1) + M 1 2 * (z.2.2-x.2.2) := hm 1
  have hm2 : (stateMatrix M (z-x)).2.2 = M 2 0 * (z.1-x.1) + M 2 2 * (z.2.2-x.2.2) := hm 2
  have hp0 : (alongProjection v (stateMatrix M (z-x))).1 =
      transverseEntry M v 0 0 * (z.1-x.1) + transverseEntry M v 0 2 * (z.2.2-x.2.2) := by
    change (stateMatrix M (z-x)).1 - (v.1/v.2.1)*(stateMatrix M (z-x)).2.1 = _
    rw [hm0, hm1]
    change _ = (M 0 0 - v.1 * M 1 0 / v.2.1) * (z.1-x.1) +
      (M 0 2 - v.1 * M 1 2 / v.2.1) * (z.2.2-x.2.2)
    ring
  have hp2 : (alongProjection v (stateMatrix M (z-x))).2 =
      transverseEntry M v 2 0 * (z.1-x.1) + transverseEntry M v 2 2 * (z.2.2-x.2.2) := by
    change (stateMatrix M (z-x)).2.2 - (v.2.2/v.2.1)*(stateMatrix M (z-x)).2.1 = _
    rw [hm2, hm1]
    change _ = (M 2 0 - v.2.2 * M 1 0 / v.2.1) * (z.1-x.1) +
      (M 2 2 - v.2.2 * M 1 2 / v.2.1) * (z.2.2-x.2.2)
    ring
  have hr0 : |z.1-x.1| ≤ ‖z-x‖ := by
    simpa only [Real.norm_eq_abs, Prod.fst_sub] using norm_fst_le (z-x)
  have hr2 : |z.2.2-x.2.2| ≤ ‖z-x‖ := by
    simpa only [Real.norm_eq_abs, Prod.snd_sub] using
      (norm_snd_le (z-x).2).trans (norm_snd_le (z-x))
  have aux (a b u w r : ℝ) (hr : 0 ≤ r) (hu : |u| ≤ r) (hw : |w| ≤ r)
      (hab : |a|+|b| ≤ 1/10) : |a*u+b*w| ≤ (1/10)*r := by
    calc
      _ ≤ |a| * |u| + |b| * |w| := by simpa only [abs_mul] using abs_add_le (a*u) (b*w)
      _ ≤ (|a|+|b|)*r := by
        rw [add_mul]
        exact add_le_add (mul_le_mul_of_nonneg_left hu (abs_nonneg _))
          (mul_le_mul_of_nonneg_left hw (abs_nonneg _))
      _ ≤ _ := mul_le_mul_of_nonneg_right hab hr
  have hb := cap_transverse_tenth hM hv
  have h0 := aux _ _ _ _ _ (norm_nonneg _) hr0 hr2 hb.1
  have h2 := aux _ _ _ _ _ (norm_nonneg _) hr0 hr2 hb.2
  have h0' : |(alongProjection v (stateMatrix M (z-x))).1| ≤ (1/10:ℝ)*‖z-x‖ := by
    rw [hp0]
    exact h0
  have h2' : |(alongProjection v (stateMatrix M (z-x))).2| ≤ (1/10:ℝ)*‖z-x‖ := by
    rw [hp2]
    exact h2
  simpa only [Prod.norm_def, Real.norm_eq_abs, max_le_iff] using And.intro h0' h2'

theorem certified_return_lipschitz {P : State → State} {s : Set State} (hs : Convex ℝ s)
    (hP : ∀ x ∈ s, ∃ M : RMat3, HasFDerivAt P (stateMatrix M) x ∧ MatRel finalW (matrixList M))
    (hbox : ∀ x ∈ s, StateRel endBox (P x)) {x z : State} (hx : x ∈ s) (hz : z ∈ s)
    (hsec : x.2.1 = z.2.1) {t u : ℝ} (ht : t ∈ Ioo (-capD) capD) (hu : u ∈ Ioo (-capD) capD)
    (hxt : (signedCap (P x) t).2.1 = 1) (hzu : (signedCap (P z) u).2.1 = 1) :
    ‖sectionRead (signedCap (P z) u - signedCap (P x) t)‖ ≤ (1/10:ℝ)*‖z-x‖ := by
  obtain ⟨M, v, hM, hv, he⟩ := certified_return_secant hs hP hbox hx hz ht hu hxt hzu
  rw [he]
  exact transverse_projection_bound hM hv hsec

#print axioms signed_cap_fixed_derivative
#print axioms cap_time_secant
#print axioms cap_vector_transverse
#print axioms certified_return_secant
#print axioms cap_transverse_tenth
#print axioms transverse_projection_bound
#print axioms certified_return_lipschitz
end
end FloquetReturnData
end
