module
public import LinearExistenceOn
public import VariationStep

@[expose] public section


/-! Checked existence and enclosure of a wall step. -/
namespace FloquetBridge

noncomputable section
open Set
open scoped BigOperators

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

#print axioms small_step_sound
#print axioms wall_variation_exists_sound
end
end FloquetBridge
end
