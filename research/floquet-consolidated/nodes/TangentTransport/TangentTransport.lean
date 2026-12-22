module
public import VariationCertified
public import VariationUniqueness
public import Mathlib.Analysis.Calculus.Deriv.Prod
public import Mathlib.Analysis.ODE.Gronwall

@[expose] public section


/-! The neutral tangent of an autonomous solution is transported by its
variational equation. This is a local analytical identity. -/
namespace FloquetBridge

noncomputable section
open scoped BigOperators

abbrev Vec3 := Fin 3 → ℝ

def velocityVec (r : ℝ) (z : State) : Vec3 :=
  ![f1 z.1 z.2.2, hd r z.1 z.2.1, f3 r z.1 z.2.1 z.2.2]

def jacMap (M : RMat3) : Vec3 →L[ℝ] Vec3 :=
  ContinuousLinearMap.pi (fun a => ∑ b, M a b • ContinuousLinearMap.proj b)

theorem jacMap_apply (M : RMat3) (v : Vec3) (a : Fin 3) :
    jacMap M v a = ∑ b, M a b * v b := by
  simp [jacMap, smul_eq_mul]

theorem velocityVec_deriv {α : ℝ → State} {r x : ℝ}
    (h : HasDerivAt α (stateField r (α x)) x) :
    HasDerivAt (fun y => velocityVec r (α y))
      (jacMap (jac3 r (α x).1 (α x).2.1 (α x).2.2) (velocityVec r (α x))) x := by
  obtain ⟨hg, hh, hi⟩ := flow_components h
  obtain ⟨h1, h2, h3⟩ := jac3_directional hg hh hi (r := r)
  apply hasDerivAt_pi.mpr
  intro a
  fin_cases a
  · simpa [velocityVec, jacMap_apply] using h1
  · simpa [velocityVec, jacMap_apply] using h2
  · simpa [velocityVec, jacMap_apply] using h3

def jacMapLinear : RMat3 →ₗ[ℝ] (Vec3 →L[ℝ] Vec3) where
  toFun := jacMap
  map_add' M N := by
    ext v a
    simp only [jacMap_apply, Pi.add_apply, ContinuousLinearMap.add_apply, add_mul,
      Finset.sum_add_distrib]
  map_smul' c M := by
    ext v a
    simp [jacMap_apply, smul_eq_mul, mul_assoc, Finset.mul_sum]

def transportVec (A : Fin 3 → Fin 3 → ℝ → ℝ) (v : Vec3) (x : ℝ) : Vec3 :=
  fun a => ∑ b, A a b x * v b

theorem transportVec_deriv (A : Fin 3 → Fin 3 → ℝ → ℝ) (J : ℝ → RMat3)
    (v : Vec3) {s : Set ℝ}
    (hA : ∀ a b x, x ∈ s → HasDerivAt (A a b)
      (∑ l, J x a l * A l b x) x) {x : ℝ} (hx : x ∈ s) :
    HasDerivAt (transportVec A v) (jacMap (J x) (transportVec A v x)) x := by
  apply hasDerivAt_pi.mpr
  intro a
  have h := HasDerivAt.fun_sum (u := Finset.univ)
    (fun b _ => (hA a b x hx).mul_const (v b))
  have he : (∑ b, (∑ l, J x a l * A l b x) * v b) =
      ∑ l, J x a l * (∑ b, A l b x * v b) := by
    simp_rw [Finset.sum_mul, Finset.mul_sum, mul_assoc]
    rw [Finset.sum_comm]
  simpa only [transportVec, jacMap_apply, he] using h

theorem neutral_tangent_transport (r : ℝ) (α : ℝ → State) {s : Set ℝ}
    (hs : IsOpen s) (hα : ∀ x ∈ s, HasDerivAt α (stateField r (α x)) x)
    {a b : ℝ} (hab : a ≤ b) (hsub : Set.Icc a b ⊆ s)
    (A : Fin 3 → Fin 3 → ℝ → ℝ)
    (hA : ∀ i j x, x ∈ s → HasDerivAt (A i j)
      (∑ l, jac3 r (α x).1 (α x).2.1 (α x).2.2 i l * A l j x) x)
    (hA0 : ∀ i j, A i j a = if i = j then 1 else 0) :
    ∀ x ∈ Set.Icc a b,
      transportVec A (velocityVec r (α a)) x = velocityVec r (α x) := by
  let J : ℝ → RMat3 := fun x => jac3 r (α x).1 (α x).2.1 (α x).2.2
  let u := transportVec A (velocityVec r (α a))
  let v := fun x => velocityVec r (α x)
  have hu : ∀ x ∈ s, HasDerivAt u (jacMap (J x) (u x)) x :=
    fun x hx => transportVec_deriv A J _ hA hx
  have hv : ∀ x ∈ s, HasDerivAt v (jacMap (J x) (v x)) x :=
    fun x hx => velocityVec_deriv (hα x hx)
  have hc := flow_contDiffOn hs hα 1
  have hj := jac3_contDiffOn r _ _ _ 1 hc.fst hc.snd.fst hc.snd.snd
  have hj' : ContinuousOn J s := continuousOn_pi.mpr fun i =>
    continuousOn_pi.mpr fun j => (hj i j).continuousOn
  have hm : ContinuousOn (fun x => jacMap (J x)) s :=
    jacMapLinear.continuous_of_finiteDimensional.comp_continuousOn hj'
  obtain ⟨K, hK⟩ := isCompact_Icc.exists_bound_of_continuousOn (hm.mono hsub)
  have h0 : u a = v a := by
    funext i
    simp [u, v, transportVec, hA0, ite_mul]
  let w := u-v
  have hw : ∀ x ∈ s, HasDerivAt w (jacMap (J x) (w x)) x := by
    intro x hx
    simpa only [w, Pi.sub_apply, map_sub] using (hu x hx).sub (hv x hx)
  have hz := eq_zero_of_abs_deriv_le_mul_abs_self_of_eq_zero_right
    (f := w) (f' := fun x => jacMap (J x) (w x)) (K := K) (a := a) (b := b)
    (fun x hx => (hw x (hsub hx)).continuousAt.continuousWithinAt)
    (fun x hx => (hw x (hsub ⟨hx.1, le_of_lt hx.2⟩)).hasDerivWithinAt)
    (by simp [w, h0]) (by
      intro x hx
      exact ((jacMap (J x)).le_opNorm _).trans
        (mul_le_mul_of_nonneg_right (hK x ⟨hx.1, le_of_lt hx.2⟩) (norm_nonneg _)))
  intro x hx
  exact sub_eq_zero.mp (hz x hx)

#print axioms jacMap_apply
#print axioms velocityVec_deriv
#print axioms transportVec_deriv
#print axioms neutral_tangent_transport
end
end FloquetBridge
end
