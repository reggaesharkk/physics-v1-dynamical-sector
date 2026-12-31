module
public import FloquetCore

@[expose] public section


/-! Small integer predicates for independent tube-margin certificates. -/
namespace FloquetTube

def iabs (x : Int) : Int := max x (-x)

def bound (G : FloquetV45.Vec) (j : Nat) : Int :=
  max (iabs (FloquetV45.atV G j).1) (iabs (FloquetV45.atV G j).2)

def marginAt (C T G : FloquetV45.Vec) (H : FloquetV45.Iv) (j : Nat) : Prop :=
  (FloquetV45.atV T j).1 * FloquetV45.S + bound G j * H.2 <
    (FloquetV45.atV C j).1 * FloquetV45.S ∧
  (FloquetV45.atV C j).2 * FloquetV45.S + bound G j * H.2 <
    (FloquetV45.atV T j).2 * FloquetV45.S

instance (C T G : FloquetV45.Vec) (H : FloquetV45.Iv) (j : Nat) :
    Decidable (marginAt C T G H j) := by
  unfold marginAt
  infer_instance

def marginCheck (C T G : FloquetV45.Vec) (H : FloquetV45.Iv) : Prop :=
  marginAt C T G H 0 ∧ marginAt C T G H 1 ∧ marginAt C T G H 2

instance (C T G : FloquetV45.Vec) (H : FloquetV45.Iv) :
    Decidable (marginCheck C T G H) := by
  unfold marginCheck
  infer_instance

def rangeCheck (X : FloquetV45.Vec) : Prop :=
  2 * iabs (FloquetV45.atV X 1).1 ≤ (FloquetV45.S/2)*2^32 ∧
  2 * iabs (FloquetV45.atV X 1).2 ≤ (FloquetV45.S/2)*2^32 ∧
  2 * iabs (FloquetV45.atV X 2).1 ≤ (FloquetV45.S/2)*2^32 ∧
  2 * iabs (FloquetV45.atV X 2).2 ≤ (FloquetV45.S/2)*2^32

instance (X : FloquetV45.Vec) : Decidable (rangeCheck X) := by
  unfold rangeCheck
  infer_instance

end FloquetTube
end
