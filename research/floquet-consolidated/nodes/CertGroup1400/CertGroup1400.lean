module
public import ConcreteLedger28
import WideShard1400
import WideShard1450
import WideShard1500
import WideShard1550

public section
namespace FloquetCertGroup.G1400
open FloquetBridge FloquetV45 FloquetConcreteLedger
noncomputable section
set_option maxHeartbeats 20000000

def certs (b : ℕ) (hl : 28 ≤ b) (hu : b < 32) :
    ∀ i < 50, StepCertificate (steps b i).X (frames b i).C (steps b i).E (steps b i).U nominalTime := by
  interval_cases b
  · exact FloquetWideShard.B1400.certs
  · exact FloquetWideShard.B1450.certs
  · exact FloquetWideShard.B1500.certs
  · exact FloquetWideShard.B1550.certs

#print axioms FloquetCertGroup.G1400.certs
end
end FloquetCertGroup.G1400
end
