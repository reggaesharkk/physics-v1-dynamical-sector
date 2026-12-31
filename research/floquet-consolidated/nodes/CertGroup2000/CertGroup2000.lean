module
public import ConcreteLedger28
import WideShard2000
import WideShard2050
import WideShard2100
import WideShard2150

public section
namespace FloquetCertGroup.G2000
open FloquetBridge FloquetV45 FloquetConcreteLedger
noncomputable section
set_option maxHeartbeats 20000000

def certs (b : ℕ) (hl : 40 ≤ b) (hu : b < 44) :
    ∀ i < 50, StepCertificate (steps b i).X (frames b i).C (steps b i).E (steps b i).U nominalTime := by
  interval_cases b
  · exact FloquetWideShard.B2000.certs
  · exact FloquetWideShard.B2050.certs
  · exact FloquetWideShard.B2100.certs
  · exact FloquetWideShard.B2150.certs

#print axioms FloquetCertGroup.G2000.certs
end
end FloquetCertGroup.G2000
end
