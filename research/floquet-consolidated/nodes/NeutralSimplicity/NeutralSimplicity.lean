module
public import FloquetSpectrum
public import Mathlib.Tactic.LinearCombination

@[expose] public section


/-! The strict transverse bounds exclude a Jordan chain at the neutral
    multiplier. The nonzero tangent is established by the interval certificate. -/
namespace FloquetBridge

noncomputable section
open scoped BigOperators

theorem neutral_chain_normalized {m : Fin 3 → Fin 3 → ℝ} {p r : ℝ}
    (h0 : m 0 0 * p + m 0 1 + m 0 2 * r = p)
    (h1 : m 1 0 * p + m 1 1 + m 1 2 * r = 1)
    (h2 : m 2 0 * p + m 2 1 + m 2 2 * r = r)
    (ha : |m 0 0 - p * m 1 0| + |m 0 2 - p * m 1 2| < 1)
    (hb : |m 2 0 - r * m 1 0| + |m 2 2 - r * m 1 2| < 1)
    {w : Fin 3 → ℂ} {z : ℂ}
    (hw0 : (m 0 0 : ℂ)*w 0 + (m 0 1 : ℂ)*w 1 + (m 0 2 : ℂ)*w 2 = w 0 + z*(p : ℂ))
    (hw1 : (m 1 0 : ℂ)*w 0 + (m 1 1 : ℂ)*w 1 + (m 1 2 : ℂ)*w 2 = w 1 + z)
    (hw2 : (m 2 0 : ℂ)*w 0 + (m 2 1 : ℂ)*w 1 + (m 2 2 : ℂ)*w 2 = w 2 + z*(r : ℂ)) :
    z = 0 ∧ w 0 = (p : ℂ)*w 1 ∧ w 2 = (r : ℂ)*w 1 := by
  have h0c : (m 0 0 : ℂ)*(p : ℂ) + (m 0 1 : ℂ) + (m 0 2 : ℂ)*(r : ℂ) = p := by
    exact_mod_cast h0
  have h1c : (m 1 0 : ℂ)*(p : ℂ) + (m 1 1 : ℂ) + (m 1 2 : ℂ)*(r : ℂ) = 1 := by
    exact_mod_cast h1
  have h2c : (m 2 0 : ℂ)*(p : ℂ) + (m 2 1 : ℂ) + (m 2 2 : ℂ)*(r : ℂ) = r := by
    exact_mod_cast h2
  let u : ℂ := w 0 - (p : ℂ)*w 1
  let v : ℂ := w 2 - (r : ℂ)*w 1
  have hu : ((m 0 0 - p*m 1 0 : ℝ) : ℂ)*u +
      ((m 0 2 - p*m 1 2 : ℝ) : ℂ)*v = u := by
    dsimp [u, v]
    push_cast
    linear_combination hw0 - (p : ℂ)*hw1 - (w 1)*h0c + ((p : ℂ)*w 1)*h1c
  have hv : ((m 2 0 - r*m 1 0 : ℝ) : ℂ)*u +
      ((m 2 2 - r*m 1 2 : ℝ) : ℂ)*v = v := by
    dsimp [u, v]
    push_cast
    linear_combination hw2 - (r : ℂ)*hw1 - (w 1)*h2c + ((r : ℂ)*w 1)*h1c
  have huv : u = 0 ∧ v = 0 := by
    by_cases hh : u = 0 ∧ v = 0
    · exact hh
    · have hn : u ≠ 0 ∨ v ≠ 0 := not_and_or.mp hh
      have ht := eigenvalue_lt_one ha hb (z := (1 : ℂ)) hn
        (by simpa only [one_mul] using hu) (by simpa only [one_mul] using hv)
      norm_num at ht
  have hu' : w 0 = (p : ℂ)*w 1 := sub_eq_zero.mp huv.1
  have hv' : w 2 = (r : ℂ)*w 1 := sub_eq_zero.mp huv.2
  refine ⟨?_, hu', hv'⟩
  rw [hu', hv'] at hw1
  linear_combination -hw1 + (w 1)*h1c

theorem certified_neutral_chain {N : FloquetV45.Mat} {M : RMat3}
    {V : FloquetV45.Vec} {v : State}
    (hN : MatRel N (matrixList M)) (hV : VecRel V (stateList v))
    (hc : transverseRowCheck N V)
    (ht : ∀ i, (∑ j, M i j * stateVec v j) = stateVec v i)
    {w : Fin 3 → ℂ} {z : ℂ}
    (hw : ∀ i, (∑ j, (M i j : ℂ)*w j) = w i + z*(stateVec v i : ℂ)) :
    z = 0 ∧ ∃ q : ℂ, ∀ i, w i = q*(stateVec v i : ℂ) := by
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
  have h0 := hnorm 0
  have h1 := hnorm 1
  have h2 := hnorm 2
  rw [div_self hv] at h1
  have he0 : stateVec v 0 = p * stateVec v 1 := by dsimp [p]; field_simp
  have he2 : stateVec v 2 = r * stateVec v 1 := by dsimp [r]; field_simp
  have hw' (i : Fin 3) : (M i 0 : ℂ)*w 0 + (M i 1 : ℂ)*w 1 + (M i 2 : ℂ)*w 2 =
      w i + z*(stateVec v i : ℂ) := by simpa only [Fin.sum_univ_three] using hw i
  have hb := transverse_row_bounds hN hV hc
  have ha' : |M 0 0 - p*M 1 0| + |M 0 2 - p*M 1 2| < 1 := by
    simpa only [transverseEntry, p, div_mul_eq_mul_div] using hb.1
  have hb' : |M 2 0 - r*M 1 0| + |M 2 2 - r*M 1 2| < 1 := by
    simpa only [transverseEntry, r, div_mul_eq_mul_div] using hb.2
  have hc1 : (stateVec v 1 : ℂ) ≠ 0 := by exact_mod_cast hv
  obtain ⟨hz, hw0, hw2⟩ := neutral_chain_normalized h0 h1 h2 ha' hb'
    (w := w) (z := z*(stateVec v 1 : ℂ))
    (by simpa only [he0, Complex.ofReal_mul, mul_assoc, mul_left_comm, mul_comm] using hw' 0)
    (by simpa only using hw' 1)
    (by simpa only [he2, Complex.ofReal_mul, mul_assoc, mul_left_comm, mul_comm] using hw' 2)
  have hz' : z = 0 := (mul_eq_zero.mp hz).resolve_right hc1
  refine ⟨hz', w 1 / (stateVec v 1 : ℂ), ?_⟩
  intro i
  fin_cases i
  · change w 0 = (w 1 / (stateVec v 1 : ℂ)) * (stateVec v 0 : ℂ)
    rw [hw0, he0, Complex.ofReal_mul]
    field_simp
  · change w 1 = (w 1 / (stateVec v 1 : ℂ)) * (stateVec v 1 : ℂ)
    field_simp
  · change w 2 = (w 1 / (stateVec v 1 : ℂ)) * (stateVec v 2 : ℂ)
    rw [hw2, he2, Complex.ofReal_mul]
    field_simp

#print axioms neutral_chain_normalized
#print axioms certified_neutral_chain
end
end FloquetBridge
end
