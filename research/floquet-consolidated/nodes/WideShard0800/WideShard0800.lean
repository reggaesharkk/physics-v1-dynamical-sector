module
public import CenterBlock0800
import WideChunk0800
import WideChunk0804
import WideChunk0808
import WideChunk0812
import WideChunk0816
import WideChunk0820
import WideChunk0824
import WideChunk0828
import WideChunk0832
import WideChunk0836
import WideChunk0840
import WideChunk0844
import WideChunk0848

public section
namespace FloquetWideShard.B0800
open FloquetBridge FloquetV45 FloquetReturnData.Block0800
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C0800.certificate_0800
  · exact FloquetConcreteChunk.C0800.certificate_0801
  · exact FloquetConcreteChunk.C0800.certificate_0802
  · exact FloquetConcreteChunk.C0800.certificate_0803
  · exact FloquetConcreteChunk.C0804.certificate_0804
  · exact FloquetConcreteChunk.C0804.certificate_0805
  · exact FloquetConcreteChunk.C0804.certificate_0806
  · exact FloquetConcreteChunk.C0804.certificate_0807
  · exact FloquetConcreteChunk.C0808.certificate_0808
  · exact FloquetConcreteChunk.C0808.certificate_0809
  · exact FloquetConcreteChunk.C0808.certificate_0810
  · exact FloquetConcreteChunk.C0808.certificate_0811
  · exact FloquetConcreteChunk.C0812.certificate_0812
  · exact FloquetConcreteChunk.C0812.certificate_0813
  · exact FloquetConcreteChunk.C0812.certificate_0814
  · exact FloquetConcreteChunk.C0812.certificate_0815
  · exact FloquetConcreteChunk.C0816.certificate_0816
  · exact FloquetConcreteChunk.C0816.certificate_0817
  · exact FloquetConcreteChunk.C0816.certificate_0818
  · exact FloquetConcreteChunk.C0816.certificate_0819
  · exact FloquetConcreteChunk.C0820.certificate_0820
  · exact FloquetConcreteChunk.C0820.certificate_0821
  · exact FloquetConcreteChunk.C0820.certificate_0822
  · exact FloquetConcreteChunk.C0820.certificate_0823
  · exact FloquetConcreteChunk.C0824.certificate_0824
  · exact FloquetConcreteChunk.C0824.certificate_0825
  · exact FloquetConcreteChunk.C0824.certificate_0826
  · exact FloquetConcreteChunk.C0824.certificate_0827
  · exact FloquetConcreteChunk.C0828.certificate_0828
  · exact FloquetConcreteChunk.C0828.certificate_0829
  · exact FloquetConcreteChunk.C0828.certificate_0830
  · exact FloquetConcreteChunk.C0828.certificate_0831
  · exact FloquetConcreteChunk.C0832.certificate_0832
  · exact FloquetConcreteChunk.C0832.certificate_0833
  · exact FloquetConcreteChunk.C0832.certificate_0834
  · exact FloquetConcreteChunk.C0832.certificate_0835
  · exact FloquetConcreteChunk.C0836.certificate_0836
  · exact FloquetConcreteChunk.C0836.certificate_0837
  · exact FloquetConcreteChunk.C0836.certificate_0838
  · exact FloquetConcreteChunk.C0836.certificate_0839
  · exact FloquetConcreteChunk.C0840.certificate_0840
  · exact FloquetConcreteChunk.C0840.certificate_0841
  · exact FloquetConcreteChunk.C0840.certificate_0842
  · exact FloquetConcreteChunk.C0840.certificate_0843
  · exact FloquetConcreteChunk.C0844.certificate_0844
  · exact FloquetConcreteChunk.C0844.certificate_0845
  · exact FloquetConcreteChunk.C0844.certificate_0846
  · exact FloquetConcreteChunk.C0844.certificate_0847
  · exact FloquetConcreteChunk.C0848.certificate_0848
  · exact FloquetConcreteChunk.C0848.certificate_0849

#print axioms FloquetWideShard.B0800.certs
end
end FloquetWideShard.B0800
end
