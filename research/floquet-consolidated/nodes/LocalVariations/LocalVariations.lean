module
public import TangentTransport
public import Mathlib.Analysis.ODE.ExistUnique
public import Mathlib.Analysis.Calculus.ContDiff.Basic

@[expose] public section


/-! Local existence for the linear variational equation, obtained by adjoining
an autonomous clock coordinate. -/
namespace FloquetBridge

noncomputable section
open Filter
open scoped Topology
open scoped BigOperators

def clockVarField (J : ℝ → RMat3) (p : ℝ × Vec3) : ℝ × Vec3 :=
  (1, fun a => ∑ b, J p.1 a b * p.2 b)

theorem clockVarField_contDiffAt (J : ℝ → RMat3) (t : ℝ) (v : Vec3)
    (hJ : ∀ a b, ContDiffAt ℝ 1 (fun x => J x a b) t) :
    ContDiffAt ℝ 1 (clockVarField J) (t,v) := by
  have hp (a b : Fin 3) : ContDiffAt ℝ 1
      (fun p : ℝ × Vec3 => J p.1 a b * p.2 b) (t,v) := by
    have hj : ContDiffAt ℝ 1 (fun p : ℝ × Vec3 => J p.1 a b) (t,v) :=
      (hJ a b).comp (t,v) contDiffAt_fst
    exact hj.mul (by fun_prop)
  have hv : ContDiffAt ℝ 1 (fun p : ℝ × Vec3 => fun a => ∑ b, J p.1 a b * p.2 b)
      (t,v) := contDiffAt_pi.mpr (fun a => ContDiffAt.sum (fun b _ => hp a b))
  exact contDiffAt_const.prodMk hv

theorem local_linear_variation (J : ℝ → RMat3) (t : ℝ) (v : Vec3)
    (hJ : ∀ a b, ContDiffAt ℝ 1 (fun x => J x a b) t) :
    ∃ w : ℝ → Vec3, w t = v ∧ ∃ ε > (0:ℝ),
      ∀ x ∈ Set.Ioo (t-ε) (t+ε), HasDerivAt w (jacMap (J x) (w x)) x := by
  obtain ⟨β, hb, ε, hε, hd⟩ :=
    (clockVarField_contDiffAt J t v hJ).exists_forall_mem_closedBall_exists_eq_forall_mem_Ioo_hasDerivAt₀ t
  let s := Set.Ioo (t-ε) (t+ε)
  have ht : t ∈ s := ⟨by linarith, by linarith⟩
  let u := fun x => (β x).1 - x
  have hu : ∀ x ∈ s, HasDerivAt u 0 x := by
    intro x hx
    have hh : HasDerivAt (fun y => (β y).1) 1 x := (hd x hx).fst
    change HasDerivAt (fun y => (β y).1 - y) 0 x
    convert hh.sub (hasDerivAt_id x) using 1 <;> first | rfl | norm_num
  have hu' : ∀ x ∈ s, (β x).1 = x := by
    intro x hx
    have he : u x = u t := isOpen_Ioo.is_const_of_deriv_eq_zero
      (convex_Ioo _ _).isPreconnected
      (fun y hy => (hu y hy).differentiableAt.differentiableWithinAt)
      (fun y hy => (hu y hy).deriv) hx ht
    have hut : u t = 0 := by simp [u, hb]
    exact sub_eq_zero.mp (he.trans hut)
  refine ⟨fun x => (β x).2, ?_, ε, hε, ?_⟩
  · exact congrArg Prod.snd hb
  · intro x hx
    have he : (clockVarField J (β x)).2 = jacMap (J x) (β x).2 := by
      funext a
      simp [clockVarField, jacMap_apply, hu' x hx]
    exact he ▸ (hd x hx).snd

theorem local_fundamental_matrix (J : ℝ → RMat3) (t : ℝ)
    (hJ : ∀ a b, ContDiffAt ℝ 1 (fun x => J x a b) t) :
    ∃ A : Fin 3 → Fin 3 → ℝ → ℝ,
      (∀ a b, A a b t = if a = b then 1 else 0) ∧
      (∀ᶠ x in 𝓝 t, ∀ a b, HasDerivAt (A a b)
        (∑ l, J x a l * A l b x) x) := by
  classical
  choose w hw ε hε hd using
    fun b : Fin 3 => local_linear_variation J t (fun a => if a = b then 1 else 0) hJ
  refine ⟨fun a b x => w b x a, ?_, ?_⟩
  · intro a b
    exact congrFun (hw b) a
  · have he : ∀ᶠ x in 𝓝 t, ∀ b, HasDerivAt (w b) (jacMap (J x) (w b x)) x :=
      Filter.eventually_all.mpr (fun b => by
        have hb : Set.Ioo (t-ε b) (t+ε b) ∈ 𝓝 t :=
          Ioo_mem_nhds (by linarith [hε b]) (by linarith [hε b])
        filter_upwards [hb] with x hx
        exact hd b x hx)
    filter_upwards [he] with x hx a b
    simpa only [jacMap_apply] using (hasDerivAt_pi.mp (hx b)) a

theorem local_flow_fundamental_matrix (r : ℝ) (α : ℝ → State) {s : Set ℝ}
    (hs : IsOpen s) {t : ℝ} (ht : t ∈ s)
    (hα : ∀ x ∈ s, HasDerivAt α (stateField r (α x)) x) :
    ∃ A : Fin 3 → Fin 3 → ℝ → ℝ,
      (∀ a b, A a b t = if a = b then 1 else 0) ∧
      (∀ᶠ x in 𝓝 t, ∀ a b, HasDerivAt (A a b)
        (∑ l, jac3 r (α x).1 (α x).2.1 (α x).2.2 a l * A l b x) x) := by
  have hc := flow_contDiffOn hs hα 1
  have hj := jac3_contDiffOn r _ _ _ 1 hc.fst hc.snd.fst hc.snd.snd
  exact local_fundamental_matrix _ t
    (fun a b => (hj a b).contDiffAt (hs.mem_nhds ht))

#print axioms clockVarField_contDiffAt
#print axioms local_linear_variation
#print axioms local_fundamental_matrix
#print axioms local_flow_fundamental_matrix
end
end FloquetBridge
end
