module
public import CertifiedFloquet

@[expose] public section


/-! From a transported nonzero tangent and an integer-certified transverse
    matrix, derive the full Floquet eigenvalue alternative. -/
namespace FloquetBridge

noncomputable section
open scoped BigOperators

theorem certified_floquet_spectrum {N : FloquetV45.Mat} {M : RMat3}
    {V : FloquetV45.Vec} {v : State}
    (hN : MatRel N (matrixList M)) (hV : VecRel V (stateList v))
    (hc : transverseRowCheck N V)
    (ht : ∀ i, (∑ j, M i j * stateVec v j) = stateVec v i)
    {z : ℂ} {w : Fin 3 → ℂ} (hw : ∃ i, w i ≠ 0)
    (he : ∀ i, (∑ j, (M i j:ℂ) * w j) = z * w i) : z = 1 ∨ ‖z‖ < 1 := by
  by_cases hz : z = 1
  · exact Or.inl hz
  right
  have hs : (0:ℝ) < (FloquetV45.S:ℝ) := by
    exact_mod_cast (show (0:ℤ) < FloquetV45.S by decide)
  have hp : (0:ℝ) < stateVec v 1 := by
    have hl : (0:ℝ) < (((FloquetV45.atV V 1).1:ℤ):ℝ) := by exact_mod_cast hc.1
    have hh := (stateList_at hV 1).1
    change (((FloquetV45.atV V 1).1:ℤ):ℝ) ≤ stateVec v 1 * (FloquetV45.S:ℝ) at hh
    by_contra! hn
    have := mul_nonpos_of_nonpos_of_nonneg hn hs.le
    linarith
  have hv : stateVec v 1 ≠ 0 := ne_of_gt hp
  let p := stateVec v 0 / stateVec v 1
  let r := stateVec v 2 / stateVec v 1
  have hnorm (i : Fin 3) : M i 0 * p + M i 1 + M i 2 * r = stateVec v i / stateVec v 1 := by
    calc
      _ = (M i 0 * stateVec v 0 + M i 1 * stateVec v 1 + M i 2 * stateVec v 2) /
          stateVec v 1 := by dsimp [p, r]; field_simp [hv]
      _ = _ := by rw [← Fin.sum_univ_three (fun j => M i j * stateVec v j), ht]
  have h0 : (M 0 0:ℂ)*(p:ℂ) + (M 0 1:ℂ) + (M 0 2:ℂ)*(r:ℂ) = (p:ℂ) := by
    exact_mod_cast hnorm 0
  have h1 : (M 1 0:ℂ)*(p:ℂ) + (M 1 1:ℂ) + (M 1 2:ℂ)*(r:ℂ) = 1 := by
    have hh := hnorm 1
    rw [div_self hv] at hh
    exact_mod_cast hh
  have h2 : (M 2 0:ℂ)*(p:ℂ) + (M 2 1:ℂ) + (M 2 2:ℂ)*(r:ℂ) = (r:ℂ) := by
    exact_mod_cast hnorm 2
  have he' (i : Fin 3) : (M i 0:ℂ)*w 0 + (M i 1:ℂ)*w 1 + (M i 2:ℂ)*w 2 = z*w i := by
    simpa only [Fin.sum_univ_three] using he i
  have hn : w 0 ≠ 0 ∨ w 1 ≠ 0 ∨ w 2 ≠ 0 := by
    obtain ⟨i, hi⟩ := hw
    fin_cases i
    · exact Or.inl hi
    · exact Or.inr (Or.inl hi)
    · exact Or.inr (Or.inr hi)
  obtain ⟨hn', h0', h2'⟩ := transverse_eigen (m := fun i j => (M i j:ℂ))
    (p := (p:ℂ)) (r := (r:ℂ)) h0 h1 h2 (he' 0) (he' 1) (he' 2) hn hz
  have hentry (i j : Fin 3) :
      (M i j:ℂ) - ((stateVec v i / stateVec v 1:ℝ):ℂ)*(M 1 j:ℂ) =
        (transverseEntry M v i j:ℂ) := by
    simp only [transverseEntry, Complex.ofReal_sub, Complex.ofReal_div, Complex.ofReal_mul]
    ring
  have hb := transverse_row_bounds hN hV hc
  apply eigenvalue_lt_one hb.1 hb.2 hn'
  · simpa only [p, r, hentry] using h0'
  · simpa only [p, r, hentry] using h2'

#print axioms certified_floquet_spectrum
end
end FloquetBridge
end
