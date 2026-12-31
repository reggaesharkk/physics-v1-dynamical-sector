module
public import ConcreteLedger28
import RealShard0000
import RealShard0050
import RealShard0100
import RealShard0150

public section
namespace FloquetCertGroup.G0000
open FloquetBridge FloquetV45 FloquetConcreteLedger
noncomputable section
set_option maxHeartbeats 20000000

def certs (b : ℕ) (hl : 0 ≤ b) (hu : b < 4) :
    ∀ i < 50, StepCertificate (steps b i).X (frames b i).C (steps b i).E (steps b i).U nominalTime := by
  interval_cases b
  · exact FloquetRealShard.B0000.certs
  · exact FloquetRealShard.B0050.certs
  · exact FloquetRealShard.B0100.certs
  · exact FloquetRealShard.B0150.certs

#print axioms FloquetCertGroup.G0000.certs
end
end FloquetCertGroup.G0000
end
