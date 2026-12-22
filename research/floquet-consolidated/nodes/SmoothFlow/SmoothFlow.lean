module
public import JetDynamics
public import Mathlib.Analysis.Calculus.ContDiff.Deriv

@[expose] public section


/-! Finite-order smoothness of real solutions of the e=20 field. -/
namespace FloquetBridge

noncomputable section

theorem tanh_contDiff {n : WithTop ℕ∞} : ContDiff ℝ n Real.tanh := by
  have he : Real.tanh = fun x => Real.sinh x / Real.cosh x :=
    funext Real.tanh_eq_sinh_div_cosh
  rw [he]
  exact Real.contDiff_sinh.div Real.contDiff_cosh (fun x => (Real.cosh_pos x).ne')

private theorem smooth_step {f f' : ℝ → ℝ} {n : ℕ}
    (h : ∀ x, HasDerivAt f (f' x) x) (hf' : ContDiff ℝ n f') :
    ContDiff ℝ (n+1) f := by
  apply contDiff_succ_iff_deriv.mpr
  refine ⟨fun x => (h x).differentiableAt, ?_, ?_⟩
  · intro hn
    simp at hn
  · have he : deriv f = f' := funext fun x => (h x).deriv
    rwa [he]

theorem flow_contDiff {g h i : ℝ → ℝ} {r : ℝ}
    (dg : ∀ x, HasDerivAt g (f1 (g x) (i x)) x)
    (dh : ∀ x, HasDerivAt h (hd r (g x) (h x)) x)
    (di : ∀ x, HasDerivAt i (f3 r (g x) (h x) (i x)) x) (n : ℕ) :
    ContDiff ℝ n g ∧ ContDiff ℝ n h ∧ ContDiff ℝ n i := by
  induction n with
  | zero =>
    exact ⟨contDiff_zero.mpr (continuous_iff_continuousAt.mpr fun x => (dg x).continuousAt),
      contDiff_zero.mpr (continuous_iff_continuousAt.mpr fun x => (dh x).continuousAt),
      contDiff_zero.mpr (continuous_iff_continuousAt.mpr fun x => (di x).continuousAt)⟩
  | succ n ih =>
    obtain ⟨hg, hh, hi⟩ := ih
    have h1 : ContDiff ℝ n (fun x => f1 (g x) (i x)) := (hi.mul (contDiff_const.sub hg)).sub hg
    have h2 : ContDiff ℝ n (fun x => hd r (g x) (h x)) :=
      (hg.mul (contDiff_const.sub hh)).sub (contDiff_const.mul (tanh_contDiff.comp hh))
    have h3 : ContDiff ℝ n (fun x => f3 r (g x) (h x) (i x)) :=
      (((contDiff_const.mul (tanh_contDiff.comp hi)).mul h2).add contDiff_const).sub hi
    exact ⟨smooth_step dg h1, smooth_step dh h2, smooth_step di h3⟩

theorem solution_coeff_step {g h i : ℝ → ℝ} {n : ℕ} {t r : ℝ}
    (dg : ∀ x, HasDerivAt g (f1 (g x) (i x)) x)
    (dh : ∀ x, HasDerivAt h (hd r (g x) (h x)) x)
    (di : ∀ x, HasDerivAt i (f3 r (g x) (h x) (i x)) x) :
    ((n+1:ℕ):ℝ) * coeff g (n+1) t = coeff i n t -
      (∑ k ∈ Finset.range (n+1), coeff i k t * coeff g (n-k) t) - coeff g n t ∧
    ((n+1:ℕ):ℝ) * coeff h (n+1) t = 2 * coeff g n t -
      (∑ k ∈ Finset.range (n+1), coeff g k t * coeff h (n-k) t) -
      r * coeff (fun x => Real.tanh (h x)) n t ∧
    ((n+1:ℕ):ℝ) * coeff i (n+1) t =
      20 * (∑ k ∈ Finset.range (n+1), coeff (fun x => Real.tanh (i x)) k t *
        coeff (fun x => hd r (g x) (h x)) (n-k) t) +
      (if n = 0 then 1 else 0) - coeff i n t := by
  obtain ⟨hg, hh, hi⟩ := flow_contDiff dg dh di n
  have hhd : ContDiff ℝ n (fun x => hd r (g x) (h x)) :=
    (hg.mul (contDiff_const.sub hh)).sub (contDiff_const.mul (tanh_contDiff.comp hh))
  exact flow_coeff_step dg dh di hg.contDiffAt hh.contDiffAt hi.contDiffAt
    (tanh_contDiff.comp hh).contDiffAt (tanh_contDiff.comp hi).contDiffAt hhd.contDiffAt

#print axioms tanh_contDiff
#print axioms flow_contDiff
#print axioms solution_coeff_step
end
end FloquetBridge
end
