module
public import LocalVariations
public import FlowTaylor
public import HornerBridge

@[expose] public section


/-! The integer Horner evaluator encloses a real Taylor step when the
normalized remainder coefficient is enclosed on the time segment. -/
namespace FloquetBridge

noncomputable section
open scoped BigOperators

private theorem horner_append_pair (xs : List ℝ) (x y h : ℝ) :
    hornerReal (xs ++ [x,y]) h = hornerReal (xs ++ [x+y*h]) h := by
  simp [hornerReal, List.reverse_append, List.foldl_append]

private theorem horner_foldr (xs : List ℝ) (y h : ℝ) :
    hornerReal (xs ++ [y]) h = xs.foldr (fun a b => a + b*h) y := by
  induction xs using List.reverseRecOn generalizing y with
  | nil => simp [hornerReal]
  | append_singleton xs x ih =>
    rw [List.append_assoc, show [x] ++ [y] = [x,y] from rfl, horner_append_pair, ih]
    simp only [List.foldr_append, List.foldr_cons, List.foldr_nil]

private theorem foldr_range_horner (f : ℕ → ℝ) (n : ℕ) (r h : ℝ) :
    ((List.range n).map f).foldr (fun a b => a+b*h) r =
      (∑ k ∈ Finset.range n, f k * h^k) + r*h^n := by
  induction n generalizing r with
  | zero => simp
  | succ n ih =>
    rw [List.range_succ, List.map_append, List.foldr_append]
    simp only [List.map_cons, List.map_nil, List.foldr_cons, List.foldr_nil, ih,
      Finset.sum_range_succ, pow_succ]
    ring

theorem horner_taylor_on {f : ℝ → ℝ} {s : Set ℝ} (hs : IsOpen s)
    {a b : ℝ} (hab : a ≠ b) (hsub : Set.uIcc a b ⊆ s) (n : ℕ)
    (hf : ContDiffOn ℝ (n+1) f s) :
    ∃ y ∈ Set.uIcc a b,
      hornerReal (((List.range (n+1)).map (fun k => coeff f k a)) ++
        [coeff f (n+1) y]) (b-a) = f b := by
  obtain ⟨y, hy, he⟩ := taylor_mean_remainder_lagrange_iteratedDeriv hab
    (hf.mono hsub)
  have hp : taylorWithinEval f n (Set.uIcc a b) a b = polynomial f n a b := by
    rw [taylor_within_apply]
    unfold polynomial
    apply Finset.sum_congr rfl
    intro k hk
    have hk' : k ≤ n+1 := Nat.le_of_lt (Finset.mem_range.mp hk)
    have hfk : ContDiffAt ℝ k f a :=
      ((hf.of_le (by exact_mod_cast hk')).contDiffAt
        (hs.mem_nhds (hsub Set.left_mem_uIcc)))
    rw [iteratedDerivWithin_eq_iteratedDeriv (uniqueDiffOn_uIcc hab) hfk Set.left_mem_uIcc]
    simp only [smul_eq_mul, coeff, div_eq_mul_inv]
    ring
  rw [hp] at he
  refine ⟨y, ⟨le_of_lt hy.1, le_of_lt hy.2⟩, ?_⟩
  rw [horner_foldr, foldr_range_horner]
  change (∑ k ∈ Finset.range (n+1), coeff f k a * (b-a)^k) +
    coeff f (n+1) y * (b-a)^(n+1) = f b
  unfold polynomial at he
  unfold coeff at *
  calc
    _ = (∑ k ∈ Finset.range (n+1), iteratedDeriv k f a / (k.factorial:ℝ) * (b-a)^k) +
      iteratedDeriv (n+1) f y * (b-a)^(n+1) / ((n+1).factorial:ℝ) := by ring
    _ = _ := by linarith only [he]

private theorem map_related {α β γ : Type*} (R : β → γ → Prop)
    (xs : List α) (f : α → β) (g : α → γ)
    (h : ∀ x ∈ xs, R (f x) (g x)) : List.Forall₂ R (xs.map f) (xs.map g) := by
  induction xs with
  | nil => exact .nil
  | cons x xs ih =>
    exact .cons (h x (by simp)) (ih (fun y hy => h y (by simp [hy])))

theorem hornerV_taylor_on {f : ℝ → ℝ} {s : Set ℝ} (hs : IsOpen s)
    {a b : ℝ} (hab : a ≠ b) (hsub : Set.uIcc a b ⊆ s) (n j : ℕ)
    (hf : ContDiffOn ℝ (n+1) f s) (C : ℕ → FloquetV45.Vec) (D : FloquetV45.Vec)
    (H : Iv) (hH : Contains FloquetV45.S H (b-a))
    (hC : ∀ k ≤ n, j < (C k).length ∧
      Contains FloquetV45.S (FloquetV45.atV (C k) j) (coeff f k a))
    (hD : ∀ y ∈ Set.uIcc a b, j < D.length ∧
      Contains FloquetV45.S (FloquetV45.atV D j) (coeff f (n+1) y)) :
    Contains FloquetV45.S
      (FloquetV45.atV (FloquetV45.hornerV (((List.range (n+1)).map C) ++ [D]) H) j)
      (f b) := by
  obtain ⟨y, hy, he⟩ := horner_taylor_on hs hab hsub n hf
  have hr : List.Forall₂
      (fun v x => j < v.length ∧ Contains FloquetV45.S (FloquetV45.atV v j) x)
      (((List.range (n+1)).map C) ++ [D])
      (((List.range (n+1)).map (fun k => coeff f k a)) ++ [coeff f (n+1) y]) := by
    apply List.rel_append
    · apply map_related
      intro k hk
      exact hC k (Nat.lt_succ_iff.mp (List.mem_range.mp hk))
    · exact .cons (hD y hy) .nil
  have hx := hornerV_sound (j := j) (A := ((List.range (n+1)).map C) ++ [D])
    (by simp) hr hH
  rw [he] at hx
  exact hx

def stateCoord (j : Fin 3) (z : State) : ℝ := (![z.1,z.2.1,z.2.2] : Vec3) j

def StateRel (X : FloquetV45.Vec) (z : State) : Prop :=
  Contains FloquetV45.S (FloquetV45.atV X 0) z.1 ∧
  Contains FloquetV45.S (FloquetV45.atV X 1) z.2.1 ∧
  Contains FloquetV45.S (FloquetV45.atV X 2) z.2.2

def TanhRange (X : FloquetV45.Vec) : Prop :=
  2*|(FloquetV45.atV X 1).1| ≤ (FloquetV45.S/2)*2^32 ∧
  2*|(FloquetV45.atV X 1).2| ≤ (FloquetV45.S/2)*2^32 ∧
  2*|(FloquetV45.atV X 2).1| ≤ (FloquetV45.S/2)*2^32 ∧
  2*|(FloquetV45.atV X 2).2| ≤ (FloquetV45.S/2)*2^32

private theorem primary_coord {z : FloquetV45.Jet} {α : ℝ → State} {t : ℝ} {k : ℕ}
    (hp : JetPrimary z α t k) (j : Fin 3) :
    j.val < (FloquetV45.coeffs z k).length ∧
      Contains FloquetV45.S (FloquetV45.atV (FloquetV45.coeffs z k) j.val)
        (coeff (fun x => stateCoord j (α x)) k t) := by
  fin_cases j
  · simpa [FloquetV45.coeffs, FloquetV45.atV, stateCoord] using
      (show True ∧ _ from ⟨trivial, hp.1⟩)
  · simpa [FloquetV45.coeffs, FloquetV45.atV, stateCoord] using
      (show True ∧ _ from ⟨trivial, hp.2.1⟩)
  · simpa [FloquetV45.coeffs, FloquetV45.atV, stateCoord] using
      (show True ∧ _ from ⟨trivial, hp.2.2.1⟩)

private theorem coord_smooth {α : ℝ → State} {s : Set ℝ} (n : ℕ)
    (h : ContDiffOn ℝ n α s) (j : Fin 3) :
    ContDiffOn ℝ n (fun x => stateCoord j (α x)) s := by
  fin_cases j
  · simpa [stateCoord] using h.fst
  · simpa [stateCoord] using h.snd.fst
  · simpa [stateCoord] using h.snd.snd

theorem checked_state_step (A D : FloquetV45.Jet) (R : Iv) (r : ℝ)
    (center tube : FloquetV45.Vec) (H : Iv) (α : ℝ → State)
    {s : Set ℝ} (hs : IsOpen s) {a b : ℝ} (hab : a ≠ b) (hsub : Set.uIcc a b ⊆ s)
    (hα : ∀ x ∈ s, HasDerivAt α (stateField r (α x)) x)
    (hr : Contains FloquetV45.S R r) (hh : Contains FloquetV45.S H (b-a))
    (hc : StateRel center (α a)) (ht : ∀ x ∈ Set.uIcc a b, StateRel tube (α x))
    (hcr : TanhRange center) (htr : TanhRange tube)
    (hAi : FloquetV45.jetInit A center 24 false = true)
    (hDi : FloquetV45.jetInit D tube 24 true = true)
    (hAs : ∀ k < 24, FloquetV45.jetStep A R false k = true)
    (hDs : ∀ k < 24, FloquetV45.jetStep D R true k = true) :
    ∀ j : Fin 3, Contains FloquetV45.S
      (FloquetV45.atV (FloquetV45.hornerV
        (((List.range 24).map (FloquetV45.coeffs A)) ++ [FloquetV45.coeffs D 24]) H) j.val)
      (stateCoord j (α b)) := by
  have ha : a ∈ s := hsub Set.left_mem_uIcc
  have h0 := jet_initial_sound A center α a 24 false hc.1 hc.2.1 hc.2.2
    hcr.1 hcr.2.1 hcr.2.2.1 hcr.2.2.2 hAi
  have hp := (jet_prefix_sound A R r α hs ha hα false hr h0 24 hAs).1
  have hd (y : ℝ) (hy : y ∈ Set.uIcc a b) : JetPrimary D α y 24 := by
    have hy0 := ht y hy
    have hd0 := jet_initial_sound D tube α y 24 true hy0.1 hy0.2.1 hy0.2.2
      htr.1 htr.2.1 htr.2.2.1 htr.2.2.2 hDi
    exact (jet_prefix_sound D R r α hs (hsub hy) hα true hr hd0 24 hDs).1 24 le_rfl
  intro j
  exact hornerV_taylor_on hs hab hsub 23 j.val
    (coord_smooth 24 (flow_contDiffOn hs hα 24) j)
    (FloquetV45.coeffs A) (FloquetV45.coeffs D 24) H hh
    (fun k hk => primary_coord (hp k (by omega)) j)
    (fun y hy => primary_coord (hd y hy) j)

#print axioms horner_taylor_on
#print axioms hornerV_taylor_on
#print axioms checked_state_step
end
end FloquetBridge
end
