module
public import ConcreteLedger28
import WideShard1200
import WideShard1250
import WideShard1300
import WideShard1350

public section
namespace FloquetCertGroup.G1200
open FloquetBridge FloquetV45 FloquetConcreteLedger
noncomputable section
set_option maxHeartbeats 20000000

def certs (b : ℕ) (hl : 24 ≤ b) (hu : b < 28) :
    ∀ i < 50, StepCertificate (steps b i).X (frames b i).C (steps b i).E (steps b i).U nominalTime := by
  interval_cases b
  · exact FloquetWideShard.B1200.certs
  · exact FloquetWideShard.B1250.certs
  · exact FloquetWideShard.B1300.certs
  · exact FloquetWideShard.B1350.certs

#print axioms FloquetCertGroup.G1200.certs
end
end FloquetCertGroup.G1200
end
