module
public import CertifiedSection

@[expose] public section


/-! The signed correction at the fixed point gives the full fixed-time
    monodromy, including the autonomous neutral direction. -/
namespace FloquetReturnData
open FloquetBridge FloquetV45 Set Metric
noncomputable section

theorem signed_wall_monodromy {P : State → State} {x y : State} {W : RMat3}
    {σ t : ℝ} (hσ : σ = 1 ∨ σ = -1) (ht : 0 ≤ t) (ht' : t < capD)
    (hy : StateRel endBox y) (hPy : P x = y) (hclose : signedCap y (σ*t) = x)
    (hP : HasFDerivAt P (stateMatrix W) x) (hW : MatRel finalW (matrixList W))
    (hT : stateMatrix W (stateField wall x) = stateField wall y) :
    ∃ M : RMat3, HasFDerivAt (fun z => signedCap (P z) (σ*t)) (stateMatrix M) x ∧
      MatRel capN (matrixList M) ∧ stateField wall x ≠ 0 ∧
      stateMatrix M (stateField wall x) = stateField wall x ∧
      ∀ {z : ℂ} {w : Fin 3 → ℂ}, (∃ i, w i ≠ 0) →
        (∀ i, (∑ j, (M i j:ℂ) * w j) = z * w i) → z = 1 ∨ ‖z‖ < 1 := by
  obtain ⟨A, hdA, hA, htA⟩ := signed_cap_spatial_derivative hy hσ ht ht'
  have hdA' : HasFDerivAt (fun z => signedCap z (σ*t)) (stateMatrix A) (P x) := by
    rw [hPy]
    exact hdA
  have hd : HasFDerivAt (fun z => signedCap (P z) (σ*t))
      (stateMatrix (product3 A W)) x := by
    rw [stateMatrix_product]
    exact hdA'.comp x hP
  have hn : stateMatrix (product3 A W) (stateField wall x) = stateField wall x := by
    rw [stateMatrix_product, ContinuousLinearMap.comp_apply, hT, htA, hclose]
  have hN : MatRel capN (matrixList (product3 A W)) := intMatVec_product_sound hA hW
  have hxT : x ∈ stateBox capTube := by rw [← hclose]; exact (signedCap_spec hy).2.1 _
  have hV : VecRel capG (stateList (stateField wall x)) :=
    cap_field_vec_rel (stateRel_of_box hxT)
  have hne : stateField wall x ≠ 0 := by
    intro he
    have hp := cap_speed hxT
    rw [he] at hp
    norm_num at hp
  have hv : ∀ i, (∑ j, product3 A W i j * stateVec (stateField wall x) j) =
      stateVec (stateField wall x) i := by
    have he := congrArg stateVec hn
    intro i
    have hi := congrFun he i
    simpa only [stateMatrix_action, stateVec_vecState, jacMap_apply] using hi
  exact ⟨product3 A W, hd, hN, hne, hn, fun hw he => certified_floquet_spectrum hN hV
    cap_transverse_check hv hw he⟩

theorem signed_wall_spectrum_time {P : State → State} {x y : State} {W : RMat3}
    {t : ℝ} (ht : t ∈ Ioo (-capD) capD)
    (hy : StateRel endBox y) (hPy : P x = y) (hclose : signedCap y t = x)
    (hP : HasFDerivAt P (stateMatrix W) x) (hW : MatRel finalW (matrixList W))
    (hT : stateMatrix W (stateField wall x) = stateField wall y) :
    ∃ M : RMat3, HasFDerivAt (fun z => signedCap (P z) t) (stateMatrix M) x ∧
      MatRel capN (matrixList M) ∧ stateField wall x ≠ 0 ∧
      stateMatrix M (stateField wall x) = stateField wall x ∧
      ∀ {z : ℂ} {w : Fin 3 → ℂ}, (∃ i, w i ≠ 0) →
        (∀ i, (∑ j, (M i j:ℂ) * w j) = z * w i) → z = 1 ∨ ‖z‖ < 1 := by
  by_cases h : 0 ≤ t
  · simpa only [one_mul] using signed_wall_monodromy (σ := 1) (Or.inl rfl) h ht.2 hy hPy
      (by simpa only [one_mul] using hclose) hP hW hT
  · have h' : 0 ≤ -t := by linarith
    have ht' : -t < capD := by linarith [ht.1]
    have hc' : signedCap y ((-1:ℝ)*(-t)) = x := by simpa only [neg_mul, one_mul, neg_neg] using hclose
    simpa only [neg_mul, one_mul, neg_neg] using
      signed_wall_monodromy (σ := -1) (Or.inr rfl) h' ht' hy hPy hc' hP hW hT

theorem section_spectrum {P : State → State} {s : Set State} (hs : Convex ℝ s)
    (hP : ∀ x ∈ s, ∃ M : RMat3, HasFDerivAt P (stateMatrix M) x ∧ MatRel finalW (matrixList M) ∧
      stateMatrix M (stateField wall x) = stateField wall (P x))
    (hbox : ∀ x ∈ s, StateRel endBox (P x))
    (hcenter : StateRel centerEndBox (P initialPoint))
    (hinclude : ∀ u ∈ closedBall (sectionRead initialPoint) ((1:ℝ)/10^10), sectionEmbed u ∈ s) :
    ∃ u ∈ closedBall (sectionRead initialPoint) ((1:ℝ)/10^10), ∃ M : RMat3,
      let x := sectionEmbed u
      let t := crossingTime (P x)
      signedCap (P x) t = x ∧ t ∈ Ioo (-capD) capD ∧
      HasFDerivAt (fun z => signedCap (P z) t) (stateMatrix M) x ∧ MatRel capN (matrixList M) ∧
      stateField wall x ≠ 0 ∧ stateMatrix M (stateField wall x) = stateField wall x ∧
      ∀ {z : ℂ} {w : Fin 3 → ℂ}, (∃ i, w i ≠ 0) →
        (∀ i, (∑ j, (M i j:ℂ) * w j) = z * w i) → z = 1 ∨ ‖z‖ < 1 := by
  have hd : ∀ x ∈ s, ∃ M : RMat3, HasFDerivAt P (stateMatrix M) x ∧ MatRel finalW (matrixList M) :=
    fun x hx => let ⟨M, hM, hW, _⟩ := hP x hx; ⟨M, hM, hW⟩
  obtain ⟨u, hu, hc⟩ := section_fixed_point hs hd hbox hcenter hinclude
  have hx := hinclude u hu
  obtain ⟨W, hW, hWI, hT⟩ := hP _ hx
  have ht := crossingTime_spec (hbox _ hx)
  obtain ⟨M, hM, hMI, hn, ht', he⟩ := signed_wall_spectrum_time ht.1 (hbox _ hx) rfl hc hW hWI hT
  exact ⟨u, hu, M, hc, ht.1, hM, hMI, hn, ht', he⟩

#print axioms signed_wall_monodromy
#print axioms signed_wall_spectrum_time
#print axioms section_spectrum
end
end FloquetReturnData
end
