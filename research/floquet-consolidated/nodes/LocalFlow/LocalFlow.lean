module
public import SmoothFlow
public import Mathlib.Analysis.ODE.ExistUnique
public import Mathlib.Analysis.Calculus.IteratedDeriv.Lemmas

@[expose] public section


/-! Local integral curves for the real e=20 field. This is an existence
result for arbitrary initial data. It does not certify a periodic orbit. -/
namespace FloquetBridge

noncomputable section
open Filter
open scoped Topology

abbrev State := ℝ × ℝ × ℝ

def stateField (r : ℝ) (z : State) : State :=
  (f1 z.1 z.2.2, hd r z.1 z.2.1, f3 r z.1 z.2.1 z.2.2)

theorem stateField_contDiff (r : ℝ) {n : WithTop ℕ∞} : ContDiff ℝ n (stateField r) := by
  have hg : ContDiff ℝ n (fun z : State => z.1) := contDiff_fst
  have hh : ContDiff ℝ n (fun z : State => z.2.1) := contDiff_fst.comp contDiff_snd
  have hi : ContDiff ℝ n (fun z : State => z.2.2) := contDiff_snd.comp contDiff_snd
  have h1 : ContDiff ℝ n (fun z : State => f1 z.1 z.2.2) :=
    (hi.mul (contDiff_const.sub hg)).sub hg
  have h2 : ContDiff ℝ n (fun z : State => hd r z.1 z.2.1) :=
    (hg.mul (contDiff_const.sub hh)).sub (contDiff_const.mul (tanh_contDiff.comp hh))
  have h3 : ContDiff ℝ n (fun z : State => f3 r z.1 z.2.1 z.2.2) :=
    (((contDiff_const.mul (tanh_contDiff.comp hi)).mul h2).add contDiff_const).sub hi
  exact h1.prodMk (h2.prodMk h3)

theorem local_flow (r : ℝ) (z : State) (t₀ : ℝ) :
    ∃ α : ℝ → State, α t₀ = z ∧ ∃ ε > (0:ℝ),
      ∀ t ∈ Set.Ioo (t₀-ε) (t₀+ε), HasDerivAt α (stateField r (α t)) t :=
  (stateField_contDiff r).contDiffAt.exists_forall_mem_closedBall_exists_eq_forall_mem_Ioo_hasDerivAt₀ t₀

theorem wall_local_flow (z : State) (t₀ : ℝ) :
    ∃ α : ℝ → State, α t₀ = z ∧ ∃ ε > (0:ℝ),
      ∀ t ∈ Set.Ioo (t₀-ε) (t₀+ε), HasDerivAt α (stateField wall (α t)) t :=
  local_flow wall z t₀

theorem flow_components {α : ℝ → State} {r t : ℝ}
    (h : HasDerivAt α (stateField r (α t)) t) :
    HasDerivAt (fun s => (α s).1) (f1 (α t).1 (α t).2.2) t ∧
    HasDerivAt (fun s => (α s).2.1) (hd r (α t).1 (α t).2.1) t ∧
    HasDerivAt (fun s => (α s).2.2) (f3 r (α t).1 (α t).2.1 (α t).2.2) t :=
  ⟨h.fst, h.snd.fst, h.snd.snd⟩

theorem flow_contDiffOn {α : ℝ → State} {r : ℝ} {s : Set ℝ} (hs : IsOpen s)
    (h : ∀ t ∈ s, HasDerivAt α (stateField r (α t)) t) (n : ℕ) :
    ContDiffOn ℝ n α s := by
  induction n with
  | zero =>
    exact contDiffOn_zero.mpr (fun t ht => (h t ht).continuousAt.continuousWithinAt)
  | succ n ih =>
    rw [Nat.cast_succ]
    apply (contDiffOn_succ_iff_deriv_of_isOpen hs).2
    refine ⟨fun t ht => (h t ht).differentiableAt.differentiableWithinAt, ?_, ?_⟩
    · intro hn
      simp at hn
    · have he : Set.EqOn (deriv α) (fun t => stateField r (α t)) s :=
        fun t ht => (h t ht).deriv
      exact ((stateField_contDiff r).comp_contDiffOn ih).congr he

theorem coeff_ode_on {f f' : ℝ → ℝ} {s : Set ℝ} (hs : IsOpen s) {t : ℝ} (ht : t ∈ s)
    (h : ∀ x ∈ s, HasDerivAt f (f' x) x) (n : ℕ) :
    coeff f' n t = (n+1:ℕ) * coeff f (n+1) t := by
  have he : deriv f =ᶠ[𝓝 t] f' := (hs.eventually_mem ht).mono fun x hx => (h x hx).deriv
  have hc : coeff (deriv f) n t = coeff f' n t := by
    unfold coeff
    rw [he.iteratedDeriv_eq n]
  exact hc.symm.trans (coeff_deriv f n t)

theorem local_tanh_coeff_step {f f' : ℝ → ℝ} {s : Set ℝ} (hs : IsOpen s)
    {t : ℝ} (ht : t ∈ s) (h : ∀ x ∈ s, HasDerivAt f (f' x) x) {n : ℕ}
    (hc : ContDiffAt ℝ n (fun x => 1 - Real.tanh (f x)^2) t)
    (hf' : ContDiffAt ℝ n f' t) :
    ((n+1:ℕ):ℝ) * coeff (fun x => Real.tanh (f x)) (n+1) t =
      ∑ i ∈ Finset.range (n+1),
        (coeff (fun x => 1 - Real.tanh (f x)^2) (n-i) t * ((i+1:ℕ):ℝ)) *
          coeff f (i+1) t := by
  have hd : ∀ x ∈ s, HasDerivAt (fun y => Real.tanh (f y))
      (f' x * (1 - Real.tanh (f x)^2)) x := by
    intro x hx
    simpa only [Function.comp_def, mul_comm] using (tanh_hasDeriv (f x)).comp x (h x hx)
  calc
    _ = coeff (fun x => f' x * (1 - Real.tanh (f x)^2)) n t :=
      (coeff_ode_on hs ht hd n).symm
    _ = ∑ i ∈ Finset.range (n+1),
        coeff f' i t * coeff (fun x => 1 - Real.tanh (f x)^2) (n-i) t :=
      coeff_mul hf' hc
    _ = _ := by
      apply Finset.sum_congr rfl
      intro i _
      rw [coeff_ode_on hs ht h i]
      ring

theorem local_solution_coeff_step {α : ℝ → State} {r t : ℝ} {s : Set ℝ}
    (hs : IsOpen s) (ht : t ∈ s)
    (h : ∀ x ∈ s, HasDerivAt α (stateField r (α x)) x) (n : ℕ) :
    let g := fun x => (α x).1
    let u := fun x => (α x).2.1
    let i := fun x => (α x).2.2
    ((n+1:ℕ):ℝ) * coeff g (n+1) t = coeff i n t -
      (∑ k ∈ Finset.range (n+1), coeff i k t * coeff g (n-k) t) - coeff g n t ∧
    ((n+1:ℕ):ℝ) * coeff u (n+1) t = 2 * coeff g n t -
      (∑ k ∈ Finset.range (n+1), coeff g k t * coeff u (n-k) t) -
      r * coeff (fun x => Real.tanh (u x)) n t ∧
    ((n+1:ℕ):ℝ) * coeff i (n+1) t =
      20 * (∑ k ∈ Finset.range (n+1), coeff (fun x => Real.tanh (i x)) k t *
        coeff (fun x => hd r (g x) (u x)) (n-k) t) +
      (if n = 0 then 1 else 0) - coeff i n t := by
  dsimp only
  have hc := (flow_contDiffOn hs h n).contDiffAt (hs.mem_nhds ht)
  have hg : ContDiffAt ℝ n (fun x => (α x).1) t := hc.fst
  have hu : ContDiffAt ℝ n (fun x => (α x).2.1) t := hc.snd.fst
  have hi : ContDiffAt ℝ n (fun x => (α x).2.2) t := hc.snd.snd
  have hth : ContDiffAt ℝ n (fun x => Real.tanh (α x).2.1) t :=
    tanh_contDiff.contDiffAt.comp t hu
  have hti : ContDiffAt ℝ n (fun x => Real.tanh (α x).2.2) t :=
    tanh_contDiff.contDiffAt.comp t hi
  have hhd : ContDiffAt ℝ n (fun x => hd r (α x).1 (α x).2.1) t :=
    (hg.mul (contDiffAt_const.sub hu)).sub (contDiffAt_const.mul hth)
  have dg := fun x hx => (flow_components (h x hx)).1
  have du := fun x hx => (flow_components (h x hx)).2.1
  have di := fun x hx => (flow_components (h x hx)).2.2
  exact ⟨(coeff_ode_on hs ht dg n).symm.trans (coeff_f1 hg hi),
    (coeff_ode_on hs ht du n).symm.trans (coeff_hd hg hu hth),
    (coeff_ode_on hs ht di n).symm.trans (coeff_f3 hi hti hhd)⟩

theorem local_flow_unique {α β : ℝ → State} {r t₀ : ℝ}
    (ha : ∀ᶠ t in 𝓝 t₀, HasDerivAt α (stateField r (α t)) t)
    (hb : ∀ᶠ t in 𝓝 t₀, HasDerivAt β (stateField r (β t)) t)
    (he : α t₀ = β t₀) : α =ᶠ[𝓝 t₀] β := by
  have ha0 := ha.self_of_nhds
  have hb0 := hb.self_of_nhds
  have hf : ContDiffAt ℝ 1 (stateField r) (α t₀) := (stateField_contDiff r).contDiffAt
  obtain ⟨K, s, hs, hK⟩ := hf.exists_lipschitzOnWith
  have hα : ∀ᶠ t in 𝓝 t₀, α t ∈ s := ha0.continuousAt hs
  have hβ : ∀ᶠ t in 𝓝 t₀, β t ∈ s := by
    apply hb0.continuousAt
    rwa [← he]
  exact ODE_solution_unique_of_eventually (v := fun _ => stateField r) (s := fun _ => s)
    (Filter.Eventually.of_forall fun _ => hK) (ha.and hα) (hb.and hβ) he

#print axioms stateField_contDiff
#print axioms local_flow
#print axioms wall_local_flow
#print axioms flow_components
#print axioms flow_contDiffOn
#print axioms local_solution_coeff_step
#print axioms local_tanh_coeff_step
#print axioms local_flow_unique
end
end FloquetBridge
end
