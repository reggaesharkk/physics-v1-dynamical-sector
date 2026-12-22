module
public import ConcreteLedger28
import WideShard1000
import WideShard1050
import WideShard1100
import WideShard1150

public section
namespace FloquetCertGroup.G1000
open FloquetBridge FloquetV45 FloquetConcreteLedger
noncomputable section
set_option maxHeartbeats 20000000

def certs (b : ℕ) (hl : 20 ≤ b) (hu : b < 24) :
    ∀ i < 50, StepCertificate (steps b i).X (frames b i).C (steps b i).E (steps b i).U nominalTime := by
  interval_cases b
  · exact FloquetWideShard.B1000.certs
  · exact FloquetWideShard.B1050.certs
  · exact FloquetWideShard.B1100.certs
  · exact FloquetWideShard.B1150.certs

#print axioms FloquetCertGroup.G1000.certs
end
end FloquetCertGroup.G1000
end
