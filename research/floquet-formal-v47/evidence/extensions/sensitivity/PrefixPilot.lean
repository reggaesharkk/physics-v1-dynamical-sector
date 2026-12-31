import PeriodicFloquet
import Neutral0000
import Neutral0001
import Affine0000
import Mathlib.Tactic.IntervalCases

/-! A concrete two-step pilot using the signed integer and real certificates. -/
namespace FloquetPrefixPilot
open FloquetBridge FloquetV45 FloquetReturnData FloquetAffineRows Set
noncomputable section
set_option maxRecDepth 1000
set_option maxHeartbeats 20000000

def cv : ℕ → Vec
  | 0 => C_0000
  | 1 => C_0001
  | _ => NC_0001
def dv : ℕ → Vec
  | 0 => D_0000
  | 1 => D_0001
  | _ => ND_0001
def wv : ℕ → Mat
  | 0 => W_0000
  | 1 => W_0001
  | _ => NW_0001
def xv : ℕ → Vec
  | 0 => X_0000
  | _ => X_0001
def ev : ℕ → Vec
  | 0 => E_0000
  | _ => E_0001
def uv : ℕ → Mat
  | 0 => U_0000
  | _ => U_0001

def point (v : Vec) : State :=
  (((atV v 0).1:ℝ)/(S:ℝ), ((atV v 1).1:ℝ)/(S:ℝ), ((atV v 2).1:ℝ)/(S:ℝ))

theorem point_relation (a b c : ℤ) :
    VecRel [(a,a),(b,b),(c,c)] (stateList (point [(a,a),(b,b),(c,c)])) := by
  have hs : (S:ℝ) ≠ 0 := by exact_mod_cast (show S ≠ 0 by decide)
  simp [VecRel, stateList, point, atV, Contains, hs]

def cert (k : ℕ) (hk : k < 2) : StepCertificate (xv k) (cv k) (ev k) (uv k) nominalTime := by
  interval_cases k
  · exact FloquetBound.Row0000.certified_step
  · exact FloquetBound.Row0001.certified_step

theorem centers : ∀ k ≤ 2, VecRel (cv k) (stateList (point (cv k))) := by
  intro k hk
  interval_cases k <;> exact point_relation _ _ _

theorem checks : ∀ k < 2, FloquetAffine.check B (cv k) (wv k) (dv k) (xv k) (uv k)
    (ev k) (cv (k+1)) (wv (k+1)) (dv (k+1)) := by
  intro k hk
  interval_cases k
  · exact checked_0000
  · exact checked_0001

theorem centers_in_boxes : ∀ k < 2, point (cv k) ∈ stateBox (xv k) := by
  intro k hk
  interval_cases k
  · apply stateRel_mem_box
    norm_num [StateRel, Contains, xv, cv, point, atV, S, X_0000, C_0000]
  · apply stateRel_mem_box
    norm_num [StateRel, Contains, xv, cv, point, atV, S, X_0001, C_0001]

theorem prefix_two : ∃ (F : ℕ → State → State) (M : RMat3),
    (∃ α : ℝ → State, α 0 = point (cv 0) ∧ α (((2:ℕ):ℝ)*nominalTime) = flowChain F 2 (point (cv 0)) ∧
      ∀ t ∈ Icc 0 (((2:ℕ):ℝ)*nominalTime),
        HasDerivWithinAt α (stateField wall (α t)) (Icc 0 (((2:ℕ):ℝ)*nominalTime)) t) ∧
    HasFDerivAt (flowChain F 2) (stateMatrix M) (point (cv 0)) ∧
    MatRel (wv 2) (matrixList M) ∧
    stateMatrix M (stateField wall (point (cv 0))) = stateField wall (flowChain F 2 (point (cv 0))) := by
  have hB : VecRel B (stateList (0:State)) := by
    norm_num [VecRel, stateList, Contains, B, FloquetAffineRows.B, radius, FloquetV45.sym, q, S]
  have hM : MatRel (wv 0) (matrixList one3) := by
    change MatRel FloquetV45.eye (matrixList one3)
    exact eye_encloses
  have hD : VecRel (dv 0) (stateList (0:State)) := by
    norm_num [VecRel, stateList, Contains, dv, D_0000]
  have hstart : point (cv 0) = point (cv 0) + stateMatrix one3 (0:State) + 0 := by simp
  have hEl : ∀ k < 2, (ev k).length = 3 := by
    intro k hk
    interval_cases k <;> rfl
  have h0 : wv 0 = FloquetV45.eye := rfl
  have hW : ∀ k < 2, wv (k+1) = FloquetV45.mm (uv k) (wv k) := by
    intro k hk
    exact (checks k hk).2.2.1
  obtain ⟨F, M, hF, hd, hm, hn, hx, _⟩ := certified_steps_compose B cv dv xv ev wv uv
    (0:State) (point (cv 0)) (fun k => point (cv k)) one3 (0:State) cert hB centers hM hD
    hstart checks centers_in_boxes hEl h0 hW
  have ht : (0:ℝ) ≤ nominalTime := by norm_num [nominalTime]
  exact ⟨F, M, certified_chain_trajectory cert F hF ht _ hx, hd, hm, hn⟩

#print axioms point_relation
#print axioms cert
#print axioms centers
#print axioms checks
#print axioms centers_in_boxes
#print axioms prefix_two
end
end FloquetPrefixPilot
