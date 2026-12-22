module
public import TubeInteger

@[expose] public section


/-! One dyadic tick of slack around each initial coordinate. -/
namespace FloquetTube

def inflate (X : FloquetV45.Vec) : FloquetV45.Vec :=
  [((FloquetV45.atV X 0).1 - 1, (FloquetV45.atV X 0).2 + 1),
   ((FloquetV45.atV X 1).1 - 1, (FloquetV45.atV X 1).2 + 1),
   ((FloquetV45.atV X 2).1 - 1, (FloquetV45.atV X 2).2 + 1)]

theorem atV_inflate (X : FloquetV45.Vec) (j : Fin 3) :
    FloquetV45.atV (inflate X) j.val =
      ((FloquetV45.atV X j.val).1 - 1, (FloquetV45.atV X j.val).2 + 1) := by
  have hj : j.val = 0 ∨ j.val = 1 ∨ j.val = 2 := by
    have := j.isLt
    omega
  rcases hj with h | h | h <;> simp [h, inflate, FloquetV45.atV]

#print axioms atV_inflate
end FloquetTube
end
