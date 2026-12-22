module
public import ConcreteLedger28
import WideShard1800
import WideShard1850
import WideShard1900
import WideShard1950

public section
namespace FloquetCertGroup.G1800
open FloquetBridge FloquetV45 FloquetConcreteLedger
noncomputable section
set_option maxHeartbeats 20000000

def certs (b : ℕ) (hl : 36 ≤ b) (hu : b < 40) :
    ∀ i < 50, StepCertificate (steps b i).X (frames b i).C (steps b i).E (steps b i).U nominalTime := by
  interval_cases b
  · exact FloquetWideShard.B1800.certs
  · exact FloquetWideShard.B1850.certs
  · exact FloquetWideShard.B1900.certs
  · exact FloquetWideShard.B1950.certs

#print axioms FloquetCertGroup.G1800.certs
end
end FloquetCertGroup.G1800
end
