module
public import ConcreteLedger28
import WideShard2200
import WideShard2250
import WideShard2300
import WideShard2350

public section
namespace FloquetCertGroup.G2200
open FloquetBridge FloquetV45 FloquetConcreteLedger
noncomputable section
set_option maxHeartbeats 20000000

def certs (b : ℕ) (hl : 44 ≤ b) (hu : b < 48) :
    ∀ i < 50, StepCertificate (steps b i).X (frames b i).C (steps b i).E (steps b i).U nominalTime := by
  interval_cases b
  · exact FloquetWideShard.B2200.certs
  · exact FloquetWideShard.B2250.certs
  · exact FloquetWideShard.B2300.certs
  · exact FloquetWideShard.B2350.certs

#print axioms FloquetCertGroup.G2200.certs
end
end FloquetCertGroup.G2200
end
