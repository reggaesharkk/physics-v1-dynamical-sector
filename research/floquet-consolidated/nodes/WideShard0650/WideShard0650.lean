module
public import CenterBlock0650
import WideChunk0650
import WideChunk0652
import WideChunk0656
import WideChunk0660
import WideChunk0664
import WideChunk0668
import WideChunk0672
import WideChunk0676
import WideChunk0680
import WideChunk0684
import WideChunk0688
import WideChunk0692
import WideChunk0696

public section
namespace FloquetWideShard.B0650
open FloquetBridge FloquetV45 FloquetReturnData.Block0650
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C0650.certificate_0650
  · exact FloquetConcreteChunk.C0650.certificate_0651
  · exact FloquetConcreteChunk.C0652.certificate_0652
  · exact FloquetConcreteChunk.C0652.certificate_0653
  · exact FloquetConcreteChunk.C0652.certificate_0654
  · exact FloquetConcreteChunk.C0652.certificate_0655
  · exact FloquetConcreteChunk.C0656.certificate_0656
  · exact FloquetConcreteChunk.C0656.certificate_0657
  · exact FloquetConcreteChunk.C0656.certificate_0658
  · exact FloquetConcreteChunk.C0656.certificate_0659
  · exact FloquetConcreteChunk.C0660.certificate_0660
  · exact FloquetConcreteChunk.C0660.certificate_0661
  · exact FloquetConcreteChunk.C0660.certificate_0662
  · exact FloquetConcreteChunk.C0660.certificate_0663
  · exact FloquetConcreteChunk.C0664.certificate_0664
  · exact FloquetConcreteChunk.C0664.certificate_0665
  · exact FloquetConcreteChunk.C0664.certificate_0666
  · exact FloquetConcreteChunk.C0664.certificate_0667
  · exact FloquetConcreteChunk.C0668.certificate_0668
  · exact FloquetConcreteChunk.C0668.certificate_0669
  · exact FloquetConcreteChunk.C0668.certificate_0670
  · exact FloquetConcreteChunk.C0668.certificate_0671
  · exact FloquetConcreteChunk.C0672.certificate_0672
  · exact FloquetConcreteChunk.C0672.certificate_0673
  · exact FloquetConcreteChunk.C0672.certificate_0674
  · exact FloquetConcreteChunk.C0672.certificate_0675
  · exact FloquetConcreteChunk.C0676.certificate_0676
  · exact FloquetConcreteChunk.C0676.certificate_0677
  · exact FloquetConcreteChunk.C0676.certificate_0678
  · exact FloquetConcreteChunk.C0676.certificate_0679
  · exact FloquetConcreteChunk.C0680.certificate_0680
  · exact FloquetConcreteChunk.C0680.certificate_0681
  · exact FloquetConcreteChunk.C0680.certificate_0682
  · exact FloquetConcreteChunk.C0680.certificate_0683
  · exact FloquetConcreteChunk.C0684.certificate_0684
  · exact FloquetConcreteChunk.C0684.certificate_0685
  · exact FloquetConcreteChunk.C0684.certificate_0686
  · exact FloquetConcreteChunk.C0684.certificate_0687
  · exact FloquetConcreteChunk.C0688.certificate_0688
  · exact FloquetConcreteChunk.C0688.certificate_0689
  · exact FloquetConcreteChunk.C0688.certificate_0690
  · exact FloquetConcreteChunk.C0688.certificate_0691
  · exact FloquetConcreteChunk.C0692.certificate_0692
  · exact FloquetConcreteChunk.C0692.certificate_0693
  · exact FloquetConcreteChunk.C0692.certificate_0694
  · exact FloquetConcreteChunk.C0692.certificate_0695
  · exact FloquetConcreteChunk.C0696.certificate_0696
  · exact FloquetConcreteChunk.C0696.certificate_0697
  · exact FloquetConcreteChunk.C0696.certificate_0698
  · exact FloquetConcreteChunk.C0696.certificate_0699

#print axioms FloquetWideShard.B0650.certs
end
end FloquetWideShard.B0650
end
