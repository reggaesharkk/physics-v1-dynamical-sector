module
public import ConcreteLedger28
import WideShard0400
import WideShard0450
import WideShard0500
import WideShard0550

public section
namespace FloquetCertGroup.G0400
open FloquetBridge FloquetV45 FloquetConcreteLedger
noncomputable section
set_option maxHeartbeats 20000000

def certs (b : ℕ) (hl : 8 ≤ b) (hu : b < 12) :
    ∀ i < 50, StepCertificate (steps b i).X (frames b i).C (steps b i).E (steps b i).U nominalTime := by
  interval_cases b
  · exact FloquetWideShard.B0400.certs
  · exact FloquetWideShard.B0450.certs
  · exact FloquetWideShard.B0500.certs
  · exact FloquetWideShard.B0550.certs

#print axioms FloquetCertGroup.G0400.certs
end
end FloquetCertGroup.G0400
end
