module
public import IntervalCorrespondence
public import Mathlib.Data.List.Forall2

@[expose] public section


/-! Soundness of the V45 vector Horner evaluator at each valid coordinate.
The coefficient enclosures and the step-size enclosure are explicit inputs. -/
namespace FloquetBridge

noncomputable section

def hornerReal (a : List ℝ) (h : ℝ) : ℝ :=
  match a.reverse with
  | [] => 0
  | x :: xs => xs.foldl (fun acc v => v + acc*h) x

def portedHornerBridge_coord (j : ℕ) (v : FloquetV45.Vec) (x : ℝ) : Prop :=
  j < v.length ∧ Contains FloquetV45.S (FloquetV45.atV v j) x

private theorem horner_update {j : ℕ} {v a : FloquetV45.Vec} {x y h : ℝ} {H : Iv}
    (hv : portedHornerBridge_coord j v x) (ha : portedHornerBridge_coord j a y) (hh : Contains FloquetV45.S H h) :
    portedHornerBridge_coord j (FloquetV45.va v (a.map (fun z => FloquetV45.mul z H))) (x+y*h) := by
  have hl : j < (FloquetV45.va v (a.map (fun z => FloquetV45.mul z H))).length := by
    simpa only [FloquetV45.va, List.length_zipWith, List.length_map, lt_min_iff] using
      (show j < v.length ∧ j < a.length from ⟨hv.1, ha.1⟩)
  have he : FloquetV45.atV (FloquetV45.va v (a.map (fun z => FloquetV45.mul z H))) j =
      FloquetV45.add (FloquetV45.atV v j) (FloquetV45.mul (FloquetV45.atV a j) H) := by
    simp only [FloquetV45.atV, FloquetV45.va, List.getElem?_zipWith, List.getElem?_map,
      List.getElem?_eq_getElem hv.1, List.getElem?_eq_getElem ha.1, Option.map_some,
      Option.getD_some]
  refine ⟨hl, ?_⟩
  rw [he]
  exact addI_sound hv.2 (mulI_sound (by decide : 0 < FloquetV45.S) ha.2 hh)

private theorem fold_horner {j : ℕ} {vs : List FloquetV45.Vec} {xs : List ℝ}
    {a : FloquetV45.Vec} {y h : ℝ} {H : Iv}
    (hr : List.Forall₂ (portedHornerBridge_coord j) vs xs) (ha : portedHornerBridge_coord j a y)
    (hh : Contains FloquetV45.S H h) :
    portedHornerBridge_coord j (vs.foldl (fun acc v => FloquetV45.va v (acc.map (fun z => FloquetV45.mul z H))) a)
      (xs.foldl (fun acc x => x + acc*h) y) := by
  induction hr generalizing a y with
  | nil => exact ha
  | cons hv hrs ih => exact ih (horner_update hv ha hh)

theorem hornerV_sound {j : ℕ} {A : List FloquetV45.Vec} {B : List ℝ} {H : Iv} {h : ℝ}
    (hA : A ≠ []) (hAB : List.Forall₂ (portedHornerBridge_coord j) A B)
    (hh : Contains FloquetV45.S H h) :
    Contains FloquetV45.S (FloquetV45.atV (FloquetV45.hornerV A H) j) (hornerReal B h) := by
  have hr := List.rel_reverse hAB
  unfold FloquetV45.hornerV hornerReal
  cases ha : A.reverse with
  | nil => exact (hA (List.reverse_eq_nil_iff.mp ha)).elim
  | cons v vs =>
    cases hb : B.reverse with
    | nil => simp [ha, hb] at hr
    | cons x xs =>
      rw [ha, hb] at hr
      cases hr with
      | cons hv hrs =>
        exact (fold_horner hrs hv hh).2

#print axioms hornerV_sound
end
end FloquetBridge
end
