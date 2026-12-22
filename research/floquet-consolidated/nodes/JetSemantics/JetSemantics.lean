module
public import LocalFlow
public import JacobianCoefficients
public import IntervalHyperbolic

@[expose] public section


/-! Soundness of one checked V45 jet step for an actual local solution. -/
namespace FloquetBridge

noncomputable section
open scoped BigOperators

def JetPrimary (z : FloquetV45.Jet) (α : ℝ → State) (t : ℝ) (k : ℕ) : Prop :=
  Contains FloquetV45.S (FloquetV45.atV z.g k) (coeff (fun x => (α x).1) k t) ∧
  Contains FloquetV45.S (FloquetV45.atV z.h k) (coeff (fun x => (α x).2.1) k t) ∧
  Contains FloquetV45.S (FloquetV45.atV z.i k) (coeff (fun x => (α x).2.2) k t) ∧
  Contains FloquetV45.S (FloquetV45.atV z.a k) (coeff (fun x => Real.tanh (α x).2.1) k t) ∧
  Contains FloquetV45.S (FloquetV45.atV z.b k) (coeff (fun x => Real.tanh (α x).2.2) k t)

def JetAux (z : FloquetV45.Jet) (α : ℝ → State) (r t : ℝ) (k : ℕ) : Prop :=
  Contains FloquetV45.S (FloquetV45.atV z.c k)
    (coeff (fun x => 1 - Real.tanh (α x).2.1 ^ 2) k t) ∧
  Contains FloquetV45.S (FloquetV45.atV z.d k)
    (coeff (fun x => 1 - Real.tanh (α x).2.2 ^ 2) k t) ∧
  Contains FloquetV45.S (FloquetV45.atV z.hd k)
    (coeff (fun x => hd r (α x).1 (α x).2.1) k t)

private theorem iq (z : ℤ) : Contains FloquetV45.S (FloquetV45.q z) (z:ℝ) := by
  simp [Contains, FloquetV45.q]

private theorem isub {a b : Iv} {x y : ℝ}
    (ha : Contains FloquetV45.S a x) (hb : Contains FloquetV45.S b y) :
    Contains FloquetV45.S (FloquetV45.sub a b) (x-y) := by
  change Contains FloquetV45.S (addI a (negI b)) _
  simpa only [sub_eq_add_neg] using addI_sound ha (negI_sound hb)

private theorem imul {a b : Iv} {x y : ℝ}
    (ha : Contains FloquetV45.S a x) (hb : Contains FloquetV45.S b y) :
    Contains FloquetV45.S (FloquetV45.mul a b) (x*y) :=
  mulI_sound (by decide : 0 < FloquetV45.S) ha hb

private theorem idiv {a : Iv} {x : ℝ} (k : ℕ)
    (ha : Contains FloquetV45.S a x) :
    Contains FloquetV45.S (FloquetV45.divN a (Int.ofNat (k+1))) (x / ((k+1:ℕ):ℝ)) :=
  divN_sound (by
    change (0:ℤ) < ((k+1:ℕ):ℤ)
    exact_mod_cast Nat.zero_lt_succ k) ha

private theorem weighted_fold_sound (d i : FloquetV45.Vec) (D I : ℕ → ℝ) (k : ℕ)
    (hd' : ∀ u ≤ k, Contains FloquetV45.S (FloquetV45.atV d u) (D u))
    (hi : ∀ u ≤ k, Contains FloquetV45.S (FloquetV45.atV i (u+1)) (I (u+1))) :
    Contains FloquetV45.S
      ((List.range (k+1)).foldl (fun acc u => FloquetV45.add acc
        (FloquetV45.mul (FloquetV45.mul (FloquetV45.atV d (k-u))
          (FloquetV45.q (Int.ofNat (u+1)))) (FloquetV45.atV i (u+1)))) (FloquetV45.q 0))
      (∑ u ∈ Finset.range (k+1), (D (k-u) * ((u+1:ℕ):ℝ)) * I (u+1)) := by
  have aux (m : ℕ) (hm : m ≤ k+1) :
      Contains FloquetV45.S
        ((List.range m).foldl (fun acc u => FloquetV45.add acc
          (FloquetV45.mul (FloquetV45.mul (FloquetV45.atV d (k-u))
            (FloquetV45.q (Int.ofNat (u+1)))) (FloquetV45.atV i (u+1)))) (FloquetV45.q 0))
        (∑ u ∈ Finset.range m, (D (k-u) * ((u+1:ℕ):ℝ)) * I (u+1)) := by
    induction m with
    | zero => simpa using iq 0
    | succ m ih =>
      have hm' : m ≤ k := by omega
      have hq : Contains FloquetV45.S (FloquetV45.q (Int.ofNat (m+1))) (((m+1:ℕ):ℝ)) := by
        exact iq _
      have hi' := imul (imul (hd' (k-m) (Nat.sub_le _ _)) hq) (hi m hm')
      simpa only [List.range_succ, List.foldl_append, List.foldl_cons, List.foldl_nil,
        Finset.sum_range_succ, FloquetV45.add, addI] using
        addI_sound (ih (by omega)) hi'
  exact aux (k+1) le_rfl

private theorem tanh_product_on {f f' : ℝ → ℝ} {s : Set ℝ} (hs : IsOpen s)
    {t : ℝ} (ht : t ∈ s) (h : ∀ x ∈ s, HasDerivAt f (f' x) x) (n : ℕ)
    (hc : ContDiffAt ℝ n (fun x => 1 - Real.tanh (f x)^2) t)
    (hf' : ContDiffAt ℝ n f' t) :
    ((n+1:ℕ):ℝ) * coeff (fun x => Real.tanh (f x)) (n+1) t =
      rConv (fun k => coeff (fun x => 1 - Real.tanh (f x)^2) k t)
        (fun k => coeff f' k t) n := by
  have hd' : ∀ x ∈ s, HasDerivAt (fun y => Real.tanh (f y))
      ((1 - Real.tanh (f x)^2) * f' x) x := by
    intro x hx
    simpa only [Function.comp_def] using (tanh_hasDeriv (f x)).comp x (h x hx)
  calc
    _ = coeff (fun x => (1 - Real.tanh (f x)^2) * f' x) n t :=
      (coeff_ode_on hs ht hd' n).symm
    _ = _ := coeff_mul hc hf'

theorem jet_step_sound (z : FloquetV45.Jet) (R : Iv) (r : ℝ)
    (α : ℝ → State) {s : Set ℝ} (hs : IsOpen s) {t : ℝ} (ht : t ∈ s)
    (hα : ∀ x ∈ s, HasDerivAt α (stateField r (α x)) x)
    (n : ℕ) (variation : Bool)
    (hr : Contains FloquetV45.S R r)
    (hp : ∀ k ≤ n, JetPrimary z α t k)
    (ha : ∀ k < n, JetAux z α r t k)
    (hstep : FloquetV45.jetStep z R variation n = true) :
    JetPrimary z α t (n+1) ∧ JetAux z α r t n := by
  simp only [FloquetV45.jetStep, Bool.and_eq_true, beq_iff_eq] at hstep
  rcases hstep with ⟨⟨⟨⟨⟨⟨⟨⟨hc, hd'⟩, hu⟩, hg⟩, hh⟩, hi⟩, hA⟩, hB⟩, _⟩
  let g : ℝ → ℝ := fun x => (α x).1
  let h : ℝ → ℝ := fun x => (α x).2.1
  let i : ℝ → ℝ := fun x => (α x).2.2
  have hsmooth := (flow_contDiffOn hs hα n).contDiffAt (hs.mem_nhds ht)
  have hgs : ContDiffAt ℝ n g t := hsmooth.fst
  have hhs : ContDiffAt ℝ n h t := hsmooth.snd.fst
  have his : ContDiffAt ℝ n i t := hsmooth.snd.snd
  have hths : ContDiffAt ℝ n (fun x => Real.tanh (h x)) t := tanh_contDiff.contDiffAt.comp t hhs
  have htis : ContDiffAt ℝ n (fun x => Real.tanh (i x)) t := tanh_contDiff.contDiffAt.comp t his
  have hcs : ContDiffAt ℝ n (fun x => 1 - Real.tanh (h x)^2) t :=
    contDiffAt_const.sub (hths.pow 2)
  have hds : ContDiffAt ℝ n (fun x => 1 - Real.tanh (i x)^2) t :=
    contDiffAt_const.sub (htis.pow 2)
  have hus : ContDiffAt ℝ n (fun x => hd r (g x) (h x)) t :=
    (hgs.mul (contDiffAt_const.sub hhs)).sub (contDiffAt_const.mul hths)
  have hfs : ContDiffAt ℝ n (fun x => f3 r (g x) (h x) (i x)) t :=
    (((contDiffAt_const.mul htis).mul hus).add contDiffAt_const).sub his
  have delta : Contains FloquetV45.S (FloquetV45.q (if n = 0 then 1 else 0))
      (coeff (fun _ => 1) n t) := by
    rw [coeff_const]
    by_cases hn : n = 0 <;> simp [hn, Contains, FloquetV45.q]
  have cn : Contains FloquetV45.S (FloquetV45.atV z.c n)
      (coeff (fun x => 1 - Real.tanh (h x)^2) n t) := by
    rw [hc, coeff_tanh_square_complement hths]
    exact isub delta (convolution_sound z.a z.a _ _ n
      (fun k hk => (hp k hk).2.2.2.1) (fun k hk => (hp k hk).2.2.2.1))
  have dn : Contains FloquetV45.S (FloquetV45.atV z.d n)
      (coeff (fun x => 1 - Real.tanh (i x)^2) n t) := by
    rw [hd', coeff_tanh_square_complement htis]
    exact isub delta (convolution_sound z.b z.b _ _ n
      (fun k hk => (hp k hk).2.2.2.2) (fun k hk => (hp k hk).2.2.2.2))
  have un : Contains FloquetV45.S (FloquetV45.atV z.hd n)
      (coeff (fun x => hd r (g x) (h x)) n t) := by
    rw [hu, coeff_hd hgs hhs hths]
    exact isub (isub (imul (iq 2) (hp n le_rfl).1)
      (convolution_sound z.g z.h _ _ n (fun k hk => (hp k hk).1)
        (fun k hk => (hp k hk).2.1))) (imul hr (hp n le_rfl).2.2.2.1)
  have allC (k : ℕ) (hk : k ≤ n) : Contains FloquetV45.S (FloquetV45.atV z.c k)
      (coeff (fun x => 1 - Real.tanh (h x)^2) k t) := by
    rcases hk.eq_or_lt with he | he
    · simpa only [he] using cn
    · exact (ha k he).1
  have allD (k : ℕ) (hk : k ≤ n) : Contains FloquetV45.S (FloquetV45.atV z.d k)
      (coeff (fun x => 1 - Real.tanh (i x)^2) k t) := by
    rcases hk.eq_or_lt with he | he
    · simpa only [he] using dn
    · exact (ha k he).2.1
  have allU (k : ℕ) (hk : k ≤ n) : Contains FloquetV45.S (FloquetV45.atV z.hd k)
      (coeff (fun x => hd r (g x) (h x)) k t) := by
    rcases hk.eq_or_lt with he | he
    · simpa only [he] using un
    · exact (ha k he).2.2
  obtain ⟨cg, ch, ci⟩ := local_solution_coeff_step hs ht hα n
  have hn : (((n+1:ℕ):ℝ)) ≠ 0 := by positivity
  have gn : Contains FloquetV45.S (FloquetV45.atV z.g (n+1)) (coeff g (n+1) t) := by
    rw [hg]
    have hx := idiv n (isub (isub (hp n le_rfl).2.2.1
      (convolution_sound z.i z.g _ _ n (fun k hk => (hp k hk).2.2.1)
        (fun k hk => (hp k hk).1))) (hp n le_rfl).1)
    have he : (coeff i n t -
        (∑ k ∈ Finset.range (n+1), coeff i k t * coeff g (n-k) t) - coeff g n t) /
        ((n+1:ℕ):ℝ) = coeff g (n+1) t := (div_eq_iff hn).2 (by rw [← cg]; ring)
    exact he ▸ hx
  have hn' : Contains FloquetV45.S (FloquetV45.atV z.h (n+1)) (coeff h (n+1) t) := by
    rw [hh]
    have hx := idiv n un
    have he : coeff (fun x => hd r (g x) (h x)) n t / ((n+1:ℕ):ℝ) = coeff h (n+1) t :=
      (div_eq_iff hn).2 (by
        have he' := coeff_ode_on hs ht (fun x hx => (flow_components (hα x hx)).2.1) n
        simpa only [mul_comm] using he')
    exact he ▸ hx
  have in' : Contains FloquetV45.S (FloquetV45.atV z.i (n+1)) (coeff i (n+1) t) := by
    rw [hi]
    have hx := idiv n (isub (addI_sound
      (imul (iq 20) (convolution_sound z.b z.hd _ _ n
        (fun k hk => (hp k hk).2.2.2.2) allU)) delta) (hp n le_rfl).2.2.1)
    have he : (20 * (∑ k ∈ Finset.range (n+1), coeff (fun x => Real.tanh (i x)) k t *
        coeff (fun x => hd r (g x) (h x)) (n-k) t) +
        coeff (fun _ => 1) n t - coeff i n t) / ((n+1:ℕ):ℝ) = coeff i (n+1) t := by
      rw [coeff_const]
      apply (div_eq_iff hn).2
      simpa only [mul_comm] using ci.symm
    exact he ▸ hx
  have an : Contains FloquetV45.S (FloquetV45.atV z.a (n+1))
      (coeff (fun x => Real.tanh (h x)) (n+1) t) := by
    rw [hA]
    have hx := idiv n (convolution_sound z.c z.hd _ _ n allC allU)
    have he : rConv (fun k => coeff (fun x => 1 - Real.tanh (h x)^2) k t)
        (fun k => coeff (fun x => hd r (g x) (h x)) k t) n / ((n+1:ℕ):ℝ) =
        coeff (fun x => Real.tanh (h x)) (n+1) t := (div_eq_iff hn).2 (by
      rw [← tanh_product_on hs ht (fun x hx => (flow_components (hα x hx)).2.1) n
        hcs hus]
      ring)
    exact he ▸ hx
  have bn : Contains FloquetV45.S (FloquetV45.atV z.b (n+1))
      (coeff (fun x => Real.tanh (i x)) (n+1) t) := by
    rw [hB]
    have hx := idiv n (weighted_fold_sound z.d z.i
      (fun k => coeff (fun x => 1 - Real.tanh (i x)^2) k t)
      (fun k => coeff i k t) n allD (fun k hk => by
        by_cases he : k = n
        · simpa only [he] using in'
        · exact (hp (k+1) (by omega)).2.2.1))
    have he := local_tanh_coeff_step hs ht
      (fun x hx => (flow_components (hα x hx)).2.2) hds hfs
    have he' : (∑ u ∈ Finset.range (n+1),
        (coeff (fun x => 1 - Real.tanh (i x)^2) (n-u) t * ((u+1:ℕ):ℝ)) *
          coeff i (u+1) t) / ((n+1:ℕ):ℝ) = coeff (fun x => Real.tanh (i x)) (n+1) t :=
      (div_eq_iff hn).2 (by rw [← he]; ring)
    exact he' ▸ hx
  exact ⟨⟨gn, hn', in', an, bn⟩, ⟨cn, dn, un⟩⟩

theorem jet_initial_sound (z : FloquetV45.Jet) (X : FloquetV45.Vec)
    (α : ℝ → State) (t : ℝ) (N : ℕ) (variation : Bool)
    (hg : Contains FloquetV45.S (FloquetV45.atV X 0) (α t).1)
    (hh : Contains FloquetV45.S (FloquetV45.atV X 1) (α t).2.1)
    (hi : Contains FloquetV45.S (FloquetV45.atV X 2) (α t).2.2)
    (hhl : 2*|(FloquetV45.atV X 1).1| ≤ (FloquetV45.S/2)*2^32)
    (hhu : 2*|(FloquetV45.atV X 1).2| ≤ (FloquetV45.S/2)*2^32)
    (hil : 2*|(FloquetV45.atV X 2).1| ≤ (FloquetV45.S/2)*2^32)
    (hiu : 2*|(FloquetV45.atV X 2).2| ≤ (FloquetV45.S/2)*2^32)
    (hinit : FloquetV45.jetInit z X N variation = true) : JetPrimary z α t 0 := by
  simp only [FloquetV45.jetInit, Bool.and_eq_true, beq_iff_eq] at hinit
  obtain ⟨⟨⟨_, he⟩, ha⟩, hb⟩ := hinit
  have h0 : ∀ k, FloquetV45.atV (FloquetV45.coeffs z 0) k =
      FloquetV45.atV X k := fun k => congrArg (fun a => FloquetV45.atV a k) he
  have hg' : Contains FloquetV45.S (FloquetV45.atV z.g 0) (α t).1 := by
    have hx := h0 0
    change FloquetV45.atV z.g 0 = FloquetV45.atV X 0 at hx
    rwa [hx]
  have hh' : Contains FloquetV45.S (FloquetV45.atV z.h 0) (α t).2.1 := by
    have hx := h0 1
    change FloquetV45.atV z.h 0 = FloquetV45.atV X 1 at hx
    rwa [hx]
  have hi' : Contains FloquetV45.S (FloquetV45.atV z.i 0) (α t).2.2 := by
    have hx := h0 2
    change FloquetV45.atV z.i 0 = FloquetV45.atV X 2 at hx
    rwa [hx]
  have hc0 (f : ℝ → ℝ) : coeff f 0 t = f t := by simp [coeff]
  exact ⟨by simpa only [hc0] using hg', by simpa only [hc0] using hh',
    by simpa only [hc0] using hi',
    by rw [ha, hc0]; exact tanhI_sound hh hhl hhu,
    by rw [hb, hc0]; exact tanhI_sound hi hil hiu⟩

theorem jet_prefix_sound (z : FloquetV45.Jet) (R : Iv) (r : ℝ)
    (α : ℝ → State) {s : Set ℝ} (hs : IsOpen s) {t : ℝ} (ht : t ∈ s)
    (hα : ∀ x ∈ s, HasDerivAt α (stateField r (α x)) x)
    (variation : Bool) (hr : Contains FloquetV45.S R r)
    (h0 : JetPrimary z α t 0) (N : ℕ)
    (hsteps : ∀ k < N, FloquetV45.jetStep z R variation k = true) :
    (∀ k ≤ N, JetPrimary z α t k) ∧ (∀ k < N, JetAux z α r t k) := by
  induction N with
  | zero =>
    exact ⟨fun k hk => by simpa only [Nat.le_zero.mp hk] using h0,
      fun k hk => by omega⟩
  | succ N ih =>
    obtain ⟨hp, ha⟩ := ih (fun k hk => hsteps k (by omega))
    obtain ⟨pn, an⟩ := jet_step_sound z R r α hs ht hα N variation hr hp ha
      (hsteps N (by omega))
    constructor
    · intro k hk
      by_cases he : k = N+1
      · simpa only [he] using pn
      · exact hp k (by omega)
    · intro k hk
      by_cases he : k = N
      · simpa only [he] using an
      · exact ha k (by omega)

theorem jac_checked_prefix_sound (z : FloquetV45.Jet) (R : Iv) (r : ℝ)
    (α : ℝ → State) {s : Set ℝ} (hs : IsOpen s) {t : ℝ} (ht : t ∈ s)
    (hα : ∀ x ∈ s, HasDerivAt α (stateField r (α x)) x)
    (hr : Contains FloquetV45.S R r) (h0 : JetPrimary z α t 0) (N : ℕ)
    (hsteps : ∀ k < N, FloquetV45.jetStep z R true k = true) :
    ∀ k < N, MatRel (FloquetV45.atM z.J k)
      (matrixList (fun a b => coeff
        (fun x => jac3 r (α x).1 (α x).2.1 (α x).2.2 a b) k t)) := by
  obtain ⟨hp, ha⟩ := jet_prefix_sound z R r α hs ht hα true hr h0 N hsteps
  intro k hk
  have he : FloquetV45.atM z.J k = FloquetV45.jac z R k := by
    have hx := hsteps k hk
    simp only [FloquetV45.jetStep, Bool.and_eq_true, beq_iff_eq, if_true] at hx
    exact hx.2
  rw [he]
  have hc := (flow_contDiffOn hs hα k).contDiffAt (hs.mem_nhds ht)
  exact jac_real_enclosure z R r (fun x => (α x).1) (fun x => (α x).2.1)
    (fun x => (α x).2.2) k t hc.fst hc.snd.fst hc.snd.snd hr
    (fun n hn => (hp n (by omega)).1)
    (fun n hn => (hp n (by omega)).2.1)
    (fun n hn => (hp n (by omega)).2.2.1)
    (fun n hn => (hp n (by omega)).2.2.2.2)
    (fun n hn => (ha n (by omega)).1)
    (fun n hn => (ha n (by omega)).2.1)
    (fun n hn => (ha n (by omega)).2.2)

#print axioms weighted_fold_sound
#print axioms tanh_product_on
#print axioms jet_step_sound
#print axioms jet_initial_sound
#print axioms jet_prefix_sound
#print axioms jac_checked_prefix_sound
end
end FloquetBridge
end
