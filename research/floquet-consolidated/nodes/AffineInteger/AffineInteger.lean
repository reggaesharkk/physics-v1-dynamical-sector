module
public import FloquetCore

@[expose] public section


/-! Exact integer bookkeeping for the affine representation in V37. -/
namespace FloquetAffine

def mv (M : FloquetV45.Mat) (v : FloquetV45.Vec) : FloquetV45.Vec :=
  M.map (fun row => FloquetV45.dot row v)

def midpoint (v : FloquetV45.Vec) : FloquetV45.Vec :=
  v.map (fun p => let m := (p.1+p.2)/2; (m,m))

def check (B C : FloquetV45.Vec) (W : FloquetV45.Mat) (D X : FloquetV45.Vec)
    (U : FloquetV45.Mat) (E NC : FloquetV45.Vec) (NW : FloquetV45.Mat)
    (ND : FloquetV45.Vec) : Prop :=
  X = FloquetV45.va (FloquetV45.va C (mv W B)) D ∧
  NC = midpoint E ∧ NW = FloquetV45.mm U W ∧
  ND = FloquetV45.va (mv U D) (List.zipWith FloquetV45.sub E NC)

instance (B C : FloquetV45.Vec) (W : FloquetV45.Mat) (D X : FloquetV45.Vec)
    (U : FloquetV45.Mat) (E NC : FloquetV45.Vec) (NW : FloquetV45.Mat)
    (ND : FloquetV45.Vec) : Decidable (check B C W D X U E NC NW ND) := by
  unfold check
  infer_instance

end FloquetAffine
end
