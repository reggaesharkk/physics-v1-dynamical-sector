module
public import CenterBlock0750
import WideChunk0750
import WideChunk0752
import WideChunk0756
import WideChunk0760
import WideChunk0764
import WideChunk0768
import WideChunk0772
import WideChunk0776
import WideChunk0780
import WideChunk0784
import WideChunk0788
import WideChunk0792
import WideChunk0796

public section
namespace FloquetWideShard.B0750
open FloquetBridge FloquetV45 FloquetReturnData.Block0750
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C0750.certificate_0750
  · exact FloquetConcreteChunk.C0750.certificate_0751
  · exact FloquetConcreteChunk.C0752.certificate_0752
  · exact FloquetConcreteChunk.C0752.certificate_0753
  · exact FloquetConcreteChunk.C0752.certificate_0754
  · exact FloquetConcreteChunk.C0752.certificate_0755
  · exact FloquetConcreteChunk.C0756.certificate_0756
  · exact FloquetConcreteChunk.C0756.certificate_0757
  · exact FloquetConcreteChunk.C0756.certificate_0758
  · exact FloquetConcreteChunk.C0756.certificate_0759
  · exact FloquetConcreteChunk.C0760.certificate_0760
  · exact FloquetConcreteChunk.C0760.certificate_0761
  · exact FloquetConcreteChunk.C0760.certificate_0762
  · exact FloquetConcreteChunk.C0760.certificate_0763
  · exact FloquetConcreteChunk.C0764.certificate_0764
  · exact FloquetConcreteChunk.C0764.certificate_0765
  · exact FloquetConcreteChunk.C0764.certificate_0766
  · exact FloquetConcreteChunk.C0764.certificate_0767
  · exact FloquetConcreteChunk.C0768.certificate_0768
  · exact FloquetConcreteChunk.C0768.certificate_0769
  · exact FloquetConcreteChunk.C0768.certificate_0770
  · exact FloquetConcreteChunk.C0768.certificate_0771
  · exact FloquetConcreteChunk.C0772.certificate_0772
  · exact FloquetConcreteChunk.C0772.certificate_0773
  · exact FloquetConcreteChunk.C0772.certificate_0774
  · exact FloquetConcreteChunk.C0772.certificate_0775
  · exact FloquetConcreteChunk.C0776.certificate_0776
  · exact FloquetConcreteChunk.C0776.certificate_0777
  · exact FloquetConcreteChunk.C0776.certificate_0778
  · exact FloquetConcreteChunk.C0776.certificate_0779
  · exact FloquetConcreteChunk.C0780.certificate_0780
  · exact FloquetConcreteChunk.C0780.certificate_0781
  · exact FloquetConcreteChunk.C0780.certificate_0782
  · exact FloquetConcreteChunk.C0780.certificate_0783
  · exact FloquetConcreteChunk.C0784.certificate_0784
  · exact FloquetConcreteChunk.C0784.certificate_0785
  · exact FloquetConcreteChunk.C0784.certificate_0786
  · exact FloquetConcreteChunk.C0784.certificate_0787
  · exact FloquetConcreteChunk.C0788.certificate_0788
  · exact FloquetConcreteChunk.C0788.certificate_0789
  · exact FloquetConcreteChunk.C0788.certificate_0790
  · exact FloquetConcreteChunk.C0788.certificate_0791
  · exact FloquetConcreteChunk.C0792.certificate_0792
  · exact FloquetConcreteChunk.C0792.certificate_0793
  · exact FloquetConcreteChunk.C0792.certificate_0794
  · exact FloquetConcreteChunk.C0792.certificate_0795
  · exact FloquetConcreteChunk.C0796.certificate_0796
  · exact FloquetConcreteChunk.C0796.certificate_0797
  · exact FloquetConcreteChunk.C0796.certificate_0798
  · exact FloquetConcreteChunk.C0796.certificate_0799

#print axioms FloquetWideShard.B0750.certs
end
end FloquetWideShard.B0750
end
