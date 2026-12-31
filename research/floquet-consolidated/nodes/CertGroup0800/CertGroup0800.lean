module
public import ConcreteLedger28
import WideShard0800
import WideShard0850
import WideShard0900
import WideShard0950

public section
namespace FloquetCertGroup.G0800
open FloquetBridge FloquetV45 FloquetConcreteLedger
noncomputable section
set_option maxHeartbeats 20000000

def certs (b : ℕ) (hl : 16 ≤ b) (hu : b < 20) :
    ∀ i < 50, StepCertificate (steps b i).X (frames b i).C (steps b i).E (steps b i).U nominalTime := by
  interval_cases b
  · exact FloquetWideShard.B0800.certs
  · exact FloquetWideShard.B0850.certs
  · exact FloquetWideShard.B0900.certs
  · exact FloquetWideShard.B0950.certs

#print axioms FloquetCertGroup.G0800.certs
end
end FloquetCertGroup.G0800
end
