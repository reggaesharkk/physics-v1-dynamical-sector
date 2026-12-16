import CenterBlock0100
import NeutralSplit0134

/-! A real-flow certificate attached to the corresponding affine ledger row. -/
namespace FloquetConcretePilot
open FloquetBridge FloquetV45 FloquetReturnData.Block0100
noncomputable section
set_option maxHeartbeats 20000000

def certificate_0134 : StepCertificate (steps 34).X (frames 34).C
    (steps 34).E (steps 34).U nominalTime := by
  change StepCertificate FloquetV45.Row0134.X FloquetV45.Row0134.center
    FloquetV45.Row0134.expectedEnd FloquetV45.Row0134.expectedU nominalTime
  exact FloquetBound.Row0134.certified_step

#print axioms certificate_0134
end
end FloquetConcretePilot
