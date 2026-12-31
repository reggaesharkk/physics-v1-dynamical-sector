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

namespace FloquetV32
open Set Matrix
open scoped BigOperators
open FloquetV30 (Mat3 Vec3)
set_option maxHeartbeats 6000000

-- Coordinatewise mean value theorem. Each output row can select a
-- different intermediate point. No vector-valued common-point MVT.
theorem secant_rows (F : ℝ → Vec3) (A : ℝ → Mat3) (d : Vec3)
    (lo hi : Mat3)
    (hcont : ∀ i, ContinuousOn (fun s => F s i) (Icc 0 1))
    (hder : ∀ s ∈ Ioo (0 : ℝ) 1, ∀ i,
      HasDerivAt (fun t => F t i) (∑ j : Fin 3, A s i j * d j) s)
    (hbox : ∀ s ∈ Icc (0 : ℝ) 1, ∀ i j,
      lo i j ≤ A s i j ∧ A s i j ≤ hi i j) :
    ∃ U : Mat3, (∀ i j, lo i j ≤ U i j ∧ U i j ≤ hi i j) ∧
      F 1 - F 0 = U.mulVec d := by
  classical
  have hm (i : Fin 3) : ∃ c ∈ Ioo (0 : ℝ) 1,
      (∑ j : Fin 3, A c i j * d j) = F 1 i - F 0 i := by
    obtain ⟨c, hc, he⟩ := exists_hasDerivAt_eq_slope
      (fun s => F s i) (fun s => ∑ j : Fin 3, A s i j * d j)
      (by norm_num : (0 : ℝ) < 1) (hcont i) (fun s hs => hder s hs i)
    exact ⟨c, hc, by simpa only [sub_zero, div_one] using he⟩
  choose c hc he using hm
  let U : Mat3 := Matrix.of (fun i j => A (c i) i j)
  refine ⟨U, ?_, ?_⟩
  · intro i j
    change lo i j ≤ A (c i) i j ∧ A (c i) i j ≤ hi i j
    exact hbox (c i) ⟨(hc i).1.le, (hc i).2.le⟩ i j
  · funext i
    change F 1 i - F 0 i = ∑ j : Fin 3, A (c i) i j * d j
    exact (he i).symm

-- Affine path in initial-state space.
def affine (a b : Vec3) (s : ℝ) : Vec3 := a + s • (b-a)

theorem affine_derivative (a b : Vec3) (s : ℝ) :
    HasDerivAt (affine a b) (b-a) s := by
  change HasDerivAt (fun x : ℝ => a + x • (b-a)) (b-a) s
  simpa only [id_eq, one_smul] using
    (((hasDerivAt_id s).smul_const (b-a)).const_add a)

-- Relate the Frechet derivative of each scalar flow coordinate to
-- its matrix row along the affine initial-state segment.
theorem flow_path_derivative (F : Vec3 → Vec3) (a b : Vec3)
    (L : ℝ → Fin 3 → Vec3 →L[ℝ] ℝ) (A : ℝ → Mat3)
    (s : ℝ) (i : Fin 3)
    (hF : HasFDerivAt (fun x => F x i) (L s i) (affine a b s))
    (hL : ∀ v : Vec3, L s i v = ∑ j : Fin 3, A s i j * v j) :
    HasDerivAt (fun t => F (affine a b t) i)
      (∑ j : Fin 3, A s i j * (b-a) j) s := by
  rw [← hL (b-a)]
  exact hF.comp_hasDerivAt s (affine_derivative a b s)

-- A uniform entrywise flow derivative enclosure implies existence
-- of a secant matrix in that same interval matrix.
theorem flow_secant (F : Vec3 → Vec3) (a b : Vec3)
    (L : ℝ → Fin 3 → Vec3 →L[ℝ] ℝ) (A : ℝ → Mat3) (lo hi : Mat3)
    (hF : ∀ s ∈ Icc (0 : ℝ) 1, ∀ i,
      HasFDerivAt (fun x => F x i) (L s i) (affine a b s))
    (hL : ∀ s ∈ Icc (0 : ℝ) 1, ∀ i (v : Vec3),
      L s i v = ∑ j : Fin 3, A s i j * v j)
    (hbox : ∀ s ∈ Icc (0 : ℝ) 1, ∀ i j,
      lo i j ≤ A s i j ∧ A s i j ≤ hi i j) :
    ∃ U : Mat3, (∀ i j, lo i j ≤ U i j ∧ U i j ≤ hi i j) ∧
      F b - F a = U.mulVec (b-a) := by
  have hd (s : ℝ) (hs : s ∈ Icc (0 : ℝ) 1) (i : Fin 3) :=
    flow_path_derivative F a b L A s i (hF s hs i) (hL s hs i)
  have hc : ∀ i, ContinuousOn (fun s => F (affine a b s) i) (Icc 0 1) := by
    intro i s hs
    exact (hd s hs i).continuousAt.continuousWithinAt
  obtain ⟨U, hU, he⟩ := secant_rows (fun s => F (affine a b s)) A (b-a) lo hi hc
    (fun s hs i => hd s ⟨hs.1.le, hs.2.le⟩ i) hbox
  have h0 : affine a b 0 = a := by simp [affine]
  have h1 : affine a b 1 = b := by
    funext i
    simp only [affine, one_smul, Pi.add_apply, Pi.sub_apply]
    ring
  rw [h0, h1] at he
  exact ⟨U, hU, he⟩

-- Compose the rowwise secant matrix with the already accepted
-- Lohner transport identity. The centre endpoint is the exact flow
-- value; nextCenter can be any chosen numerical centre.
theorem lohner_flow_update (F : Vec3 → Vec3) (center nextCenter b dx : Vec3)
    (W : Mat3) (L : ℝ → Fin 3 → Vec3 →L[ℝ] ℝ)
    (A : ℝ → Mat3) (lo hi : Mat3)
    (hF : ∀ s ∈ Icc (0 : ℝ) 1, ∀ i,
      HasFDerivAt (fun x => F x i) (L s i)
        (affine center (center + W.mulVec b + dx) s))
    (hL : ∀ s ∈ Icc (0 : ℝ) 1, ∀ i (v : Vec3),
      L s i v = ∑ j : Fin 3, A s i j * v j)
    (hbox : ∀ s ∈ Icc (0 : ℝ) 1, ∀ i j,
      lo i j ≤ A s i j ∧ A s i j ≤ hi i j) :
    ∃ U : Mat3, (∀ i j, lo i j ≤ U i j ∧ U i j ≤ hi i j) ∧
      F (center + W.mulVec b + dx) = nextCenter + (U*W).mulVec b +
        (U.mulVec dx + (F center-nextCenter)) := by
  obtain ⟨U, hU, he⟩ := flow_secant F center (center + W.mulVec b + dx)
    L A lo hi hF hL hbox
  have hd : center + W.mulVec b + dx - center = W.mulVec b + dx := by
    funext i
    simp only [Pi.add_apply, Pi.sub_apply]
    ring
  rw [hd] at he
  exact ⟨U, hU, FloquetV30.lohner_update U W b dx (F center) nextCenter
    (F (center + W.mulVec b + dx)) he⟩

-- Box sum for a matrix-vector product, conditional on the interval
-- products, which are separately checked by the interval engine.
theorem matvec_interval (U : Mat3) (v : Vec3) (lo hi : Mat3)
    (h : ∀ i j, lo i j ≤ U i j * v j ∧ U i j * v j ≤ hi i j) :
    ∀ i, (∑ j : Fin 3, lo i j) ≤ U.mulVec v i ∧
      U.mulVec v i ≤ (∑ j : Fin 3, hi i j) := by
  intro i
  change (∑ j : Fin 3, lo i j) ≤ (∑ j : Fin 3, U i j * v j) ∧
    (∑ j : Fin 3, U i j * v j) ≤ (∑ j : Fin 3, hi i j)
  exact ⟨Finset.sum_le_sum (fun j _ => (h i j).1),
    Finset.sum_le_sum (fun j _ => (h i j).2)⟩

-- Algebraic section projection for a differentiable hitting time.
-- The chain rule and existence of that hitting time remain separate.
theorem section_projection (v f p : Vec3) (τ : ℝ)
    (hf : f 1 ≠ 0) (hp : ∀ i, p i = v i + τ * f i)
    (hsection : p 1 = 0) :
    τ = -v 1 / f 1 ∧ ∀ i, p i = v i - f i * v 1 / f 1 := by
  have he := hp 1
  rw [hsection] at he
  have ht : τ = -v 1 / f 1 := by
    apply (eq_div_iff hf).2
    linarith only [he]
  refine ⟨ht, ?_⟩
  intro i
  rw [hp i, ht]
  ring

#print axioms secant_rows
#print axioms affine_derivative
#print axioms flow_path_derivative
#print axioms flow_secant
#print axioms lohner_flow_update
#print axioms matvec_interval
#print axioms section_projection
end FloquetV32

namespace FloquetV34
open Set Matrix
open scoped BigOperators
open FloquetV30 (Mat3 Vec3)
set_option maxHeartbeats 6000000

-- The finite-dimensional sup norm is the one used in the integrator.
theorem row_norm_bound (A : Mat3) (v : Vec3) (L : ℝ)
    (hL : 0 ≤ L) (hrow : ∀ i, (∑ j : Fin 3, |A i j|) ≤ L) :
    ‖A.mulVec v‖ ≤ L * ‖v‖ := by
  apply (pi_norm_le_iff_of_nonneg (mul_nonneg hL (norm_nonneg v))).2
  intro i
  change ‖∑ j : Fin 3, A i j * v j‖ ≤ L * ‖v‖
  calc
    _ ≤ ∑ j : Fin 3, ‖A i j * v j‖ := norm_sum_le _ _
    _ = ∑ j : Fin 3, |A i j| * ‖v j‖ := by
      apply Finset.sum_congr rfl
      intro j hj
      rw [norm_mul, Real.norm_eq_abs (A i j)]
    _ ≤ ∑ j : Fin 3, |A i j| * ‖v‖ := by
      exact Finset.sum_le_sum (fun j _ =>
        mul_le_mul_of_nonneg_left (norm_le_pi_norm v j) (abs_nonneg _))
    _ = (∑ j : Fin 3, |A i j|) * ‖v‖ := by rw [Finset.sum_mul]
    _ ≤ L * ‖v‖ := mul_le_mul_of_nonneg_right (hrow i) (norm_nonneg _)

-- Inhomogeneous Gronwall, with the exact forcing used for V-I.
theorem gronwall_zero_forcing (L t : ℝ) :
    gronwallBound 0 L L t = Real.exp (L*t) - 1 := by
  by_cases h : L = 0
  · subst L
    rw [gronwallBound_K0]
    simp
  · rw [gronwallBound_of_K_ne_0 h]
    simp [h]

-- The identity column has sup norm at most one.
theorem identity_column_norm (j : Fin 3) :
    ‖(fun i : Fin 3 => (1 : Mat3) i j)‖ ≤ 1 := by
  apply (pi_norm_le_iff_of_nonneg (by norm_num : (0:ℝ) ≤ 1)).2
  intro i
  by_cases h : i = j <;> simp [Matrix.one_apply, h]

-- If v'=Jv and v(0)=e with norm(e)≤1, bound the actual deviation.
theorem variational_column_bound (J : ℝ → Mat3) (v : ℝ → Vec3)
    (e : Vec3) (L h : ℝ) (hL : 0 ≤ L)
    (he : ‖e‖ ≤ 1) (hinit : v 0 = e)
    (hcont : ContinuousOn v (Icc 0 h))
    (hder : ∀ t ∈ Ico (0:ℝ) h, HasDerivAt v ((J t).mulVec (v t)) t)
    (hrow : ∀ t ∈ Ico (0:ℝ) h, ∀ i, (∑ j : Fin 3, |J t i j|) ≤ L) :
    ∀ t ∈ Icc (0:ℝ) h, ‖v t - e‖ ≤ Real.exp (L*t) - 1 := by
  let w : ℝ → Vec3 := fun t => v t - e
  have hwc : ContinuousOn w (Icc 0 h) := hcont.sub continuousOn_const
  have hwd : ∀ t ∈ Ico (0:ℝ) h,
      HasDerivWithinAt w ((J t).mulVec (v t)) (Ici t) t := by
    intro t ht
    exact ((hder t ht).sub_const e).hasDerivWithinAt
  have hw0 : ‖w 0‖ ≤ 0 := by simp [w, hinit]
  have hwbound : ∀ t ∈ Ico (0:ℝ) h,
      ‖(J t).mulVec (v t)‖ ≤ L * ‖w t‖ + L := by
    intro t ht
    have hv : v t = w t + e := by
      dsimp [w]
      abel
    have hnorm : ‖v t‖ ≤ ‖w t‖ + 1 := by
      calc
        ‖v t‖ = ‖w t + e‖ := congrArg norm hv
        _ ≤ ‖w t‖ + ‖e‖ := norm_add_le _ _
        _ ≤ ‖w t‖ + 1 := by linarith only [he]
    calc
      _ ≤ L * ‖v t‖ := row_norm_bound (J t) (v t) L hL (hrow t ht)
      _ ≤ L * (‖w t‖ + 1) := mul_le_mul_of_nonneg_left hnorm hL
      _ = L * ‖w t‖ + L := by ring
  intro t ht
  have H := norm_le_gronwallBound_of_norm_deriv_right_le hwc hwd hw0 hwbound t ht
  simpa only [w, sub_zero, gronwall_zero_forcing] using H

-- Entrywise variational ODE -> actual matrix deviation bound.
theorem matrix_variational_remainder (J V : ℝ → Mat3) (L h : ℝ)
    (hL : 0 ≤ L) (hinit : V 0 = 1)
    (hcont : ∀ j, ContinuousOn (fun t => fun i => V t i j) (Icc 0 h))
    (hode : ∀ t ∈ Ico (0:ℝ) h, ∀ i j,
      HasDerivAt (fun s => V s i j) ((J t * V t) i j) t)
    (hrow : ∀ t ∈ Ico (0:ℝ) h, ∀ i, (∑ j : Fin 3, |J t i j|) ≤ L) :
    ∀ t ∈ Icc (0:ℝ) h, ∀ i j,
      |V t i j - (1 : Mat3) i j| ≤ Real.exp (L*t) - 1 := by
  intro t ht i j
  let v : ℝ → Vec3 := fun s k => V s k j
  let e : Vec3 := fun k => (1 : Mat3) k j
  have hv0 : v 0 = e := by
    funext k
    simp only [v, e, hinit]
  have hd : ∀ s ∈ Ico (0:ℝ) h,
      HasDerivAt v ((J s).mulVec (v s)) s := by
    intro s hs
    apply hasDerivAt_pi.2
    intro k
    change HasDerivAt (fun u => V u k j) (∑ l : Fin 3, J s k l * V s l j) s
    simpa only [Matrix.mul_apply] using hode s hs k j
  have hb := variational_column_bound J v e L h hL (identity_column_norm j)
    hv0 (hcont j) hd hrow t ht
  have hc := norm_le_pi_norm (v t - e) i
  exact (show |V t i j - (1 : Mat3) i j| ≤ ‖v t - e‖ by
    simpa only [v, e, Pi.sub_apply, Real.norm_eq_abs] using hc).trans hb

-- Strict norm margin used by the original Arb step acceptance gate.
theorem remainder_radius_lt_one (L h : ℝ) (H : Real.exp (L*h) < 2) :
    Real.exp (L*h) - 1 < 1 := by linarith

#print axioms row_norm_bound
#print axioms gronwall_zero_forcing
#print axioms identity_column_norm
#print axioms variational_column_bound
#print axioms matrix_variational_remainder
#print axioms remainder_radius_lt_one
end FloquetV34


namespace FloquetV25
open Set
set_option maxHeartbeats 3000000

-- Scalar Lagrange remainder with the normalized coefficient used by jet().
theorem normalized_lagrange (f : ℝ → ℝ) (a b : ℝ) (n : ℕ)
    (hab : a ≠ b)
    (hf : ContDiffOn ℝ (n + 1) f (uIcc a b)) :
    ∃ t ∈ uIoo a b,
      f b = taylorWithinEval f n (uIcc a b) a b +
        (iteratedDeriv (n + 1) f t / (Nat.factorial (n + 1) : ℝ)) *
          (b - a) ^ (n + 1) := by
  obtain ⟨t, ht, he⟩ := taylor_mean_remainder_lagrange_iteratedDeriv hab hf
  refine ⟨t, ht, ?_⟩
  calc
    f b = taylorWithinEval f n (uIcc a b) a b +
        (f b - taylorWithinEval f n (uIcc a b) a b) := by ring
    _ = _ := by rw [he]; ring

-- Exact coefficient normalization and interval addition for a forward step.
theorem remainder_interval (p c h l u pl pu : ℝ) (n : ℕ)
    (hh : 0 ≤ h) (hc : c ∈ Icc l u) (hp : p ∈ Icc pl pu) :
    p + c*h^n ∈ Icc (pl+l*h^n) (pu+u*h^n) := by
  have hn : 0 ≤ h^n := pow_nonneg hh _
  exact ⟨add_le_add hp.1 (mul_le_mul_of_nonneg_right hc.1 hn),
    add_le_add hp.2 (mul_le_mul_of_nonneg_right hc.2 hn)⟩

-- The actual endpoint is enclosed, provided the polynomial and all possible
-- normalized remainder coefficients are enclosed. The jet recurrence and
-- evaluation of these hypotheses are intentionally not assumed to be verified.
theorem taylor_endpoint_interval (f : ℝ → ℝ) (a b l u pl pu : ℝ) (n : ℕ)
    (hab : a < b)
    (hf : ContDiffOn ℝ (n + 1) f (uIcc a b))
    (hp : taylorWithinEval f n (uIcc a b) a b ∈ Icc pl pu)
    (hc : ∀ t ∈ uIoo a b,
      iteratedDeriv (n + 1) f t / (Nat.factorial (n + 1) : ℝ) ∈ Icc l u) :
    f b ∈ Icc (pl+l*(b-a)^(n+1)) (pu+u*(b-a)^(n+1)) := by
  obtain ⟨t, ht, he⟩ := normalized_lagrange f a b n hab.ne hf
  rw [he]
  exact remainder_interval
    (taylorWithinEval f n (uIcc a b) a b)
    (iteratedDeriv (n + 1) f t / (Nat.factorial (n + 1) : ℝ))
    (b - a) l u pl pu (n + 1)
    (sub_nonneg.mpr hab.le) (hc t ht) hp

-- One Horner step for a positive step size. Iterating this lemma proves
-- interval evaluation once each coefficient enclosure has been established.
theorem horner_step (a v h al au vl vu : ℝ)
    (hh : 0 ≤ h) (ha : a ∈ Icc al au) (hv : v ∈ Icc vl vu) :
    a+v*h ∈ Icc (al+vl*h) (au+vu*h) := by
  exact ⟨add_le_add ha.1 (mul_le_mul_of_nonneg_right hv.1 hh),
    add_le_add ha.2 (mul_le_mul_of_nonneg_right hv.2 hh)⟩

-- A whole coordinatewise state step: the Lagrange points may differ across
-- coordinates. No common intermediate point for a vector is assumed.
theorem coordinate_step {ι : Type*} (f : ι → ℝ → ℝ)
    (a b : ℝ) (n : ℕ) (l u pl pu : ι → ℝ)
    (hab : a < b)
    (hf : ∀ i, ContDiffOn ℝ (n + 1) (f i) (uIcc a b))
    (hp : ∀ i, taylorWithinEval (f i) n (uIcc a b) a b ∈ Icc (pl i) (pu i))
    (hc : ∀ i, ∀ t ∈ uIoo a b,
      iteratedDeriv (n + 1) (f i) t / (Nat.factorial (n + 1) : ℝ) ∈ Icc (l i) (u i)) :
    ∀ i, f i b ∈ Icc (pl i+l i*(b-a)^(n+1)) (pu i+u i*(b-a)^(n+1)) := by
  intro i
  exact taylor_endpoint_interval (f i) a b (l i) (u i) (pl i) (pu i) n hab
    (hf i) (hp i) (hc i)

#print axioms normalized_lagrange
#print axioms remainder_interval
#print axioms taylor_endpoint_interval
#print axioms horner_step
#print axioms coordinate_step
end FloquetV25

namespace FloquetV36
open Set Matrix
open scoped BigOperators
open FloquetV30 (Mat3 Vec3)
set_option maxHeartbeats 8000000

-- Multiplication by a fixed scalar, including negative and zero factors.
theorem scale_box (x a b c : ℝ) (h : x ∈ Icc a b) :
    x*c ∈ Icc (min (a*c) (b*c)) (max (a*c) (b*c)) := by
  by_cases hc : 0 ≤ c
  · exact ⟨(min_le_left _ _).trans (mul_le_mul_of_nonneg_right h.1 hc),
      (mul_le_mul_of_nonneg_right h.2 hc).trans (le_max_right _ _)⟩
  · have hc' : c ≤ 0 := le_of_lt (lt_of_not_ge hc)
    exact ⟨(min_le_right _ _).trans (mul_le_mul_of_nonpos_right h.2 hc'),
      (mul_le_mul_of_nonpos_right h.1 hc').trans (le_max_left _ _)⟩

noncomputable def prodLo (a b c d : ℝ) : ℝ := min (min (a*c) (a*d)) (min (b*c) (b*d))
noncomputable def prodHi (a b c d : ℝ) : ℝ := max (max (a*c) (a*d)) (max (b*c) (b*d))

-- Exact real four-corner interval multiplication; no rounding assumption.
theorem product_box (x y a b c d : ℝ) (hx : x ∈ Icc a b) (hy : y ∈ Icc c d) :
    x*y ∈ Icc (prodLo a b c d) (prodHi a b c d) := by
  have ha := scale_box y c d a hy
  have hb := scale_box y c d b hy
  rw [mul_comm y a, mul_comm c a, mul_comm d a] at ha
  rw [mul_comm y b, mul_comm c b, mul_comm d b] at hb
  have hxy := scale_box x a b y hx
  refine ⟨?_, ?_⟩
  · apply le_trans _ hxy.1
    apply le_min
    · exact (min_le_left _ _).trans ha.1
    · exact (min_le_right _ _).trans hb.1
  · apply hxy.2.trans
    apply max_le
    · exact ha.2.trans (le_max_left _ _)
    · exact hb.2.trans (le_max_right _ _)

 def matrixBox (A lo hi : Mat3) : Prop := ∀ i j, lo i j ≤ A i j ∧ A i j ≤ hi i j
 def vectorBox (v lo hi : Vec3) : Prop := ∀ i, lo i ≤ v i ∧ v i ≤ hi i

noncomputable def mmLo (a b c d : Mat3) : Mat3 := Matrix.of (fun i j =>
    ∑ k : Fin 3, prodLo (a i k) (b i k) (c k j) (d k j))
noncomputable def mmHi (a b c d : Mat3) : Mat3 := Matrix.of (fun i j =>
    ∑ k : Fin 3, prodHi (a i k) (b i k) (c k j) (d k j))
noncomputable def mvLo (a b : Mat3) (c d : Vec3) : Vec3 := fun i =>
    ∑ k : Fin 3, prodLo (a i k) (b i k) (c k) (d k)
noncomputable def mvHi (a b : Mat3) (c d : Vec3) : Vec3 := fun i =>
    ∑ k : Fin 3, prodHi (a i k) (b i k) (c k) (d k)

theorem matmul_box (A B a b c d : Mat3) (hA : matrixBox A a b) (hB : matrixBox B c d) :
    matrixBox (A*B) (mmLo a b c d) (mmHi a b c d) := by
  intro i j
  change (∑ k : Fin 3, prodLo (a i k) (b i k) (c k j) (d k j)) ≤
    (∑ k : Fin 3, A i k * B k j) ∧ (∑ k : Fin 3, A i k * B k j) ≤
    (∑ k : Fin 3, prodHi (a i k) (b i k) (c k j) (d k j))
  exact ⟨Finset.sum_le_sum (fun k _ => (product_box (A i k) (B k j)
      (a i k) (b i k) (c k j) (d k j) (hA i k) (hB k j)).1),
    Finset.sum_le_sum (fun k _ => (product_box (A i k) (B k j)
      (a i k) (b i k) (c k j) (d k j) (hA i k) (hB k j)).2)⟩

theorem matvec_box (A a b : Mat3) (v c d : Vec3) (hA : matrixBox A a b) (hv : vectorBox v c d) :
    vectorBox (A.mulVec v) (mvLo a b c d) (mvHi a b c d) := by
  intro i
  change (∑ k : Fin 3, prodLo (a i k) (b i k) (c k) (d k)) ≤
    (∑ k : Fin 3, A i k * v k) ∧ (∑ k : Fin 3, A i k * v k) ≤
    (∑ k : Fin 3, prodHi (a i k) (b i k) (c k) (d k))
  exact ⟨Finset.sum_le_sum (fun k _ => (product_box (A i k) (v k)
      (a i k) (b i k) (c k) (d k) (hA i k) (hv k)).1),
    Finset.sum_le_sum (fun k _ => (product_box (A i k) (v k)
      (a i k) (b i k) (c k) (d k) (hA i k) (hv k)).2)⟩

-- The exponential deviation tube discharges the Taylor remainder-domain
-- premise. The numerical coefficient evaluation on that tube is still a premise.
theorem variational_taylor_step (J V : ℝ → Mat3) (L h : ℝ) (n : ℕ)
    (pl pu rl ru : Mat3) (hL : 0 ≤ L) (hh : 0 < h) (hinit : V 0 = 1)
    (hcont : ∀ j, ContinuousOn (fun t => fun i => V t i j) (Icc 0 h))
    (hode : ∀ t ∈ Ico (0:ℝ) h, ∀ i j,
      HasDerivAt (fun s => V s i j) ((J t * V t) i j) t)
    (hrow : ∀ t ∈ Ico (0:ℝ) h, ∀ i, (∑ j : Fin 3, |J t i j|) ≤ L)
    (hsmooth : ∀ i j, ContDiffOn ℝ (n+1) (fun t => V t i j) (uIcc 0 h))
    (hpoly : ∀ i j, taylorWithinEval (fun t => V t i j) n (uIcc 0 h) 0 h ∈ Icc (pl i j) (pu i j))
    (hcoeff : ∀ t ∈ Ioo (0:ℝ) h,
      (∀ i j, |V t i j - (1 : Mat3) i j| ≤ Real.exp (L*t) - 1) →
      ∀ i j, FloquetV27.coeff (n+1) (fun s => V s i j) t ∈ Icc (rl i j) (ru i j)) :
    matrixBox (V h) (Matrix.of (fun i j => pl i j + rl i j*h^(n+1)))
      (Matrix.of (fun i j => pu i j + ru i j*h^(n+1))) := by
  intro i j
  have hc : ∀ t ∈ uIoo (0:ℝ) h,
      iteratedDeriv (n+1) (fun s => V s i j) t / (Nat.factorial (n+1) : ℝ) ∈ Icc (rl i j) (ru i j) := by
    intro t ht
    rw [uIoo_of_le hh.le] at ht
    exact hcoeff t ht (FloquetV34.matrix_variational_remainder J V L h hL hinit hcont hode hrow t
      ⟨ht.1.le, ht.2.le⟩) i j
  have he := FloquetV25.taylor_endpoint_interval (fun s => V s i j) 0 h
      (rl i j) (ru i j) (pl i j) (pu i j) n hh (hsmooth i j) (hpoly i j) hc
  simpa only [sub_zero, Matrix.of_apply, Set.mem_Icc] using he

-- One real Lohner step: preserve the SAME b and enclose the new W and dx.
-- This theorem uses the rowwise secant construction, not a shared MVT point.
theorem lohner_interval_step (F : Vec3 → Vec3) (center nextCenter b dx : Vec3)
    (W : Mat3) (L : ℝ → Fin 3 → Vec3 →L[ℝ] ℝ) (A : ℝ → Mat3)
    (ul uu wl wu : Mat3) (dl du el eu : Vec3)
    (hF : ∀ s ∈ Icc (0:ℝ) 1, ∀ i, HasFDerivAt (fun x => F x i) (L s i)
      (FloquetV32.affine center (center + W.mulVec b + dx) s))
    (hL : ∀ s ∈ Icc (0:ℝ) 1, ∀ i (v : Vec3), L s i v = ∑ j : Fin 3, A s i j * v j)
    (hU : ∀ s ∈ Icc (0:ℝ) 1, matrixBox (A s) ul uu)
    (hW : matrixBox W wl wu) (hdx : vectorBox dx dl du)
    (hend : vectorBox (F center) el eu) :
    ∃ Wn : Mat3, ∃ dn : Vec3,
      matrixBox Wn (mmLo ul uu wl wu) (mmHi ul uu wl wu) ∧
      vectorBox dn (fun i => mvLo ul uu dl du i + (el i - nextCenter i))
        (fun i => mvHi ul uu dl du i + (eu i - nextCenter i)) ∧
      F (center + W.mulVec b + dx) = nextCenter + Wn.mulVec b + dn := by
  obtain ⟨U, hu, he⟩ := FloquetV32.lohner_flow_update F center nextCenter b dx W L A ul uu hF hL hU
  refine ⟨U*W, U.mulVec dx + (F center-nextCenter), matmul_box U W ul uu wl wu hu hW, ?_, he⟩
  intro i
  have hv := matvec_box U ul uu dx dl du hu hdx i
  have hc := hend i
  change mvLo ul uu dl du i + (el i - nextCenter i) ≤
    U.mulVec dx i + (F center i - nextCenter i) ∧
    U.mulVec dx i + (F center i - nextCenter i) ≤ mvHi ul uu dl du i + (eu i - nextCenter i)
  exact ⟨add_le_add hv.1 (sub_le_sub_right hc.1 _), add_le_add hv.2 (sub_le_sub_right hc.2 _)⟩

#print axioms scale_box
#print axioms product_box
#print axioms matmul_box
#print axioms matvec_box
#print axioms variational_taylor_step
#print axioms lohner_interval_step
end FloquetV36
