module
public import CertifiedEndpoint
public import Mathlib.Analysis.Calculus.Deriv.MeanValue

@[expose] public section


/-! Coordinatewise mean values transfer a uniform matrix enclosure to
finite displacements. Each output coordinate may use a different point. -/
namespace FloquetBridge

noncomputable section
open Set
open scoped BigOperators

theorem stateVec_stateMatrix (M : RMat3) (v : State) (i : Fin 3) :
    stateVec (stateMatrix M v) i = ∑ j, M i j * stateVec v j := by
  rw [stateMatrix_action, stateVec_vecState, jacMap_apply]

theorem coordinate_mean_value (F : State → State) (A : State → RMat3)
    {s : Set State} (hs : Convex ℝ s)
    (hF : ∀ z ∈ s, HasFDerivAt F (stateMatrix (A z)) z)
    {x y : State} (hx : x ∈ s) (hy : y ∈ s) :
    ∃ z : Fin 3 → State, (∀ i, z i ∈ s) ∧
      F y - F x = stateMatrix (fun i j => A (z i) i j) (y-x) := by
  let g : ℝ → State := fun t => x + t • (y-x)
  have hg (t : ℝ) : HasDerivAt g (y-x) t := by
    simpa only [id_eq, one_smul] using
      (((hasDerivAt_id t).smul_const (y-x)).const_add x)
  have hgs (t : ℝ) (ht : t ∈ Icc (0:ℝ) 1) : g t ∈ s :=
    hs.add_smul_sub_mem hx hy ht
  have hc (i : Fin 3) : ∃ z ∈ s,
      stateVec (F y - F x) i = ∑ j, A z i j * stateVec (y-x) j := by
    let P : State →L[ℝ] ℝ := (ContinuousLinearMap.proj i).comp stateVec
    let f : ℝ → ℝ := fun t => P (F (g t))
    let f' : ℝ → ℝ := fun t => P (stateMatrix (A (g t)) (y-x))
    have hd (t : ℝ) (ht : t ∈ Icc (0:ℝ) 1) : HasDerivAt f (f' t) t := by
      exact P.hasFDerivAt.comp_hasDerivAt t ((hF (g t) (hgs t ht)).comp_hasDerivAt t (hg t))
    obtain ⟨t, ht, he⟩ := exists_hasDerivAt_eq_slope f f' (by norm_num : (0:ℝ) < 1)
      (fun t ht => (hd t ht).continuousAt.continuousWithinAt)
      (fun t ht => hd t ⟨ht.1.le, ht.2.le⟩)
    have he' : P (F y) - P (F x) = P (stateMatrix (A (g t)) (y-x)) := by
      simpa [f, f', g] using he.symm
    refine ⟨g t, hgs t ⟨ht.1.le, ht.2.le⟩, ?_⟩
    rw [← stateVec_stateMatrix]
    change P (F y - F x) = P (stateMatrix (A (g t)) (y-x))
    rw [map_sub]
    exact he'
  choose z hz he using hc
  refine ⟨z, hz, ?_⟩
  have heq : stateVec (F y - F x) = stateVec (stateMatrix (fun i j => A (z i) i j) (y-x)) := by
    funext i
    rw [stateVec_stateMatrix]
    exact he i
  calc
    F y - F x = vecState (stateVec (F y - F x)) := (vecState_stateVec _).symm
    _ = vecState (stateVec (stateMatrix (fun i j => A (z i) i j) (y-x))) := congrArg vecState heq
    _ = _ := vecState_stateVec _

#print axioms stateVec_stateMatrix
#print axioms coordinate_mean_value
end
end FloquetBridge
end
