module
public import ConcreteLedger28
import RealShard0200
import WideShard0250
import WideShard0300
import WideShard0350

public section
namespace FloquetCertGroup.G0200
open FloquetBridge FloquetV45 FloquetConcreteLedger
noncomputable section
set_option maxHeartbeats 20000000

theorem certs (b : ℕ) (hl : 4 ≤ b) (hu : b < 8) :
    ∀ i < 50, StepCertificate (steps b i).X (frames b i).C (steps b i).E (steps b i).U nominalTime := by
  interval_cases b
  · exact FloquetRealShard.B0200.certs
  · exact FloquetWideShard.B0250.certs
  · exact FloquetWideShard.B0300.certs
  · exact FloquetWideShard.B0350.certs

#print axioms FloquetCertGroup.G0200.certs
end
end FloquetCertGroup.G0200
end
