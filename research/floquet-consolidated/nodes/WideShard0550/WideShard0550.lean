module
public import CenterBlock0550
import WideChunk0550
import WideChunk0552
import WideChunk0556
import WideChunk0560
import WideChunk0564
import WideChunk0568
import WideChunk0572
import WideChunk0576
import WideChunk0580
import WideChunk0584
import WideChunk0588
import WideChunk0592
import WideChunk0596

public section
namespace FloquetWideShard.B0550
open FloquetBridge FloquetV45 FloquetReturnData.Block0550
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C0550.certificate_0550
  · exact FloquetConcreteChunk.C0550.certificate_0551
  · exact FloquetConcreteChunk.C0552.certificate_0552
  · exact FloquetConcreteChunk.C0552.certificate_0553
  · exact FloquetConcreteChunk.C0552.certificate_0554
  · exact FloquetConcreteChunk.C0552.certificate_0555
  · exact FloquetConcreteChunk.C0556.certificate_0556
  · exact FloquetConcreteChunk.C0556.certificate_0557
  · exact FloquetConcreteChunk.C0556.certificate_0558
  · exact FloquetConcreteChunk.C0556.certificate_0559
  · exact FloquetConcreteChunk.C0560.certificate_0560
  · exact FloquetConcreteChunk.C0560.certificate_0561
  · exact FloquetConcreteChunk.C0560.certificate_0562
  · exact FloquetConcreteChunk.C0560.certificate_0563
  · exact FloquetConcreteChunk.C0564.certificate_0564
  · exact FloquetConcreteChunk.C0564.certificate_0565
  · exact FloquetConcreteChunk.C0564.certificate_0566
  · exact FloquetConcreteChunk.C0564.certificate_0567
  · exact FloquetConcreteChunk.C0568.certificate_0568
  · exact FloquetConcreteChunk.C0568.certificate_0569
  · exact FloquetConcreteChunk.C0568.certificate_0570
  · exact FloquetConcreteChunk.C0568.certificate_0571
  · exact FloquetConcreteChunk.C0572.certificate_0572
  · exact FloquetConcreteChunk.C0572.certificate_0573
  · exact FloquetConcreteChunk.C0572.certificate_0574
  · exact FloquetConcreteChunk.C0572.certificate_0575
  · exact FloquetConcreteChunk.C0576.certificate_0576
  · exact FloquetConcreteChunk.C0576.certificate_0577
  · exact FloquetConcreteChunk.C0576.certificate_0578
  · exact FloquetConcreteChunk.C0576.certificate_0579
  · exact FloquetConcreteChunk.C0580.certificate_0580
  · exact FloquetConcreteChunk.C0580.certificate_0581
  · exact FloquetConcreteChunk.C0580.certificate_0582
  · exact FloquetConcreteChunk.C0580.certificate_0583
  · exact FloquetConcreteChunk.C0584.certificate_0584
  · exact FloquetConcreteChunk.C0584.certificate_0585
  · exact FloquetConcreteChunk.C0584.certificate_0586
  · exact FloquetConcreteChunk.C0584.certificate_0587
  · exact FloquetConcreteChunk.C0588.certificate_0588
  · exact FloquetConcreteChunk.C0588.certificate_0589
  · exact FloquetConcreteChunk.C0588.certificate_0590
  · exact FloquetConcreteChunk.C0588.certificate_0591
  · exact FloquetConcreteChunk.C0592.certificate_0592
  · exact FloquetConcreteChunk.C0592.certificate_0593
  · exact FloquetConcreteChunk.C0592.certificate_0594
  · exact FloquetConcreteChunk.C0592.certificate_0595
  · exact FloquetConcreteChunk.C0596.certificate_0596
  · exact FloquetConcreteChunk.C0596.certificate_0597
  · exact FloquetConcreteChunk.C0596.certificate_0598
  · exact FloquetConcreteChunk.C0596.certificate_0599

#print axioms FloquetWideShard.B0550.certs
end
end FloquetWideShard.B0550
end
