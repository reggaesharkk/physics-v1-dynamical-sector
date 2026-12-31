module
public import CenterBlock0150
import Chunk0176

public section
namespace FloquetRealShard.B0176
open FloquetBridge FloquetV45 FloquetReturnData.Block0150
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 2, StepCertificate (steps (26 + i)).X (frames (26 + i)).C
    (steps (26 + i)).E (steps (26 + i)).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C0176.certificate_0176
  · exact FloquetConcreteChunk.C0176.certificate_0177

#print axioms FloquetRealShard.B0176.certs
end
end FloquetRealShard.B0176
end
