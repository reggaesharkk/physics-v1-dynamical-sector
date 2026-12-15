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

namespace FloquetV30
open FloquetV27
open scoped BigOperators
set_option maxHeartbeats 6000000
abbrev Mat3 := Matrix (Fin 3) (Fin 3) ℝ
abbrev Vec3 := Fin 3 → ℝ
abbrev Curve := Fin 3 → Fin 3 → ℝ → ℝ

-- This is the entrywise coefficient of a matrix curve.
noncomputable def matCoeff (n : ℕ) (A : Curve) (t : ℝ) : Mat3 :=
  fun i j => coeff n (A i j) t

-- Three products: the precise dimension-three matrix multiplication rule.
theorem coeff_mul_three (n : ℕ) (a b c d e f : ℝ → ℝ) (t : ℝ)
    (ha : ContDiffAt ℝ n a t) (hb : ContDiffAt ℝ n b t)
    (hc : ContDiffAt ℝ n c t) (hd : ContDiffAt ℝ n d t)
    (he : ContDiffAt ℝ n e t) (hf : ContDiffAt ℝ n f t) :
    coeff n (a*b + c*d + e*f) t =
      conv n (fun k => coeff k a t) (fun k => coeff k b t) +
      conv n (fun k => coeff k c t) (fun k => coeff k d t) +
      conv n (fun k => coeff k e t) (fun k => coeff k f t) := by
  rw [coeff_add n (a*b+c*d) (e*f) t ((ha.mul hb).add (hc.mul hd)) (he.mul hf),
    coeff_add n (a*b) (c*d) t (ha.mul hb) (hc.mul hd),
    coeff_mul n a b t ha hb, coeff_mul n c d t hc hd, coeff_mul n e f t he hf]

-- Convolution of matrix products, in exactly the order used by var().
theorem matrix_convolution (n : ℕ) (J V : Curve) (t : ℝ) (i j : Fin 3) :
    (∑ k ∈ Finset.range (n+1), (matCoeff k J t * matCoeff (n-k) V t) i j) =
      conv n (fun k => coeff k (J i 0) t) (fun k => coeff k (V 0 j) t) +
      conv n (fun k => coeff k (J i 1) t) (fun k => coeff k (V 1 j) t) +
      conv n (fun k => coeff k (J i 2) t) (fun k => coeff k (V 2 j) t) := by
  simp only [Matrix.mul_apply, Fin.sum_univ_three, matCoeff, conv, Finset.sum_add_distrib]

-- Entrywise normalized variational recurrence V' = J V.
theorem variational_recurrence (n : ℕ) (J V : Curve) (t : ℝ)
    (hJ : ∀ i j, ContDiffAt ℝ n (J i j) t)
    (hV : ∀ i j, ContDiffAt ℝ n (V i j) t)
    (hode : ∀ i j, deriv (V i j) =
      J i 0 * V 0 j + J i 1 * V 1 j + J i 2 * V 2 j)
    (i j : Fin 3) :
    matCoeff (n+1) V t i j =
      (∑ k ∈ Finset.range (n+1), (matCoeff k J t * matCoeff (n-k) V t) i j) /
        (n+1 : ℝ) := by
  change coeff (n+1) (V i j) t = _
  rw [coeff_shift, hode i j,
    coeff_mul_three n (J i 0) (V 0 j) (J i 1) (V 1 j) (J i 2) (V 2 j) t
      (hJ i 0) (hV 0 j) (hJ i 1) (hV 1 j) (hJ i 2) (hV 2 j),
    matrix_convolution]

-- Force the Matrix type before selecting multiplication.  Matrix.of prevents
-- the nested Pi pointwise multiplication instance from being selected.
noncomputable def atTime (A : Curve) (s : ℝ) : Mat3 :=
  Matrix.of (fun i j => A i j s)

-- Semantic regression: E01 * E10 = E00, but their pointwise product is zero.
theorem matrix_product_regression :
    (atTime (fun i j _ => if i = 0 ∧ j = 1 then 1 else 0) 0 *
     atTime (fun i j _ => if i = 1 ∧ j = 0 then 1 else 0) 0) 0 0 = 1 := by
  rw [Matrix.mul_apply, Fin.sum_univ_three]
  norm_num [atTime]

-- Convert the matrix differential equation to the entrywise form above.
theorem variational_from_matrix (n : ℕ) (J V : Curve) (t : ℝ)
    (hJ : ∀ i j, ContDiffAt ℝ n (J i j) t)
    (hV : ∀ i j, ContDiffAt ℝ n (V i j) t)
    (hode : ∀ s i j, deriv (V i j) s =
      (atTime J s * atTime V s) i j)
    (i j : Fin 3) :
    matCoeff (n+1) V t i j =
      (∑ k ∈ Finset.range (n+1), (matCoeff k J t * matCoeff (n-k) V t) i j) /
        (n+1 : ℝ) := by
  apply variational_recurrence n J V t hJ hV _ i j
  intro a b
  funext s
  have h := hode s a b
  rw [Matrix.mul_apply, Fin.sum_univ_three] at h
  exact h

-- Linear entries of the physical Jacobian, with the constant coefficient delta.
theorem jacobian_linear (n : ℕ) (f : ℝ → ℝ) (c t : ℝ)
    (hf : ContDiffAt ℝ n f t) :
    coeff n ((fun _ => c) - f) t = (if n = 0 then c else 0) - coeff n f t := by
  rw [coeff_sub n (fun _ => c) f t contDiffAt_const hf, coeff_const]

-- Nonlinear entries, in the unsigned physical coordinates of jet().
theorem jacobian31 (n : ℕ) (b H : ℝ → ℝ) (t : ℝ)
    (hb : ContDiffAt ℝ n b t) (hH : ContDiffAt ℝ n H t) :
    coeff n (fun s => 20 * (((fun x => 2*b x) - b*H) s)) t =
      20 * (2 * coeff n b t - conv n (fun k => coeff k b t) (fun k => coeff k H t)) := by
  have h2 : ContDiffAt ℝ n (fun x => 2*b x) t := contDiffAt_const.mul hb
  rw [coeff_scale n ((fun x => 2*b x) - b*H) 20 t (h2.sub (hb.mul hH)),
    coeff_sub n (fun x => 2*b x) (b*H) t h2 (hb.mul hH),
    coeff_scale n b 2 t hb, coeff_mul n b H t hb hH]

theorem jacobian32 (n : ℕ) (b g c : ℝ → ℝ) (R t : ℝ)
    (hb : ContDiffAt ℝ n b t) (hg : ContDiffAt ℝ n g t) (hc : ContDiffAt ℝ n c t) :
    coeff n (fun s => (-20) * ((b*g + (fun x => R*(b*c) x)) s)) t =
      (-20) * (conv n (fun k => coeff k b t) (fun k => coeff k g t) +
        R * conv n (fun k => coeff k b t) (fun k => coeff k c t)) := by
  have hR : ContDiffAt ℝ n (fun x => R*(b*c) x) t := contDiffAt_const.mul (hb.mul hc)
  rw [coeff_scale n (b*g + (fun x => R*(b*c) x)) (-20) t ((hb.mul hg).add hR),
    coeff_add n (b*g) (fun x => R*(b*c) x) t (hb.mul hg) hR,
    coeff_scale n (b*c) R t (hb.mul hc), coeff_mul n b g t hb hg, coeff_mul n b c t hb hc]

theorem jacobian33 (n : ℕ) (d v : ℝ → ℝ) (t : ℝ)
    (hd : ContDiffAt ℝ n d t) (hv : ContDiffAt ℝ n v t) :
    coeff n ((fun x => 20*(d*v) x) - 1) t =
      20 * conv n (fun k => coeff k d t) (fun k => coeff k v t) - delta n := by
  have h20 : ContDiffAt ℝ n (fun x => 20*(d*v) x) t := contDiffAt_const.mul (hd.mul hv)
  have h1 : ContDiffAt ℝ n (1 : ℝ → ℝ) t := contDiffAt_const
  have c1 : coeff n (1 : ℝ → ℝ) t = delta n := coeff_const n 1 t
  rw [coeff_sub n (fun x => 20*(d*v) x) (1 : ℝ → ℝ) t h20 h1,
    coeff_scale n (d*v) 20 t (hd.mul hv), coeff_mul n d v t hd hv, c1]

-- Algebra of the Lohner update. The secant matrix U must be justified
-- independently by a flow derivative enclosure over the whole segment.
theorem lohner_update (U W : Mat3) (b dx endpoint nextCenter actual : Vec3)
    (hsec : actual - endpoint = U.mulVec (W.mulVec b + dx)) :
    actual = nextCenter + (U*W).mulVec b + (U.mulVec dx + (endpoint-nextCenter)) := by
  rw [Matrix.mulVec_add, Matrix.mulVec_mulVec] at hsec
  funext i
  have hi := congrFun hsec i
  simp only [Pi.sub_apply, Pi.add_apply] at hi ⊢
  linarith only [hi]

-- A finite convolution interval is sound once each product is enclosed.
theorem convolution_interval (n : ℕ) (a b lo hi : ℕ → ℝ)
    (hl : ∀ k ∈ Finset.range (n+1), lo k ≤ a k * b (n-k))
    (hh : ∀ k ∈ Finset.range (n+1), a k * b (n-k) ≤ hi k) :
    (∑ k ∈ Finset.range (n+1), lo k) ≤ conv n a b ∧
      conv n a b ≤ (∑ k ∈ Finset.range (n+1), hi k) := by
  unfold conv
  exact ⟨Finset.sum_le_sum hl, Finset.sum_le_sum hh⟩

#print axioms coeff_mul_three
#print axioms matrix_convolution
#print axioms variational_recurrence
#print axioms variational_from_matrix
#print axioms matrix_product_regression
#print axioms jacobian_linear
#print axioms jacobian31
#print axioms jacobian32
#print axioms jacobian33
#print axioms lohner_update
#print axioms convolution_interval
end FloquetV30
