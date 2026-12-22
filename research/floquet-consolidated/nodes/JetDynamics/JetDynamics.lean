module
public import FlowBridge
public import TaylorBridge

@[expose] public section


/-! Real coefficient identities for the auxiliary tanh jets used by V45.
The regularity hypotheses are explicit. Establishing them for the full flow
and bounding the truncation error on every step remain separate obligations. -/
namespace FloquetBridge

noncomputable section

theorem coeff_const (c : ℝ) (n : ℕ) (t : ℝ) :
    coeff (fun _ => c) n t = if n = 0 then c else 0 := by
  unfold coeff
  rw [iteratedDeriv_const]
  split <;> simp_all

theorem coeff_add {f g : ℝ → ℝ} {n : ℕ} {t : ℝ}
    (hf : ContDiffAt ℝ n f t) (hg : ContDiffAt ℝ n g t) :
    coeff (f + g) n t = coeff f n t + coeff g n t := by
  unfold coeff
  rw [iteratedDeriv_add hf hg, add_div]

theorem coeff_sub {f g : ℝ → ℝ} {n : ℕ} {t : ℝ}
    (hf : ContDiffAt ℝ n f t) (hg : ContDiffAt ℝ n g t) :
    coeff (f - g) n t = coeff f n t - coeff g n t := by
  unfold coeff
  rw [iteratedDeriv_sub hf hg, sub_div]

theorem coeff_scale {f : ℝ → ℝ} {n : ℕ} {t : ℝ} (c : ℝ)
    (hf : ContDiffAt ℝ n f t) :
    coeff (fun x => c * f x) n t = c * coeff f n t := by
  unfold coeff
  rw [iteratedDeriv_const_mul c hf]
  ring

theorem coeff_tanh_step {f f' : ℝ → ℝ}
    (h : ∀ t, HasDerivAt f (f' t) t) {n : ℕ} {t : ℝ}
    (hc : ContDiffAt ℝ n (fun x => 1 - Real.tanh (f x)^2) t)
    (hf' : ContDiffAt ℝ n f' t) :
    ((n+1:ℕ):ℝ) * coeff (fun x => Real.tanh (f x)) (n+1) t =
      ∑ i ∈ Finset.range (n+1),
        (coeff (fun x => 1 - Real.tanh (f x)^2) (n-i) t * ((i+1:ℕ):ℝ)) *
          coeff f (i+1) t := by
  have ht : ∀ x, HasDerivAt (fun y => Real.tanh (f y))
      (f' x * (1 - Real.tanh (f x)^2)) x := by
    intro x
    simpa only [Function.comp_def, mul_comm] using (tanh_hasDeriv (f x)).comp x (h x)
  calc
    _ = coeff (fun x => f' x * (1 - Real.tanh (f x)^2)) n t :=
      (coeff_ode _ _ ht n t).symm
    _ = ∑ i ∈ Finset.range (n+1),
        coeff f' i t * coeff (fun x => 1 - Real.tanh (f x)^2) (n-i) t :=
      coeff_mul hf' hc
    _ = _ := by
      apply Finset.sum_congr rfl
      intro i _
      rw [coeff_ode f f' h i t]
      ring

theorem coeff_tanh_square_complement {f : ℝ → ℝ} {n : ℕ} {t : ℝ}
    (hf : ContDiffAt ℝ n (fun x => Real.tanh (f x)) t) :
    coeff ((fun x => 1 - Real.tanh (f x)^2)) n t =
      coeff (fun _ => 1) n t -
        ∑ i ∈ Finset.range (n+1),
          coeff (fun x => Real.tanh (f x)) i t *
            coeff (fun x => Real.tanh (f x)) (n-i) t := by
  have hh := hf.mul hf
  have he : (fun x => Real.tanh (f x)^2) =
      (fun x => Real.tanh (f x)) * (fun x => Real.tanh (f x)) := by
    funext x
    simp only [Pi.mul_apply, pow_two]
  change coeff (fun x => 1 - Real.tanh (f x)^2) n t = _
  have hs : ContDiffAt ℝ n (fun x => Real.tanh (f x)^2) t := hf.pow 2
  unfold coeff
  rw [iteratedDeriv_fun_sub (contDiffAt_const) hs, sub_div]
  change coeff (fun _ => 1) n t - coeff (fun x => Real.tanh (f x)^2) n t = _
  rw [he, coeff_mul hf hf]
  rfl

theorem coeff_f1 {g i : ℝ → ℝ} {n : ℕ} {t : ℝ}
    (hg : ContDiffAt ℝ n g t) (hi : ContDiffAt ℝ n i t) :
    coeff (fun x => f1 (g x) (i x)) n t = coeff i n t -
      (∑ k ∈ Finset.range (n+1), coeff i k t * coeff g (n-k) t) - coeff g n t := by
  have he : (fun x => f1 (g x) (i x)) = (i - i*g) - g := by
    funext x
    simp only [f1, Pi.sub_apply, Pi.mul_apply]
    ring
  have hprod : ContDiffAt ℝ n (i*g) t := hi.mul hg
  have hsub : ContDiffAt ℝ n (i-i*g) t := hi.sub hprod
  rw [he, coeff_sub hsub hg, coeff_sub hi hprod, coeff_mul hi hg]

theorem coeff_hd {g h : ℝ → ℝ} {n : ℕ} {t r : ℝ}
    (hg : ContDiffAt ℝ n g t) (hh : ContDiffAt ℝ n h t)
    (hth : ContDiffAt ℝ n (fun x => Real.tanh (h x)) t) :
    coeff (fun x => hd r (g x) (h x)) n t = 2 * coeff g n t -
      (∑ k ∈ Finset.range (n+1), coeff g k t * coeff h (n-k) t) -
      r * coeff (fun x => Real.tanh (h x)) n t := by
  have he : (fun x => hd r (g x) (h x)) =
      ((fun x => 2 * g x) - g*h) - (fun x => r * Real.tanh (h x)) := by
    funext x
    simp only [hd, Pi.sub_apply, Pi.mul_apply]
    ring
  have h2 : ContDiffAt ℝ n (fun x => 2 * g x) t := contDiffAt_const.mul hg
  have hp : ContDiffAt ℝ n (g*h) t := hg.mul hh
  have hs : ContDiffAt ℝ n ((fun x => 2 * g x) - g*h) t := h2.sub hp
  have hr : ContDiffAt ℝ n (fun x => r * Real.tanh (h x)) t := contDiffAt_const.mul hth
  rw [he, coeff_sub hs hr, coeff_sub h2 hp, coeff_scale 2 hg, coeff_mul hg hh, coeff_scale r hth]

theorem coeff_f3 {g h i : ℝ → ℝ} {n : ℕ} {t r : ℝ}
    (hi : ContDiffAt ℝ n i t)
    (hti : ContDiffAt ℝ n (fun x => Real.tanh (i x)) t)
    (hhd : ContDiffAt ℝ n (fun x => hd r (g x) (h x)) t) :
    coeff (fun x => f3 r (g x) (h x) (i x)) n t =
      20 * (∑ k ∈ Finset.range (n+1), coeff (fun x => Real.tanh (i x)) k t *
        coeff (fun x => hd r (g x) (h x)) (n-k) t) +
      (if n = 0 then 1 else 0) - coeff i n t := by
  have he : (fun x => f3 r (g x) (h x) (i x)) =
      ((fun x => 20 * (Real.tanh (i x) * hd r (g x) (h x))) + (fun _ => 1)) - i := by
    funext x
    simp only [f3, Pi.sub_apply, Pi.add_apply]
    ring
  have hp : ContDiffAt ℝ n (fun x => Real.tanh (i x) * hd r (g x) (h x)) t := hti.mul hhd
  have hs : ContDiffAt ℝ n (fun x => 20 * (Real.tanh (i x) * hd r (g x) (h x))) t :=
    contDiffAt_const.mul hp
  have ha : ContDiffAt ℝ n ((fun x => 20 * (Real.tanh (i x) * hd r (g x) (h x))) +
      (fun _ => 1)) t := hs.add contDiffAt_const
  have hp' : coeff (fun x => Real.tanh (i x) * hd r (g x) (h x)) n t =
      ∑ k ∈ Finset.range (n+1), coeff (fun x => Real.tanh (i x)) k t *
        coeff (fun x => hd r (g x) (h x)) (n-k) t := coeff_mul hti hhd
  rw [he, coeff_sub ha hi, coeff_add hs contDiffAt_const,
    coeff_scale 20 hp, coeff_const, hp']

theorem flow_coeff_step {g h i : ℝ → ℝ} {n : ℕ} {t r : ℝ}
    (dg : ∀ x, HasDerivAt g (f1 (g x) (i x)) x)
    (dh : ∀ x, HasDerivAt h (hd r (g x) (h x)) x)
    (di : ∀ x, HasDerivAt i (f3 r (g x) (h x) (i x)) x)
    (hg : ContDiffAt ℝ n g t) (hh : ContDiffAt ℝ n h t) (hi : ContDiffAt ℝ n i t)
    (hth : ContDiffAt ℝ n (fun x => Real.tanh (h x)) t)
    (hti : ContDiffAt ℝ n (fun x => Real.tanh (i x)) t)
    (hhd : ContDiffAt ℝ n (fun x => hd r (g x) (h x)) t) :
    ((n+1:ℕ):ℝ) * coeff g (n+1) t = coeff i n t -
      (∑ k ∈ Finset.range (n+1), coeff i k t * coeff g (n-k) t) - coeff g n t ∧
    ((n+1:ℕ):ℝ) * coeff h (n+1) t = 2 * coeff g n t -
      (∑ k ∈ Finset.range (n+1), coeff g k t * coeff h (n-k) t) -
      r * coeff (fun x => Real.tanh (h x)) n t ∧
    ((n+1:ℕ):ℝ) * coeff i (n+1) t =
      20 * (∑ k ∈ Finset.range (n+1), coeff (fun x => Real.tanh (i x)) k t *
        coeff (fun x => hd r (g x) (h x)) (n-k) t) +
      (if n = 0 then 1 else 0) - coeff i n t := by
  exact ⟨(coeff_ode _ _ dg n t).symm.trans (coeff_f1 hg hi),
    (coeff_ode _ _ dh n t).symm.trans (coeff_hd hg hh hth),
    (coeff_ode _ _ di n t).symm.trans (coeff_f3 hi hti hhd)⟩

#print axioms coeff_tanh_step
#print axioms coeff_tanh_square_complement
#print axioms coeff_f1
#print axioms coeff_hd
#print axioms coeff_f3
#print axioms flow_coeff_step
end
end FloquetBridge
end
