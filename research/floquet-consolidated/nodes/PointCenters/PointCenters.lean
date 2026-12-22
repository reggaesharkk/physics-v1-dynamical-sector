module
public import ShardedAssembly
public import Mathlib.Tactic.IntervalCases

@[expose] public section


/-! Exact dyadic centers and their tube membership. -/
namespace FloquetReturnData
open FloquetBridge FloquetV45
noncomputable section

def pointCenter (C : Vec) : State :=
  (((atV C 0).1:ℝ)/(S:ℝ), ((atV C 1).1:ℝ)/(S:ℝ), ((atV C 2).1:ℝ)/(S:ℝ))

abbrev CenterCheck (C X : Vec) : Prop :=
  C.length = 3 ∧ ∀ i : Fin 3,
    (atV C i.val).1 ≤ (atV C i.val).2 ∧
    (atV X i.val).1 ≤ (atV C i.val).1 ∧ (atV C i.val).1 ≤ (atV X i.val).2

private theorem lower_contains {a b : FloquetV45.Iv} (hl : a.1 ≤ b.1) (hu : b.1 ≤ a.2) :
    Contains S a (((b.1:ℝ)/(S:ℝ))) := by
  have hs : (S:ℝ) ≠ 0 := by exact_mod_cast (show S ≠ 0 by decide)
  change (a.1:ℝ) ≤ ((b.1:ℝ)/(S:ℝ))*(S:ℝ) ∧ ((b.1:ℝ)/(S:ℝ))*(S:ℝ) ≤ (a.2:ℝ)
  rw [div_mul_cancel₀ _ hs]
  exact ⟨by exact_mod_cast hl, by exact_mod_cast hu⟩

private theorem stateRel_vec {C : Vec} {x : State} (hlen : C.length = 3)
    (hx : StateRel C x) : VecRel C (stateList x) := by
  cases C with
  | nil => simp at hlen
  | cons a C =>
    cases C with
    | nil => simp at hlen
    | cons b C =>
      cases C with
      | nil => simp at hlen
      | cons c C =>
        have he : C = [] := List.eq_nil_of_length_eq_zero (by simpa using hlen)
        subst C
        exact .cons hx.1 (.cons hx.2.1 (.cons hx.2.2 .nil))

theorem center_check_sound {C X : Vec} (h : CenterCheck C X) :
    VecRel C (stateList (pointCenter C)) ∧ pointCenter C ∈ stateBox X := by
  have hc : StateRel C (pointCenter C) :=
    ⟨lower_contains le_rfl (h.2 0).1, lower_contains le_rfl (h.2 1).1,
      lower_contains le_rfl (h.2 2).1⟩
  have hx : StateRel X (pointCenter C) :=
    ⟨lower_contains (h.2 0).2.1 (h.2 0).2.2, lower_contains (h.2 1).2.1 (h.2 1).2.2,
      lower_contains (h.2 2).2.1 (h.2 2).2.2⟩
  exact ⟨stateRel_vec h.1 hc, stateRel_mem_box hx⟩

#print axioms center_check_sound
end
end FloquetReturnData
end
