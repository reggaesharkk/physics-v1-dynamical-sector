module
public import CenterBlock0600
import WideChunk0600
import WideChunk0604
import WideChunk0608
import WideChunk0612
import WideChunk0616
import WideChunk0620
import WideChunk0624
import WideChunk0628
import WideChunk0632
import WideChunk0636
import WideChunk0640
import WideChunk0644
import WideChunk0648

public section
namespace FloquetWideShard.B0600
open FloquetBridge FloquetV45 FloquetReturnData.Block0600
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C0600.certificate_0600
  · exact FloquetConcreteChunk.C0600.certificate_0601
  · exact FloquetConcreteChunk.C0600.certificate_0602
  · exact FloquetConcreteChunk.C0600.certificate_0603
  · exact FloquetConcreteChunk.C0604.certificate_0604
  · exact FloquetConcreteChunk.C0604.certificate_0605
  · exact FloquetConcreteChunk.C0604.certificate_0606
  · exact FloquetConcreteChunk.C0604.certificate_0607
  · exact FloquetConcreteChunk.C0608.certificate_0608
  · exact FloquetConcreteChunk.C0608.certificate_0609
  · exact FloquetConcreteChunk.C0608.certificate_0610
  · exact FloquetConcreteChunk.C0608.certificate_0611
  · exact FloquetConcreteChunk.C0612.certificate_0612
  · exact FloquetConcreteChunk.C0612.certificate_0613
  · exact FloquetConcreteChunk.C0612.certificate_0614
  · exact FloquetConcreteChunk.C0612.certificate_0615
  · exact FloquetConcreteChunk.C0616.certificate_0616
  · exact FloquetConcreteChunk.C0616.certificate_0617
  · exact FloquetConcreteChunk.C0616.certificate_0618
  · exact FloquetConcreteChunk.C0616.certificate_0619
  · exact FloquetConcreteChunk.C0620.certificate_0620
  · exact FloquetConcreteChunk.C0620.certificate_0621
  · exact FloquetConcreteChunk.C0620.certificate_0622
  · exact FloquetConcreteChunk.C0620.certificate_0623
  · exact FloquetConcreteChunk.C0624.certificate_0624
  · exact FloquetConcreteChunk.C0624.certificate_0625
  · exact FloquetConcreteChunk.C0624.certificate_0626
  · exact FloquetConcreteChunk.C0624.certificate_0627
  · exact FloquetConcreteChunk.C0628.certificate_0628
  · exact FloquetConcreteChunk.C0628.certificate_0629
  · exact FloquetConcreteChunk.C0628.certificate_0630
  · exact FloquetConcreteChunk.C0628.certificate_0631
  · exact FloquetConcreteChunk.C0632.certificate_0632
  · exact FloquetConcreteChunk.C0632.certificate_0633
  · exact FloquetConcreteChunk.C0632.certificate_0634
  · exact FloquetConcreteChunk.C0632.certificate_0635
  · exact FloquetConcreteChunk.C0636.certificate_0636
  · exact FloquetConcreteChunk.C0636.certificate_0637
  · exact FloquetConcreteChunk.C0636.certificate_0638
  · exact FloquetConcreteChunk.C0636.certificate_0639
  · exact FloquetConcreteChunk.C0640.certificate_0640
  · exact FloquetConcreteChunk.C0640.certificate_0641
  · exact FloquetConcreteChunk.C0640.certificate_0642
  · exact FloquetConcreteChunk.C0640.certificate_0643
  · exact FloquetConcreteChunk.C0644.certificate_0644
  · exact FloquetConcreteChunk.C0644.certificate_0645
  · exact FloquetConcreteChunk.C0644.certificate_0646
  · exact FloquetConcreteChunk.C0644.certificate_0647
  · exact FloquetConcreteChunk.C0648.certificate_0648
  · exact FloquetConcreteChunk.C0648.certificate_0649

#print axioms FloquetWideShard.B0600.certs
end
end FloquetWideShard.B0600
end
