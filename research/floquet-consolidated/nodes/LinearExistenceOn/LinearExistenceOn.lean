module
public import LinearExistence
public import Mathlib.Topology.MetricSpace.Basic

@[expose] public section


namespace FloquetBridge
noncomputable section
open Set Metric
open scoped NNReal BigOperators

theorem fundamental_small_on (J : ℝ → RMat3) {s : Set ℝ} (hs : IsOpen s)
    {a b K : ℝ} (hab : a < b) (hsub : Icc a b ⊆ s) (hK : 0 ≤ K)
    (hC : ContinuousOn (fun t => jacMap (J t)) s)
    (hbound : ∀ t ∈ Icc a b, ‖jacMap (J t)‖ ≤ K)
    (hsmall : 2*K*(b-a) < 1) :
    ∃ δ > (0:ℝ), Icc (a-δ) (b+δ) ⊆ s ∧
      ∃ A : Fin 3 → Fin 3 → ℝ → ℝ,
        (∀ i j, A i j a = if i = j then 1 else 0) ∧
        (∀ i j t, t ∈ Ioo (a-δ) (b+δ) → HasDerivAt (A i j)
          (∑ l, J t i l * A l j t) t) := by
  have hd : 0 < b-a := sub_pos.mpr hab
  let M := (K + 1 / (2*(b-a))) / 2
  have hdiv : (1 / (2*(b-a))) * (2*(b-a)) = (1:ℝ) :=
    div_mul_cancel₀ _ (by positivity)
  have hKM : K < M := by dsimp [M]; nlinarith only [hsmall, hdiv, hd]
  have hM : 0 < M := hK.trans_lt hKM
  have hMsmall : 2*M*(b-a) < 1 := by
    dsimp [M]
    nlinarith only [hsmall, hdiv]
  let u := s ∩ (fun t => ‖jacMap (J t)‖) ⁻¹' Iio M
  have hu : IsOpen u := hC.norm.isOpen_inter_preimage hs isOpen_Iio
  have hsu : Icc a b ⊆ u := fun t ht => ⟨hsub ht, (hbound t ht).trans_lt hKM⟩
  obtain ⟨ea, hea, hba⟩ := Metric.isOpen_iff.mp hu a (hsu ⟨le_rfl, hab.le⟩)
  obtain ⟨eb, heb, hbb⟩ := Metric.isOpen_iff.mp hu b (hsu ⟨hab.le, le_rfl⟩)
  let η := (1-2*M*(b-a))/(2*(M+1))
  have hη : 0 < η := div_pos (by linarith only [hMsmall]) (by positivity)
  have hηeq : η*(2*(M+1)) = 1-2*M*(b-a) :=
    div_mul_cancel₀ _ (by positivity)
  let δ := min (min ea eb) η / 2
  have hδ : 0 < δ := by dsimp [δ]; positivity
  have hδa : δ < ea := by dsimp [δ]; have := min_le_left ea eb; linarith [min_le_left (min ea eb) η]
  have hδb : δ < eb := by dsimp [δ]; have := min_le_right ea eb; linarith [min_le_left (min ea eb) η]
  have hδη : δ ≤ η := by dsimp [δ]; linarith [min_le_right (min ea eb) η]
  have hδsmall : 2*M*(b-a+δ) ≤ 1 := by
    have hh := mul_le_mul_of_nonneg_left hδη (by positivity : 0 ≤ 2*M)
    nlinarith only [hh, hηeq, hη.le]
  have hpad : Icc (a-δ) (b+δ) ⊆ u := by
    intro t ht
    by_cases hta : t < a
    · apply hba
      rw [mem_ball, Real.dist_eq, abs_of_neg (sub_neg.mpr hta)]
      linarith only [ht.1, hδa]
    by_cases hbt : b < t
    · apply hbb
      rw [mem_ball, Real.dist_eq, abs_of_pos (sub_pos.mpr hbt)]
      linarith only [ht.2, hδb]
    exact hsu ⟨le_of_not_gt hta, le_of_not_gt hbt⟩
  have hp := fundamental_small_padded J (⟨M, hM.le⟩ : ℝ≥0) hab hδ
    (fun t ht => le_of_lt (hpad ht).2) (hC.mono (fun t ht => (hpad ht).1)) hδsmall
  exact ⟨δ, hδ, fun t ht => (hpad ht).1, hp⟩

#print axioms fundamental_small_on
end
end FloquetBridge
end
