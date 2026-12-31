module
public import MatrixSemantics
public import Mathlib.Data.Fin.VecNotation
public import Mathlib.Tactic.FinCases
public import Mathlib.Tactic.Ring

@[expose] public section


/-! The coordinate Jacobian of the real e=20 field. -/
namespace FloquetBridge

noncomputable section
open scoped BigOperators

def jac3 (r g h i : ℝ) : RMat3 :=
  ![![-i-1, 0, 1-g],
    ![2-h, -g-r*(1-Real.tanh h^2), 0],
    ![20*(2*Real.tanh i-Real.tanh i*h),
      -20*(Real.tanh i*g+r*Real.tanh i*(1-Real.tanh h^2)),
      20*(1-Real.tanh i^2)*hd r g h-1]]

theorem jac3_action (r g h i dg dh di : ℝ) :
    (fun a => ∑ b, jac3 r g h i a b * (![dg, dh, di] : Fin 3 → ℝ) b) =
      ![j1 g i dg di, j2 r g h dg dh, j3 r g h i dg dh di] := by
  funext a
  fin_cases a <;> simp [jac3, Fin.sum_univ_three, j1, j2, j3, hd] <;> ring

theorem jac3_directional {g h i : ℝ → ℝ} {dg dh di t r : ℝ}
    (hg : HasDerivAt g dg t) (hh : HasDerivAt h dh t) (hi : HasDerivAt i di t) :
    HasDerivAt (fun x => f1 (g x) (i x))
      (∑ b, jac3 r (g t) (h t) (i t) 0 b * (![dg,dh,di] : Fin 3 → ℝ) b) t ∧
    HasDerivAt (fun x => hd r (g x) (h x))
      (∑ b, jac3 r (g t) (h t) (i t) 1 b * (![dg,dh,di] : Fin 3 → ℝ) b) t ∧
    HasDerivAt (fun x => f3 r (g x) (h x) (i x))
      (∑ b, jac3 r (g t) (h t) (i t) 2 b * (![dg,dh,di] : Fin 3 → ℝ) b) t := by
  have he := jac3_action r (g t) (h t) (i t) dg dh di
  obtain ⟨h1, h2, h3⟩ := field_derivatives hg hh hi (r := r)
  have e1 := congrFun he 0
  have e2 := congrFun he 1
  have e3 := congrFun he 2
  simp at e1 e2 e3
  exact ⟨e1 ▸ h1, e2 ▸ h2, e3 ▸ h3⟩

private theorem q_rel (z : ℤ) : Contains FloquetV45.S (FloquetV45.q z) (z:ℝ) := by
  simp [Contains, FloquetV45.q]

private theorem sub_rel {a b : Iv} {x y : ℝ}
    (ha : Contains FloquetV45.S a x) (hb : Contains FloquetV45.S b y) :
    Contains FloquetV45.S (FloquetV45.sub a b) (x-y) := by
  change Contains FloquetV45.S (addI a (negI b)) _
  simpa only [sub_eq_add_neg] using addI_sound ha (negI_sound hb)

private theorem mul_rel' {a b : Iv} {x y : ℝ}
    (ha : Contains FloquetV45.S a x) (hb : Contains FloquetV45.S b y) :
    Contains FloquetV45.S (FloquetV45.mul a b) (x*y) :=
  mulI_sound (by decide : 0 < FloquetV45.S) ha hb

def rConv (a b : ℕ → ℝ) (k : ℕ) : ℝ :=
  ∑ i ∈ Finset.range (k+1), a i * b (k-i)

def jacCoeff (r : ℝ) (g h i b c d u : ℕ → ℝ) (k : ℕ) : RMat3 :=
  let δ := if k == 0 then (1:ℝ) else 0
  ![![-δ-i k, 0, δ-g k],
    ![2*δ-h k, -g k-r*c k, 0],
    ![20*(2*b k-rConv b h k),
      (-20)*(rConv b g k+r*rConv b c k),
      20*rConv d u k-δ]]

private theorem mat3_rel {a b c d e f g h i : Iv} {v : RMat3}
    (h00 : Contains FloquetV45.S a (v 0 0)) (h01 : Contains FloquetV45.S b (v 0 1))
    (h02 : Contains FloquetV45.S c (v 0 2)) (h10 : Contains FloquetV45.S d (v 1 0))
    (h11 : Contains FloquetV45.S e (v 1 1)) (h12 : Contains FloquetV45.S f (v 1 2))
    (h20 : Contains FloquetV45.S g (v 2 0)) (h21 : Contains FloquetV45.S h (v 2 1))
    (h22 : Contains FloquetV45.S i (v 2 2)) :
    MatRel [[a,b,c],[d,e,f],[g,h,i]] (matrixList v) :=
  .cons (.cons h00 (.cons h01 (.cons h02 .nil)))
    (.cons (.cons h10 (.cons h11 (.cons h12 .nil)))
      (.cons (.cons h20 (.cons h21 (.cons h22 .nil))) .nil))

theorem jac_interval_sound (z : FloquetV45.Jet) (R : Iv) (r : ℝ)
    (g h i b c d u : ℕ → ℝ) (k : ℕ)
    (hr : Contains FloquetV45.S R r)
    (hg : ∀ n ≤ k, Contains FloquetV45.S (FloquetV45.atV z.g n) (g n))
    (hh : ∀ n ≤ k, Contains FloquetV45.S (FloquetV45.atV z.h n) (h n))
    (hi : ∀ n ≤ k, Contains FloquetV45.S (FloquetV45.atV z.i n) (i n))
    (hb : ∀ n ≤ k, Contains FloquetV45.S (FloquetV45.atV z.b n) (b n))
    (hc : ∀ n ≤ k, Contains FloquetV45.S (FloquetV45.atV z.c n) (c n))
    (hd' : ∀ n ≤ k, Contains FloquetV45.S (FloquetV45.atV z.d n) (d n))
    (hu : ∀ n ≤ k, Contains FloquetV45.S (FloquetV45.atV z.hd n) (u n)) :
    MatRel (FloquetV45.jac z R k) (matrixList (jacCoeff r g h i b c d u k)) := by
  let δ : ℝ := if k == 0 then 1 else 0
  have ht : Contains FloquetV45.S (FloquetV45.q (if k == 0 then 1 else 0)) δ := by
    by_cases hk : k = 0 <;> simp [δ, hk, Contains, FloquetV45.q]
  have h0 := q_rel 0
  have h2 := q_rel 2
  have h20 := q_rel 20
  have hm20 : Contains FloquetV45.S (FloquetV45.q (-20)) (-20 : ℝ) := by
    simpa using q_rel (-20)
  have hz : Contains FloquetV45.S (FloquetV45.q 0) (0 : ℝ) := by
    simpa using h0
  have hbh := convolution_sound z.b z.h b h k hb hh
  have hbg := convolution_sound z.b z.g b g k hb hg
  have hbc := convolution_sound z.b z.c b c k hb hc
  have hdu := convolution_sound z.d z.hd d u k hd' hu
  exact mat3_rel (v := jacCoeff r g h i b c d u k)
    (sub_rel (negI_sound ht) (hi k le_rfl)) hz (sub_rel ht (hg k le_rfl))
    (sub_rel (mul_rel' h2 ht) (hh k le_rfl))
    (sub_rel (negI_sound (hg k le_rfl)) (mul_rel' hr (hc k le_rfl))) hz
    (mul_rel' h20 (sub_rel (mul_rel' h2 (hb k le_rfl)) hbh))
    (mul_rel' hm20 (addI_sound hbg (mul_rel' hr hbc)))
    (sub_rel (mul_rel' h20 hdu) ht)

#print axioms jac3_action
#print axioms jac3_directional
#print axioms jac_interval_sound
end
end FloquetBridge
end
