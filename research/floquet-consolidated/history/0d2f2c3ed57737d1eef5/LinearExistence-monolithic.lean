import StepBinding
import Mathlib.Analysis.ODE.ExistUnique

/-! Existence of a fundamental matrix on a padded integration step. -/
namespace FloquetBridge

noncomputable section
open Set Metric
open scoped NNReal BigOperators

theorem fundamental_small_padded (J : ℝ → RMat3) {a b δ : ℝ} (K : ℝ≥0)
    (hab : a < b) (hδ : 0 < δ)
    (hK : ∀ t ∈ Icc (a-δ) (b+δ), ‖jacMap (J t)‖ ≤ (K:ℝ))
    (hC : ContinuousOn (fun t => jacMap (J t)) (Icc (a-δ) (b+δ)))
    (hsmall : 2 * (K:ℝ) * (b-a+δ) ≤ 1) :
    ∃ A : Fin 3 → Fin 3 → ℝ → ℝ,
      (∀ i j, A i j a = if i = j then 1 else 0) ∧
      (∀ i j t, t ∈ Ioo (a-δ) (b+δ) → HasDerivAt (A i j)
        (∑ l, J t i l * A l j t) t) := by
  classical
  let t₀ : Icc (a-δ) (b+δ) := ⟨a, by constructor <;> linarith⟩
  have col (j : Fin 3) : ∃ w : ℝ → Vec3, w a = (fun i => if i = j then 1 else 0) ∧
      ∀ t ∈ Ioo (a-δ) (b+δ), HasDerivAt w (jacMap (J t) (w t)) t := by
    let v : Vec3 := fun i => if i = j then 1 else 0
    have hv : ‖v‖ ≤ 1 := by
      apply (pi_norm_le_iff_of_nonneg (by norm_num : (0:ℝ) ≤ 1)).2
      intro i
      by_cases hi : i = j <;> simp [v, hi]
    have hp : IsPicardLindelof (fun t w => jacMap (J t) w) t₀ v 1 0 (2*K) K := by
      refine ⟨?_, ?_, ?_, ?_⟩
      · intro t ht
        have hn : ‖jacMap (J t)‖₊ ≤ K := by exact_mod_cast hK t ht
        exact ((jacMap (J t)).lipschitz.weaken hn).lipschitzOnWith
      · intro w hw
        exact hC.clm_apply continuousOn_const
      · intro t ht w hw
        have hw' : ‖w-v‖ ≤ 1 := by simpa only [mem_closedBall, dist_eq_norm, NNReal.coe_one] using hw
        have hnorm : ‖w‖ ≤ 2 := calc
          ‖w‖ = ‖(w-v)+v‖ := by simp
          _ ≤ ‖w-v‖ + ‖v‖ := norm_add_le _ _
          _ ≤ 2 := by linarith
        change ‖jacMap (J t) w‖ ≤ 2 * (K:ℝ)
        calc
          _ ≤ ‖jacMap (J t)‖ * ‖w‖ := (jacMap (J t)).le_opNorm _
          _ ≤ (K:ℝ) * 2 := mul_le_mul (hK t ht) hnorm (norm_nonneg _) K.2
          _ = _ := by ring
      · change (2*(K:ℝ)) * max (b+δ-a) (a-(a-δ)) ≤ 1-0
        rw [max_eq_left (by linarith : a-(a-δ) ≤ b+δ-a)]
        nlinarith only [hsmall]
    obtain ⟨w, hw, hd⟩ := hp.exists_eq_forall_mem_Icc_hasDerivWithinAt₀
    refine ⟨w, hw, ?_⟩
    intro t ht
    exact (hd t ⟨ht.1.le, ht.2.le⟩).hasDerivAt (Icc_mem_nhds ht.1 ht.2)
  choose w hw hd using col
  refine ⟨fun i j t => w j t i, ?_, ?_⟩
  · intro i j
    exact congrFun (hw j) i
  · intro i j t ht
    simpa only [jacMap_apply] using (hasDerivAt_pi.mp (hd j t ht)) i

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

theorem small_step_sound (L : ℤ) (H : Iv) (d : ℝ) (hL : 0 ≤ L)
    (hh : Contains FloquetV45.S H d) (hsmall : 2*L*H.2 < FloquetV45.S*FloquetV45.S) :
    2*((L:ℝ)/(FloquetV45.S:ℝ))*d < 1 := by
  have hs : (0:ℝ) < (FloquetV45.S:ℝ) := by
    exact_mod_cast (show (0:ℤ) < FloquetV45.S by decide)
  have hl : (0:ℝ) ≤ L := by exact_mod_cast hL
  have hi : (2:ℝ)*(L:ℝ)*(H.2:ℝ) < (FloquetV45.S:ℝ)*(FloquetV45.S:ℝ) := by
    exact_mod_cast hsmall
  have hm := mul_le_mul_of_nonneg_left hh.2 (show 0 ≤ (2:ℝ)*(L:ℝ) by positivity)
  have hd : 2*(L:ℝ)*d < (FloquetV45.S:ℝ) := by
    apply (mul_lt_mul_iff_left₀ hs).mp
    nlinarith only [hm, hi]
  calc
    _ = (2*(L:ℝ)*d)/(FloquetV45.S:ℝ) := by ring
    _ < 1 := (div_lt_iff₀ hs).2 (by simpa using hd)

theorem wall_variation_exists_sound (D Z : FloquetV45.Jet)
    (X T G : FloquetV45.Vec) (H : Iv) (L : ℤ) (V W : List FloquetV45.Mat)
    (α : ℝ → State) {s : Set ℝ} (hs : IsOpen s) {a b : ℝ} (hab : a < b)
    (hsub : Icc a b ⊆ s) (hα : ∀ x ∈ s, HasDerivAt α (stateField wall (α x)) x)
    (hx : StateRel X (α a)) (hh : Contains FloquetV45.S H (b-a))
    (hm : FloquetTube.marginCheck X T G H) (hxr : FloquetTube.rangeCheck X)
    (htr : FloquetTube.rangeCheck T) (hfield : FloquetV45.field T FloquetV45.wallR = G)
    (hDi : FloquetV45.jetInit D T 24 true = true)
    (hZi : FloquetV45.jetInit Z X 23 true = true)
    (hDs : ∀ k < 24, FloquetV45.jetStep D FloquetV45.wallR true k = true)
    (hZs : ∀ k < 23, FloquetV45.jetStep Z FloquetV45.wallR true k = true)
    (hL : FloquetV45.rowNorm (FloquetV45.atM D.J 0) = L) (hLn : 0 ≤ L)
    (hl : |(FloquetV45.mul (FloquetV45.pt L) H).1| ≤ (FloquetV45.S/2)*2^32)
    (hu : |(FloquetV45.mul (FloquetV45.pt L) H).2| ≤ (FloquetV45.S/2)*2^32)
    (hsmall : 2*L*H.2 < FloquetV45.S*FloquetV45.S)
    (hV : FloquetV45.atM V 0 = remainderMatrix (FloquetV45.expI
      (FloquetV45.mul (FloquetV45.pt L) H)))
    (hW : FloquetV45.atM W 0 = FloquetV45.eye) (hWlen : W.length = 24)
    (hVs : ∀ k < 24, FloquetV45.varStep D.J V k = true)
    (hWs : ∀ k < 23, FloquetV45.varStep Z.J W k = true) :
    ∃ A : Fin 3 → Fin 3 → ℝ → ℝ,
      (∀ i j, A i j a = if i = j then 1 else 0) ∧
      (∀ i j t, t ∈ Icc a b → HasDerivAt (A i j)
        (∑ l, jac3 wall (α t).1 (α t).2.1 (α t).2.2 i l * A l j t) t) ∧
      MatRel (FloquetV45.hornerM (W ++ [FloquetV45.atM V 24]) H)
        (matrixList (fun i j => A i j b)) := by
  have hr : Contains FloquetV45.S FloquetV45.wallR wall := wall_certificate
  have htube := wall_tube_invariance X T G H α hs hab.le hsub hα hx hh
    (marginCheck_sound X T G H hm) (rangeCheck_sound T htr) hfield
  have hbound (t : ℝ) (ht : t ∈ Icc a b) :
      ‖jacMap (jac3 wall (α t).1 (α t).2.1 (α t).2.2)‖ ≤
        (L:ℝ)/(FloquetV45.S:ℝ) := by
    have hd := jet_from_state D T α t 24 true (htube t ht) htr hDi
    have hj := jac_checked_prefix_sound D FloquetV45.wallR wall α hs (hsub ht) hα hr
      hd 1 (fun k hk => hDs k (by omega)) 0 (by omega)
    have hj' : MatRel (FloquetV45.atM D.J 0)
        (matrixList (jac3 wall (α t).1 (α t).2.1 (α t).2.2)) := by
      simpa [coeff] using hj
    simpa only [hL] using jacMap_rowNorm_le hj'
  have hc := flow_contDiffOn hs hα 1
  have hj := jac3_contDiffOn wall _ _ _ 1 hc.fst hc.snd.fst hc.snd.snd
  have hj' : ContinuousOn (fun t => jac3 wall (α t).1 (α t).2.1 (α t).2.2) s :=
    continuousOn_pi.mpr (fun i => continuousOn_pi.mpr (fun j => (hj i j).continuousOn))
  have hC : ContinuousOn (fun t => jacMap (jac3 wall (α t).1 (α t).2.1 (α t).2.2)) s :=
    jacMapLinear.continuous_of_finiteDimensional.comp_continuousOn hj'
  have hk : (0:ℝ) ≤ (L:ℝ)/(FloquetV45.S:ℝ) := by
    have hs' : (0:ℝ) < (FloquetV45.S:ℝ) := by
      exact_mod_cast (show (0:ℤ) < FloquetV45.S by decide)
    exact div_nonneg (by exact_mod_cast hLn) hs'.le
  obtain ⟨δ, hδ, hp, A, hAa, hA⟩ := fundamental_small_on
    (fun t => jac3 wall (α t).1 (α t).2.1 (α t).2.2) hs hab hsub hk hC hbound
    (small_step_sound L H (b-a) hLn hh hsmall)
  have hsub' : Icc a b ⊆ Ioo (a-δ) (b+δ) := by
    intro t ht
    exact ⟨by linarith [ht.1], by linarith [ht.2]⟩
  have hpad (t : ℝ) (ht : t ∈ Ioo (a-δ) (b+δ)) : t ∈ s := hp ⟨ht.1.le, ht.2.le⟩
  have hα' := fun t ht => hα t (hpad t ht)
  have hr' := wall_variation_step_sound D Z X T G H L V W α A isOpen_Ioo hab hsub'
    hα' hA hAa hx hh hm hxr htr hfield hDi hZi hDs hZs hL hLn hl hu hV hW hWlen hVs hWs
  exact ⟨A, hAa, fun i j t ht => hA i j t (hsub' ht), hr'⟩

#print axioms fundamental_small_padded
#print axioms fundamental_small_on
#print axioms small_step_sound
#print axioms wall_variation_exists_sound
end
end FloquetBridge
