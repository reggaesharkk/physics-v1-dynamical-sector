module
public import VariationCertified
public import VariationalRemainder

@[expose] public section


/-! A checked variational step along an actual trajectory. -/
namespace FloquetBridge

noncomputable section

theorem var_prefix_general_sound (z : FloquetV45.Jet) (R : Iv) (r : ℝ)
    (α : ℝ → State) {s : Set ℝ} (hs : IsOpen s) {t : ℝ} (ht : t ∈ s)
    (hα : ∀ x ∈ s, HasDerivAt α (stateField r (α x)) x)
    (hr : Contains FloquetV45.S R r) (h0 : JetPrimary z α t 0)
    (N : ℕ) (hsteps : ∀ k < N, FloquetV45.jetStep z R true k = true)
    (A : Fin 3 → Fin 3 → ℝ → ℝ)
    (hA : ∀ a b x, x ∈ s → HasDerivAt (A a b)
      (∑ l, jac3 r (α x).1 (α x).2.1 (α x).2.2 a l * A l b x) x)
    (V : List FloquetV45.Mat)
    (hV : MatRel (FloquetV45.atM V 0) (matrixList (fun a b => coeff (A a b) 0 t)))
    (hvars : ∀ k < N, FloquetV45.varStep z.J V k = true) :
    ∀ k ≤ N, MatRel (FloquetV45.atM V k) (matrixList (fun a b => coeff (A a b) k t)) := by
  have aux (m : ℕ) (hm : m ≤ N) :
      ∀ k ≤ m, MatRel (FloquetV45.atM V k) (matrixList (fun a b => coeff (A a b) k t)) := by
    induction m with
    | zero =>
      intro k hk
      have he : k = 0 := Nat.le_zero.mp hk
      subst k
      exact hV
    | succ m ih =>
      have prev := ih (by omega)
      have next := var_step_on_flow_sound z R r α hs ht hα hr h0 N hsteps A hA V m
        (by omega) prev (hvars m (by omega))
      intro k hk
      by_cases he : k = m+1
      · simpa only [he] using next
      · exact prev k (by omega)
  exact aux N le_rfl

private theorem vecRel_mix (Q : FloquetV45.Vec) (a b c : Fin 3 → ℝ)
    (ha : VecRel Q [a 0, a 1, a 2]) (hb : VecRel Q [b 0, b 1, b 2])
    (hc : VecRel Q [c 0, c 1, c 2]) : VecRel Q [a 0, b 1, c 2] := by
  cases ha with
  | cons h0 ht =>
    cases ht with
    | cons h1 ht =>
      cases ht with
      | cons h2 ht =>
        cases ht
        simp [VecRel] at hb hc ⊢
        tauto

theorem matRel_mix (Q : FloquetV45.Mat) (M : Fin 3 → Fin 3 → RMat3)
    (h : ∀ i j, MatRel Q (matrixList (M i j))) :
    MatRel Q (matrixList (fun i j => M i j i j)) := by
  have h00 := h 0 0
  change List.Forall₂ VecRel Q
    [[M 0 0 0 0, M 0 0 0 1, M 0 0 0 2],
     [M 0 0 1 0, M 0 0 1 1, M 0 0 1 2],
     [M 0 0 2 0, M 0 0 2 1, M 0 0 2 2]] at h00
  cases h00 with
  | cons h0 ht =>
    cases ht with
    | cons h1 ht =>
      cases ht with
      | cons h2 ht =>
        cases ht
        have h01 := h 0 1
        have h02 := h 0 2
        have h10 := h 1 0
        have h11 := h 1 1
        have h12 := h 1 2
        have h20 := h 2 0
        have h21 := h 2 1
        have h22 := h 2 2
        simp [MatRel, matrixList] at h01 h02 h10 h11 h12 h20 h21 h22 ⊢
        exact ⟨vecRel_mix _ (M 0 0 0) (M 0 1 0) (M 0 2 0) h0 h01.1 h02.1,
          vecRel_mix _ (M 1 0 1) (M 1 1 1) (M 1 2 1) h10.2.1 h11.2.1 h12.2.1,
          vecRel_mix _ (M 2 0 2) (M 2 1 2) (M 2 2 2) h20.2.2 h21.2.2 h22.2.2⟩

theorem jet_from_state (z : FloquetV45.Jet) (X : FloquetV45.Vec)
    (α : ℝ → State) (t : ℝ) (N : ℕ) (variation : Bool)
    (hx : StateRel X (α t)) (hxr : FloquetTube.rangeCheck X)
    (hz : FloquetV45.jetInit z X N variation = true) : JetPrimary z α t 0 := by
  have hr := rangeCheck_sound X hxr
  exact jet_initial_sound z X α t N variation hx.1 hx.2.1 hx.2.2
    hr.1 hr.2.1 hr.2.2.1 hr.2.2.2 hz

theorem range_atM (W : List FloquetV45.Mat) (n : ℕ) (hn : W.length = n) :
    (List.range n).map (FloquetV45.atM W) = W := by
  apply List.ext_getElem
  · simp [hn]
  · intro i hi hj
    simp [FloquetV45.atM, List.getElem?_eq_getElem hj]

theorem wall_variation_step_sound (D Z : FloquetV45.Jet)
    (X T G : FloquetV45.Vec) (H : Iv) (L : ℤ) (V W : List FloquetV45.Mat)
    (α : ℝ → State) (A : Fin 3 → Fin 3 → ℝ → ℝ)
    {s : Set ℝ} (hs : IsOpen s) {a b : ℝ} (hab : a < b) (hsub : Set.Icc a b ⊆ s)
    (hα : ∀ x ∈ s, HasDerivAt α (stateField wall (α x)) x)
    (hA : ∀ i j x, x ∈ s → HasDerivAt (A i j)
      (∑ l, jac3 wall (α x).1 (α x).2.1 (α x).2.2 i l * A l j x) x)
    (hAa : ∀ i j, A i j a = if i = j then 1 else 0)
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
    (hV : FloquetV45.atM V 0 = remainderMatrix (FloquetV45.expI
      (FloquetV45.mul (FloquetV45.pt L) H)))
    (hW : FloquetV45.atM W 0 = FloquetV45.eye) (hWlen : W.length = 24)
    (hVs : ∀ k < 24, FloquetV45.varStep D.J V k = true)
    (hWs : ∀ k < 23, FloquetV45.varStep Z.J W k = true) :
    MatRel (FloquetV45.hornerM (W ++ [FloquetV45.atM V 24]) H)
      (matrixList (fun i j => A i j b)) := by
  have ha : a ∈ s := hsub ⟨le_rfl, hab.le⟩
  have hseg : Set.uIcc a b ⊆ s := by simpa only [Set.uIcc_of_le hab.le] using hsub
  have htube := wall_tube_invariance X T G H α hs hab.le hsub hα hx hh
    (marginCheck_sound X T G H hm) (rangeCheck_sound T htr) hfield
  have hr : Contains FloquetV45.S FloquetV45.wallR wall := wall_certificate
  have hD0 (t : ℝ) (ht : t ∈ Set.Icc a b) : JetPrimary D α t 0 :=
    jet_from_state D T α t 24 true (htube t ht) htr hDi
  have hZ0 := jet_from_state Z X α a 23 true hx hxr hZi
  have hJac (t : ℝ) (ht : t ∈ Set.Icc a b) :
      MatRel (FloquetV45.atM D.J 0)
        (matrixList (fun i j => jac3 wall (α t).1 (α t).2.1 (α t).2.2 i j)) := by
    have hj := jac_checked_prefix_sound D FloquetV45.wallR wall α hs (hsub ht) hα hr
      (hD0 t ht) 1 (fun k hk => hDs k (by omega)) 0 (by omega)
    simpa [coeff] using hj
  have hJn (t : ℝ) (ht : t ∈ Set.Icc a b) :
      ‖jacMap (jac3 wall (α t).1 (α t).2.1 (α t).2.2)‖ ≤
        (L:ℝ)/(FloquetV45.S:ℝ) := by
    simpa only [hL] using jacMap_rowNorm_le (hJac t ht)
  have he := exp_step_sound L H (b-a) hh hl hu
  have hDev := remainderMatrix_sound A (fun t => jac3 wall (α t).1 (α t).2.1 (α t).2.2)
    L (FloquetV45.expI (FloquetV45.mul (FloquetV45.pt L) H)) hLn
    (fun i j x hx' => hA i j x (hsub hx')) hAa hJn he
  have hV24 (t : ℝ) (ht : t ∈ Set.Icc a b) :
      MatRel (FloquetV45.atM V 24) (matrixList (fun i j => coeff (A i j) 24 t)) := by
    have hV0 : MatRel (FloquetV45.atM V 0) (matrixList (fun i j => coeff (A i j) 0 t)) := by
      rw [hV]
      simpa [coeff] using hDev (fun _ _ => t) (fun _ _ => ht)
    exact var_prefix_general_sound D FloquetV45.wallR wall α hs (hsub ht) hα hr (hD0 t ht)
      24 hDs A hA V hV0 hVs 24 le_rfl
  have hMix (y : Fin 3 → Fin 3 → ℝ) (hy : ∀ i j, y i j ∈ Set.uIcc a b) :
      MatRel (FloquetV45.atM V 24) (matrixList (fun i j => coeff (A i j) 24 (y i j))) := by
    apply matRel_mix (FloquetV45.atM V 24) (fun i j p q => coeff (A p q) 24 (y i j))
    intro i j
    apply hV24 (y i j)
    simpa only [Set.uIcc_of_le hab.le] using hy i j
  have hWc := var_prefix_on_flow_sound Z FloquetV45.wallR wall α hs ha hα hr hZ0
    23 hZs A hA W hW hAa hWs
  have hc := flow_contDiffOn hs hα 24
  have hJ := jac3_contDiffOn wall _ _ _ 24 hc.fst hc.snd.fst hc.snd.snd
  have hAc := matrix_variation_contDiffOn A
    (fun i j t => jac3 wall (α t).1 (α t).2.1 (α t).2.2 i j) hs hA 24 hJ
  have hres := hornerM_taylor_on A hs (ne_of_lt hab) hseg 23 hAc
    (FloquetV45.atM W) (FloquetV45.atM V 24) H hh
    (fun k hk => hWc k hk) hMix
  rw [range_atM W 24 hWlen] at hres
  exact hres

#print axioms var_prefix_general_sound
#print axioms matRel_mix
#print axioms jet_from_state
#print axioms range_atM
#print axioms wall_variation_step_sound
end
end FloquetBridge
end
