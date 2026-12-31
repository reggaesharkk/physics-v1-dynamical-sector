import Mathlib

namespace FloquetV27
open scoped BigOperators
set_option maxHeartbeats 4000000

noncomputable def coeff (n : ℕ) (f : ℝ → ℝ) (t : ℝ) : ℝ :=
  iteratedDeriv n f t / (Nat.factorial n : ℝ)

noncomputable def conv (n : ℕ) (a b : ℕ → ℝ) : ℝ :=
  ∑ i ∈ Finset.range (n+1), a i * b (n-i)

noncomputable def delta (n : ℕ) : ℝ := if n = 0 then 1 else 0

theorem coeff_const (n : ℕ) (c t : ℝ) :
    coeff n (fun _ => c) t = if n = 0 then c else 0 := by
  unfold coeff
  rw [iteratedDeriv_const]
  split <;> simp_all

theorem coeff_add (n : ℕ) (f g : ℝ → ℝ) (t : ℝ)
    (hf : ContDiffAt ℝ n f t) (hg : ContDiffAt ℝ n g t) :
    coeff n (f+g) t = coeff n f t + coeff n g t := by
  simp only [coeff, iteratedDeriv_add hf hg, add_div]

theorem coeff_sub (n : ℕ) (f g : ℝ → ℝ) (t : ℝ)
    (hf : ContDiffAt ℝ n f t) (hg : ContDiffAt ℝ n g t) :
    coeff n (f-g) t = coeff n f t - coeff n g t := by
  simp only [coeff, iteratedDeriv_sub hf hg, sub_div]

theorem coeff_scale (n : ℕ) (f : ℝ → ℝ) (c t : ℝ)
    (hf : ContDiffAt ℝ n f t) :
    coeff n (fun x => c * f x) t = c * coeff n f t := by
  simp only [coeff, iteratedDeriv_const_mul c hf]
  ring

-- This is the normalized Leibniz rule, exactly the convolution dot(a,b,n).
theorem coeff_mul (n : ℕ) (f g : ℝ → ℝ) (t : ℝ)
    (hf : ContDiffAt ℝ n f t) (hg : ContDiffAt ℝ n g t) :
    coeff n (f*g) t = conv n (fun i => coeff i f t) (fun i => coeff i g t) := by
  unfold coeff conv
  rw [iteratedDeriv_mul hf hg, Finset.sum_div]
  apply Finset.sum_congr rfl
  intro i hi
  have hin : i ≤ n := Nat.le_of_lt_succ (Finset.mem_range.mp hi)
  have hchoose : (n.choose i : ℝ) * (Nat.factorial i : ℝ) *
      (Nat.factorial (n-i) : ℝ) = (Nat.factorial n : ℝ) := by
    exact_mod_cast Nat.choose_mul_factorial_mul_factorial hin
  have hfn : (Nat.factorial n : ℝ) ≠ 0 := by exact_mod_cast Nat.factorial_ne_zero n
  have hfi : (Nat.factorial i : ℝ) ≠ 0 := by exact_mod_cast Nat.factorial_ne_zero i
  have hfj : (Nat.factorial (n-i) : ℝ) ≠ 0 := by exact_mod_cast Nat.factorial_ne_zero (n-i)
  field_simp [hfn,hfi,hfj]
  rw [← hchoose] <;> ring

theorem coeff_shift (n : ℕ) (f : ℝ → ℝ) (t : ℝ) :
    coeff (n+1) f t = coeff n (deriv f) t / (n+1 : ℝ) := by
  unfold coeff
  rw [iteratedDeriv_succ', Nat.factorial_succ]
  push_cast
  have hn : (Nat.factorial n : ℝ) ≠ 0 := by exact_mod_cast Nat.factorial_ne_zero n
  have hk : (n : ℝ)+1 ≠ 0 := by positivity
  field_simp [hn,hk] <;> ring

-- Same proof as the accepted physical derivative lemma.
theorem tanh_derivative (x : ℝ) :
    HasDerivAt Real.tanh (1 - Real.tanh x ^ 2) x := by
  have hc : Real.cosh x ≠ 0 := ne_of_gt (Real.cosh_pos x)
  have hd := (Real.hasDerivAt_sinh x).div (Real.hasDerivAt_cosh x) hc
  convert hd using 1
  all_goals
    first
    | (funext y; exact Real.tanh_eq_sinh_div_cosh y)
    | (rw [Real.tanh_eq_sinh_div_cosh]; field_simp [hc] <;> ring)

theorem tanh_chain (f : ℝ → ℝ) (hf : Differentiable ℝ f) :
    deriv (fun x => Real.tanh (f x)) =
      (1 - (fun x => Real.tanh (f x)) * (fun x => Real.tanh (f x))) * deriv f := by
  funext x
  have h := ((tanh_derivative (f x)).comp x (hf x).hasDerivAt).deriv
  simpa [Function.comp_def, Pi.mul_apply, Pi.sub_apply, pow_two] using h

-- The next three gates mirror the corrected state jet formulas.
-- Smoothness is explicit; later work must derive it for the actual flow.
theorem gamma_recurrence (n : ℕ) (g I : ℝ → ℝ) (t : ℝ)
    (hg : ContDiffAt ℝ n g t) (hI : ContDiffAt ℝ n I t)
    (hode : deriv g = I - I*g - g) :
    coeff (n+1) g t = (coeff n I t -
      conv n (fun i => coeff i I t) (fun i => coeff i g t) - coeff n g t) / (n+1 : ℝ) := by
  rw [coeff_shift, hode, coeff_sub n (I - I*g) g t (hI.sub (hI.mul hg)) hg,
    coeff_sub n I (I*g) t hI (hI.mul hg), coeff_mul n I g t hI hg]

theorem wall_recurrence (n : ℕ) (g H a : ℝ → ℝ) (R t : ℝ)
    (hg : ContDiffAt ℝ n g t) (hH : ContDiffAt ℝ n H t)
    (ha : ContDiffAt ℝ n a t)
    (hode : deriv H = (fun x => 2*g x) - g*H - (fun x => R*a x)) :
    coeff (n+1) H t = (2*coeff n g t -
      conv n (fun i => coeff i g t) (fun i => coeff i H t) - R*coeff n a t) / (n+1 : ℝ) := by
  have h2 : ContDiffAt ℝ n (fun x => 2*g x) t := contDiffAt_const.mul hg
  have hR : ContDiffAt ℝ n (fun x => R*a x) t := contDiffAt_const.mul ha
  rw [coeff_shift, hode, coeff_sub n ((fun x => 2*g x) - g*H) (fun x => R*a x) t
      (h2.sub (hg.mul hH)) hR,
    coeff_sub n (fun x => 2*g x) (g*H) t h2 (hg.mul hH), coeff_mul n g H t hg hH,
    coeff_scale n g 2 t hg, coeff_scale n a R t ha]

theorem intensity_recurrence (n : ℕ) (I b v : ℝ → ℝ) (t : ℝ)
    (hI : ContDiffAt ℝ n I t) (hb : ContDiffAt ℝ n b t)
    (hv : ContDiffAt ℝ n v t)
    (hode : deriv I = (fun x => 20*(b*v) x) + 1 - I) :
    coeff (n+1) I t = (20*conv n (fun i => coeff i b t) (fun i => coeff i v t) +
      delta n - coeff n I t) / (n+1 : ℝ) := by
  have h1 : ContDiffAt ℝ n (1 : ℝ → ℝ) t := contDiffAt_const
  have h20 : ContDiffAt ℝ n (fun x => 20*(b*v) x) t := contDiffAt_const.mul (hb.mul hv)
  have c1 : coeff n (1 : ℝ → ℝ) t = delta n := coeff_const n 1 t
  rw [coeff_shift, hode, coeff_sub n ((fun x => 20*(b*v) x) + 1) I t (h20.add h1) hI,
    coeff_add n (fun x => 20*(b*v) x) (1 : ℝ → ℝ) t h20 h1, coeff_scale n (b*v) 20 t (hb.mul hv),
    coeff_mul n b v t hb hv, c1]

-- Coefficients of sech² = 1-tanh² and a' = sech² * f'.
theorem sech2_recurrence (n : ℕ) (a : ℝ → ℝ) (t : ℝ)
    (ha : ContDiffAt ℝ n a t) :
    coeff n (1-a*a) t = delta n - conv n (fun i => coeff i a t) (fun i => coeff i a t) := by
  have h1 : ContDiffAt ℝ n (1 : ℝ → ℝ) t := contDiffAt_const
  have c1 : coeff n (1 : ℝ → ℝ) t = delta n := coeff_const n 1 t
  rw [coeff_sub n (1 : ℝ → ℝ) (a*a) t h1 (ha.mul ha), c1, coeff_mul n a a t ha ha]

theorem tanh_recurrence (n : ℕ) (a v : ℝ → ℝ) (t : ℝ)
    (ha : ContDiffAt ℝ n a t) (hv : ContDiffAt ℝ n v t)
    (hode : deriv a = (1-a*a)*v) :
    coeff (n+1) a t = conv n
      (fun i => delta i - conv i (fun j => coeff j a t) (fun j => coeff j a t))
      (fun i => coeff i v t) / (n+1 : ℝ) := by
  have h1 : ContDiffAt ℝ n (1 : ℝ → ℝ) t := contDiffAt_const
  rw [coeff_shift, hode, coeff_mul n (1-a*a) v t (h1.sub (ha.mul ha)) hv]
  apply congrArg (fun x : ℝ => x / (n+1 : ℝ))
  unfold conv
  apply Finset.sum_congr rfl
  intro i hi
  have hin : i ≤ n := Nat.le_of_lt_succ (Finset.mem_range.mp hi)
  have hai : ContDiffAt ℝ i a t := ha.of_le (by exact_mod_cast hin)
  change coeff i (1-a*a) t * coeff (n-i) v t =
    (delta i - conv i (fun j => coeff j a t) (fun j => coeff j a t)) *
      coeff (n-i) v t
  exact congrArg (fun r : ℝ => r * coeff (n-i) v t)
    (sech2_recurrence i a t hai)

-- The I-tanh recurrence uses (j+1)*I[j+1] instead of a stored I' jet.
theorem derivative_coeff (n : ℕ) (f : ℝ → ℝ) (t : ℝ) :
    coeff n (deriv f) t = (n+1 : ℝ)*coeff (n+1) f t := by
  rw [coeff_shift]
  have hk : (n : ℝ)+1 ≠ 0 := by positivity
  field_simp [hk] <;> ring

#print axioms coeff_const
#print axioms coeff_add
#print axioms coeff_sub
#print axioms coeff_scale
#print axioms coeff_mul
#print axioms coeff_shift
#print axioms tanh_derivative
#print axioms tanh_chain
#print axioms gamma_recurrence
#print axioms wall_recurrence
#print axioms intensity_recurrence
#print axioms sech2_recurrence
#print axioms tanh_recurrence
#print axioms derivative_coeff
end FloquetV27
