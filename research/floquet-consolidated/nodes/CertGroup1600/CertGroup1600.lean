module
public import ConcreteLedger28
import WideShard1600
import WideShard1650
import WideShard1700
import WideShard1750

public section
namespace FloquetCertGroup.G1600
open FloquetBridge FloquetV45 FloquetConcreteLedger
noncomputable section
set_option maxHeartbeats 20000000

def certs (b : ℕ) (hl : 32 ≤ b) (hu : b < 36) :
    ∀ i < 50, StepCertificate (steps b i).X (frames b i).C (steps b i).E (steps b i).U nominalTime := by
  interval_cases b
  · exact FloquetWideShard.B1600.certs
  · exact FloquetWideShard.B1650.certs
  · exact FloquetWideShard.B1700.certs
  · exact FloquetWideShard.B1750.certs

#print axioms FloquetCertGroup.G1600.certs
end
end FloquetCertGroup.G1600
end
