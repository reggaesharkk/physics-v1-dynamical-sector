module
public import FloquetCore
public import FlowBridge
public import Transcendental
public import Mathlib.Tactic.FieldSimp

@[expose] public section


/-! Soundness of the V45 exponential recurrence on its reduced argument. -/
namespace FloquetBridge

noncomputable section

private def expLoop (x : Iv) (m : ℕ) : Iv × Iv :=
  (List.range m).foldl (fun (term,total) j =>
    let t := FloquetV45.divN (FloquetV45.mul term x) (Int.ofNat (j+1))
    (t, FloquetV45.add total t)) (FloquetV45.q 1, FloquetV45.q 1)

private theorem q_one : Contains FloquetV45.S (FloquetV45.q 1) 1 := by
  simp [Contains, FloquetV45.q]

private theorem term_succ (z : ℝ) (m : ℕ) :
    (z^m / (m.factorial:ℝ)) * z / ((m+1:ℕ):ℝ) =
      z^(m+1) / ((m+1).factorial:ℝ) := by
  rw [pow_succ, Nat.factorial_succ]
  push_cast
  field_simp <;> ring

private theorem expLoop_sound {x : Iv} {z : ℝ}
    (hx : Contains FloquetV45.S x z) (m : ℕ) :
    Contains FloquetV45.S (expLoop x m).1 (z^m / (m.factorial:ℝ)) ∧
    Contains FloquetV45.S (expLoop x m).2 (expPartial z (m+1)) := by
  induction m with
  | zero => simpa [expLoop, expPartial] using And.intro q_one q_one
  | succ m ih =>
    have he : expLoop x (m+1) =
        (FloquetV45.divN (FloquetV45.mul (expLoop x m).1 x) (Int.ofNat (m+1)),
         FloquetV45.add (expLoop x m).2
          (FloquetV45.divN (FloquetV45.mul (expLoop x m).1 x) (Int.ofNat (m+1)))) := by
      simp [expLoop, List.range_succ, List.foldl_append]
    have ht : Contains FloquetV45.S
        (FloquetV45.divN (FloquetV45.mul (expLoop x m).1 x) (Int.ofNat (m+1)))
        (z^(m+1) / ((m+1).factorial:ℝ)) := by
      rw [← term_succ]
      exact divN_sound (by
        change (0:ℤ) < ((m+1:ℕ):ℤ)
        exact_mod_cast Nat.zero_lt_succ m)
        (mulI_sound (by decide : 0 < FloquetV45.S) ih.1 hx)
    rw [he]
    constructor
    · exact ht
    · have hp : expPartial z (m+1+1) = expPartial z (m+1) +
          z^(m+1) / ((m+1).factorial:ℝ) := by
        simp [expPartial, Finset.sum_range_succ]
      rw [hp]
      exact addI_sound ih.2 ht

private def squareLoop (a : Iv) (n : ℕ) : Iv :=
  (List.range n).foldl (fun v _ => FloquetV45.mul v v) a

private theorem squareLoop_sound {a : Iv} {z : ℝ}
    (ha : Contains FloquetV45.S a z) (n : ℕ) :
    Contains FloquetV45.S (squareLoop a n) (z^(2^n)) := by
  induction n with
  | zero => simpa [squareLoop] using ha
  | succ n ih =>
    have hs : squareLoop a (n+1) = FloquetV45.mul (squareLoop a n) (squareLoop a n) := by
      simp [squareLoop, List.range_succ, List.foldl_append]
    have hp : z ^ (2^(n+1)) = z^(2^n) * z^(2^n) := by
      rw [pow_succ, pow_mul, pow_two]
    rw [hs, hp]
    exact mulI_sound (by decide : 0 < FloquetV45.S) ih ih

private theorem reduced_exp_sound {x : Iv} {z : ℝ}
    (hx : Contains FloquetV45.S x z) (hz : 0 ≤ z) (hz' : z ≤ 1) :
    Contains FloquetV45.S
      (let p := expLoop x 48
       let t := FloquetV45.divN (FloquetV45.mul p.1 x) 49
       (p.2.1, p.2.2 + 2*t.2)) (Real.exp z) := by
  have hp := expLoop_sound hx 48
  have ht : Contains FloquetV45.S
      (FloquetV45.divN (FloquetV45.mul (expLoop x 48).1 x) 49)
      (z^49 / ((49:ℕ).factorial:ℝ)) := by
    change Contains _ _ (z^(48+1) / ((48+1:ℕ).factorial:ℝ))
    rw [← term_succ]
    exact divN_sound (by decide : (0:ℤ) < 49)
      (mulI_sound (by decide : 0 < FloquetV45.S) hp.1 hx)
  have he := exp_enclosure hz hz' (by decide : 0 < 49)
  have hs : (0:ℝ) ≤ (FloquetV45.S:ℝ) := by exact_mod_cast (show 0 ≤ FloquetV45.S by decide)
  have hl := mul_le_mul_of_nonneg_right he.1 hs
  have hu := mul_le_mul_of_nonneg_right he.2 hs
  change (((expLoop x 48).2.1:ℤ):ℝ) ≤ Real.exp z * (FloquetV45.S:ℝ) ∧
    Real.exp z * (FloquetV45.S:ℝ) ≤
      (((expLoop x 48).2.2 +
        2 * (FloquetV45.divN (FloquetV45.mul (expLoop x 48).1 x) 49).2 : ℤ):ℝ)
  push_cast
  constructor <;> linarith [hp.2.1, hp.2.2, ht.2]

theorem expPos_sound_reduced (k : ℤ)
    (hz : 0 ≤ ((k:ℝ)/(FloquetV45.S:ℝ))/(2:ℝ)^(FloquetV45.reductions k))
    (hz' : ((k:ℝ)/(FloquetV45.S:ℝ))/(2:ℝ)^(FloquetV45.reductions k) ≤ 1) :
    Contains FloquetV45.S (FloquetV45.expPos k) (Real.exp ((k:ℝ)/(FloquetV45.S:ℝ))) := by
  let n := FloquetV45.reductions k
  let z : ℝ := ((k:ℝ)/(FloquetV45.S:ℝ))/(2:ℝ)^n
  let x := FloquetV45.divN (FloquetV45.pt k) ((2:ℤ)^n)
  have hs : (FloquetV45.S:ℝ) ≠ 0 := by exact_mod_cast (show FloquetV45.S ≠ 0 by decide)
  have hpt : Contains FloquetV45.S (FloquetV45.pt k) ((k:ℝ)/(FloquetV45.S:ℝ)) := by
    simp [Contains, FloquetV45.pt, div_mul_cancel₀ _ hs]
  have hx : Contains FloquetV45.S x z := by
    simpa [x, z, FloquetV45.divN, divN, FloquetV45.ceilD, ceilD] using (divN_sound (s := FloquetV45.S)
      (show (0:ℤ) < 2^n by positivity) hpt)
  have he : Real.exp ((k:ℝ)/(FloquetV45.S:ℝ)) = (Real.exp z)^(2^n) := by
    rw [← Real.exp_nat_mul]
    congr 1
    dsimp [z]
    push_cast
    field_simp
  rw [he]
  change Contains FloquetV45.S
    (squareLoop
      (let p := expLoop x 48
       let t := FloquetV45.divN (FloquetV45.mul p.1 x) 49
       (p.2.1, p.2.2 + 2*t.2)) n) _
  exact squareLoop_sound (reduced_exp_sound hx hz hz') n

private def threshold (n : ℕ) : ℤ := (FloquetV45.S/2) * 2^n

private def red (k : ℤ) (m : ℕ) : ℕ :=
  (List.range m).foldl (fun n _ => if k > threshold n then n+1 else n) 0

private theorem red_succ (k : ℤ) (m : ℕ) :
    red k (m+1) = if k > threshold (red k m) then red k m + 1 else red k m := by
  simp [red, List.range_succ, List.foldl_append]

private theorem red_inv (k : ℤ) (m : ℕ) :
    k ≤ threshold (red k m) ∨ red k m = m := by
  induction m with
  | zero => exact Or.inr rfl
  | succ m ih =>
    by_cases h : k ≤ threshold (red k m)
    · left
      rw [red_succ, if_neg (not_lt.mpr h)]
      exact h
    · right
      rw [red_succ, if_pos (lt_of_not_ge h), ih.resolve_left h]

private theorem red_bound (k : ℤ) (hk : k ≤ threshold 32) :
    k ≤ threshold (FloquetV45.reductions k) := by
  change k ≤ threshold (red k 32)
  rcases red_inv k 32 with h | h
  · exact h
  · rwa [h]

private def nn (a : Iv) : Prop := 0 ≤ a.1 ∧ 0 ≤ a.2

private theorem ceil_nn (a b : ℤ) (ha : 0 ≤ a) (hb : 0 < b) :
    0 ≤ FloquetV45.ceilD a b := by
  have hc := Int.ediv_mul_le (-a) (ne_of_gt hb)
  unfold FloquetV45.ceilD
  have : 0 ≤ -((-a)/b) * b := by rw [neg_mul]; omega
  exact nonneg_of_mul_nonneg_left this hb

private theorem q_nn (z : ℤ) (hz : 0 ≤ z) : nn (FloquetV45.q z) := by
  exact ⟨mul_nonneg hz (by decide : 0 ≤ FloquetV45.S),
         mul_nonneg hz (by decide : 0 ≤ FloquetV45.S)⟩

private theorem add_nn {a b : Iv} (ha : nn a) (hb : nn b) :
    nn (FloquetV45.add a b) :=
  ⟨add_nonneg ha.1 hb.1, add_nonneg ha.2 hb.2⟩

private theorem divN_nn {a : Iv} {n : ℤ} (ha : nn a) (hn : 0 < n) :
    nn (FloquetV45.divN a n) :=
  ⟨Int.ediv_nonneg ha.1 hn.le, ceil_nn _ _ ha.2 hn⟩

private theorem mul_nn {a b : Iv} (ha : nn a) (hb : nn b) :
    nn (FloquetV45.mul a b) := by
  have hp := mul_nonneg ha.1 hb.1
  have hq := mul_nonneg ha.1 hb.2
  have hr := mul_nonneg ha.2 hb.1
  have ht := mul_nonneg ha.2 hb.2
  change 0 ≤ min (min (a.1*b.1) (a.1*b.2)) (min (a.2*b.1) (a.2*b.2)) / FloquetV45.S ∧
    0 ≤ FloquetV45.ceilD
      (max (max (a.1*b.1) (a.1*b.2)) (max (a.2*b.1) (a.2*b.2))) FloquetV45.S
  exact ⟨Int.ediv_nonneg (le_min (le_min hp hq) (le_min hr ht)) (by decide),
    ceil_nn _ _ (hp.trans ((le_max_left _ _).trans (le_max_left _ _))) (by decide)⟩

private theorem expLoop_nn {x : Iv} (hx : nn x) (m : ℕ) :
    nn (expLoop x m).1 ∧ nn (expLoop x m).2 := by
  induction m with
  | zero => exact ⟨q_nn 1 (by decide), q_nn 1 (by decide)⟩
  | succ m ih =>
    have he : expLoop x (m+1) =
        (FloquetV45.divN (FloquetV45.mul (expLoop x m).1 x) (Int.ofNat (m+1)),
         FloquetV45.add (expLoop x m).2
          (FloquetV45.divN (FloquetV45.mul (expLoop x m).1 x) (Int.ofNat (m+1)))) := by
      simp [expLoop, List.range_succ, List.foldl_append]
    rw [he]
    have ht := divN_nn (mul_nn ih.1 hx) (show (0:ℤ) < Int.ofNat (m+1) from by
      change (0:ℤ) < ((m+1:ℕ):ℤ)
      exact_mod_cast Nat.zero_lt_succ m)
    exact ⟨ht, add_nn ih.2 ht⟩

private theorem squareLoop_nn {a : Iv} (ha : nn a) (n : ℕ) : nn (squareLoop a n) := by
  induction n with
  | zero => exact ha
  | succ n ih =>
    have he : squareLoop a (n+1) = FloquetV45.mul (squareLoop a n) (squareLoop a n) := by
      simp [squareLoop, List.range_succ, List.foldl_append]
    rw [he]
    exact mul_nn ih ih

theorem expPos_nonneg (k : ℤ) (hk : 0 ≤ k) : 0 ≤ (FloquetV45.expPos k).1 := by
  let n := FloquetV45.reductions k
  let x := FloquetV45.divN (FloquetV45.pt k) ((2:ℤ)^n)
  have hx : nn x := divN_nn (show nn (FloquetV45.pt k) from ⟨hk, hk⟩) (by positivity)
  have hp := expLoop_nn hx 48
  have ht := divN_nn (mul_nn hp.1 hx) (by decide : (0:ℤ) < 49)
  have ha : nn ((expLoop x 48).2.1,
      (expLoop x 48).2.2 + 2 *
        (FloquetV45.divN (FloquetV45.mul (expLoop x 48).1 x) 49).2) :=
    ⟨hp.2.1, add_nonneg hp.2.2 (mul_nonneg (by decide) ht.2)⟩
  exact (squareLoop_nn ha n).1

private def high (a : Iv) : Prop := FloquetV45.S ≤ a.1 ∧ FloquetV45.S ≤ a.2

private theorem ceil_ge' (a b : ℤ) (hb : 0 < b) : a ≤ FloquetV45.ceilD a b * b := by
  have h := Int.ediv_mul_le (-a) (ne_of_gt hb)
  unfold FloquetV45.ceilD
  rw [neg_mul]
  omega

private theorem high_add {a b : Iv} (ha : high a) (hb : nn b) :
    high (FloquetV45.add a b) :=
  ⟨ha.1.trans (le_add_of_nonneg_right hb.1), ha.2.trans (le_add_of_nonneg_right hb.2)⟩

private theorem high_mul {a b : Iv} (ha : high a) (hb : high b) :
    high (FloquetV45.mul a b) := by
  have hs : 0 < FloquetV45.S := by decide
  have hp := mul_le_mul ha.1 hb.1 hs.le (hs.le.trans ha.1)
  have hq := mul_le_mul ha.1 hb.2 hs.le (hs.le.trans ha.1)
  have hr := mul_le_mul ha.2 hb.1 hs.le (hs.le.trans ha.2)
  have ht := mul_le_mul ha.2 hb.2 hs.le (hs.le.trans ha.2)
  change FloquetV45.S ≤
      min (min (a.1*b.1) (a.1*b.2)) (min (a.2*b.1) (a.2*b.2)) / FloquetV45.S ∧
    FloquetV45.S ≤ FloquetV45.ceilD
      (max (max (a.1*b.1) (a.1*b.2)) (max (a.2*b.1) (a.2*b.2))) FloquetV45.S
  constructor
  · exact (Int.le_ediv_iff_mul_le hs).2 (le_min (le_min hp hq) (le_min hr ht))
  · apply le_of_mul_le_mul_right _ hs
    exact (hp.trans ((le_max_left _ _).trans (le_max_left _ _))).trans (ceil_ge' _ _ hs)

private theorem expLoop_high {x : Iv} (hx : nn x) (m : ℕ) : high (expLoop x m).2 := by
  induction m with
  | zero => simp [expLoop, high, FloquetV45.q]
  | succ m ih =>
    have he : (expLoop x (m+1)).2 = FloquetV45.add (expLoop x m).2
        (FloquetV45.divN (FloquetV45.mul (expLoop x m).1 x) (Int.ofNat (m+1))) := by
      simp [expLoop, List.range_succ, List.foldl_append]
    rw [he]
    apply high_add ih
    apply divN_nn (mul_nn (expLoop_nn hx m).1 hx)
    change (0:ℤ) < ((m+1:ℕ):ℤ)
    exact_mod_cast Nat.zero_lt_succ m

private theorem squareLoop_high {a : Iv} (ha : high a) (n : ℕ) : high (squareLoop a n) := by
  induction n with
  | zero => exact ha
  | succ n ih =>
    have he : squareLoop a (n+1) = FloquetV45.mul (squareLoop a n) (squareLoop a n) := by
      simp [squareLoop, List.range_succ, List.foldl_append]
    rw [he]
    exact high_mul ih ih

theorem expPos_positive (k : ℤ) (hk : 0 ≤ k) : 0 < (FloquetV45.expPos k).1 := by
  let n := FloquetV45.reductions k
  let x := FloquetV45.divN (FloquetV45.pt k) ((2:ℤ)^n)
  have hx : nn x := divN_nn (show nn (FloquetV45.pt k) from ⟨hk, hk⟩) (by positivity)
  have hp := expLoop_high hx 48
  have ht := divN_nn (mul_nn (expLoop_nn hx 48).1 hx) (by decide : (0:ℤ) < 49)
  have ha : high ((expLoop x 48).2.1,
      (expLoop x 48).2.2 + 2 *
        (FloquetV45.divN (FloquetV45.mul (expLoop x 48).1 x) 49).2) :=
    ⟨hp.1, hp.2.trans (le_add_of_nonneg_right (mul_nonneg (by decide) ht.2))⟩
  exact lt_of_lt_of_le (by decide : 0 < FloquetV45.S) (squareLoop_high ha n).1

theorem expPos_sound (k : ℤ) (hk : 0 ≤ k)
    (hk' : k ≤ (FloquetV45.S/2) * (2:ℤ)^32) :
    Contains FloquetV45.S (FloquetV45.expPos k) (Real.exp ((k:ℝ)/(FloquetV45.S:ℝ))) := by
  let n := FloquetV45.reductions k
  have hs : (0:ℝ) < (FloquetV45.S:ℝ) := by exact_mod_cast (show 0 < FloquetV45.S by decide)
  have hk0 : (0:ℝ) ≤ (k:ℝ) := by exact_mod_cast hk
  have hkn : (k:ℝ) ≤ ((FloquetV45.S/2:ℤ):ℝ) * (2:ℝ)^n := by
    exact_mod_cast red_bound k hk'
  have hs' : ((FloquetV45.S/2:ℤ):ℝ) ≤ (FloquetV45.S:ℝ) := by
    exact_mod_cast (show FloquetV45.S/2 ≤ FloquetV45.S by decide)
  apply expPos_sound_reduced
  · exact div_nonneg (div_nonneg hk0 hs.le) (by positivity)
  · change ((k:ℝ)/(FloquetV45.S:ℝ))/(2:ℝ)^n ≤ 1
    apply (div_le_iff₀ (by positivity : (0:ℝ) < 2^n)).2
    apply (div_le_iff₀ hs).2
    have hh := mul_le_mul_of_nonneg_right hs' (show (0:ℝ) ≤ 2^n by positivity)
    nlinarith

#print axioms expLoop_sound
#print axioms expPos_sound_reduced
#print axioms expPos_sound
#print axioms expPos_nonneg
#print axioms expPos_positive
end
end FloquetBridge
end
