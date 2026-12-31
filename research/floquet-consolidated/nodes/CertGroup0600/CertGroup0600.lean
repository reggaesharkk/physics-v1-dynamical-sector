module
public import ConcreteLedger28
import WideShard0600
import WideShard0650
import WideShard0700
import WideShard0750

public section
namespace FloquetCertGroup.G0600
open FloquetBridge FloquetV45 FloquetConcreteLedger
noncomputable section
set_option maxHeartbeats 20000000

def certs (b : ℕ) (hl : 12 ≤ b) (hu : b < 16) :
    ∀ i < 50, StepCertificate (steps b i).X (frames b i).C (steps b i).E (steps b i).U nominalTime := by
  interval_cases b
  · exact FloquetWideShard.B0600.certs
  · exact FloquetWideShard.B0650.certs
  · exact FloquetWideShard.B0700.certs
  · exact FloquetWideShard.B0750.certs

#print axioms FloquetCertGroup.G0600.certs
end
end FloquetCertGroup.G0600
end
