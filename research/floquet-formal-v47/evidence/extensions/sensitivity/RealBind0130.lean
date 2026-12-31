import CenterBlock0100
import NeutralSplit0130
import NeutralSplit0131
import NeutralSplit0132
import NeutralSplit0133
import NeutralSplit0134

namespace FloquetConcreteBatch.B0130
open FloquetBridge FloquetV45 FloquetReturnData.Block0100
noncomputable section
set_option maxHeartbeats 20000000

def certificate_0130 : StepCertificate (steps 30).X (frames 30).C
    (steps 30).E (steps 30).U nominalTime := by
  change StepCertificate FloquetV45.Row0130.X FloquetV45.Row0130.center
    FloquetV45.Row0130.expectedEnd FloquetV45.Row0130.expectedU nominalTime
  exact FloquetBound.Row0130.certified_step

def certificate_0131 : StepCertificate (steps 31).X (frames 31).C
    (steps 31).E (steps 31).U nominalTime := by
  change StepCertificate FloquetV45.Row0131.X FloquetV45.Row0131.center
    FloquetV45.Row0131.expectedEnd FloquetV45.Row0131.expectedU nominalTime
  exact FloquetBound.Row0131.certified_step

def certificate_0132 : StepCertificate (steps 32).X (frames 32).C
    (steps 32).E (steps 32).U nominalTime := by
  change StepCertificate FloquetV45.Row0132.X FloquetV45.Row0132.center
    FloquetV45.Row0132.expectedEnd FloquetV45.Row0132.expectedU nominalTime
  exact FloquetBound.Row0132.certified_step

def certificate_0133 : StepCertificate (steps 33).X (frames 33).C
    (steps 33).E (steps 33).U nominalTime := by
  change StepCertificate FloquetV45.Row0133.X FloquetV45.Row0133.center
    FloquetV45.Row0133.expectedEnd FloquetV45.Row0133.expectedU nominalTime
  exact FloquetBound.Row0133.certified_step

def certificate_0134 : StepCertificate (steps 34).X (frames 34).C
    (steps 34).E (steps 34).U nominalTime := by
  change StepCertificate FloquetV45.Row0134.X FloquetV45.Row0134.center
    FloquetV45.Row0134.expectedEnd FloquetV45.Row0134.expectedU nominalTime
  exact FloquetBound.Row0134.certified_step

#print axioms certificate_0130
#print axioms certificate_0131
#print axioms certificate_0132
#print axioms certificate_0133
#print axioms certificate_0134
end
end FloquetConcreteBatch.B0130
