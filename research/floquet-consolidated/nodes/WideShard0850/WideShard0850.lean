module
public import CenterBlock0850
import WideChunk0850
import WideChunk0852
import WideChunk0856
import WideChunk0860
import WideChunk0864
import WideChunk0868
import WideChunk0872
import WideChunk0876
import WideChunk0880
import WideChunk0884
import WideChunk0888
import WideChunk0892
import WideChunk0896

public section
namespace FloquetWideShard.B0850
open FloquetBridge FloquetV45 FloquetReturnData.Block0850
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C0850.certificate_0850
  · exact FloquetConcreteChunk.C0850.certificate_0851
  · exact FloquetConcreteChunk.C0852.certificate_0852
  · exact FloquetConcreteChunk.C0852.certificate_0853
  · exact FloquetConcreteChunk.C0852.certificate_0854
  · exact FloquetConcreteChunk.C0852.certificate_0855
  · exact FloquetConcreteChunk.C0856.certificate_0856
  · exact FloquetConcreteChunk.C0856.certificate_0857
  · exact FloquetConcreteChunk.C0856.certificate_0858
  · exact FloquetConcreteChunk.C0856.certificate_0859
  · exact FloquetConcreteChunk.C0860.certificate_0860
  · exact FloquetConcreteChunk.C0860.certificate_0861
  · exact FloquetConcreteChunk.C0860.certificate_0862
  · exact FloquetConcreteChunk.C0860.certificate_0863
  · exact FloquetConcreteChunk.C0864.certificate_0864
  · exact FloquetConcreteChunk.C0864.certificate_0865
  · exact FloquetConcreteChunk.C0864.certificate_0866
  · exact FloquetConcreteChunk.C0864.certificate_0867
  · exact FloquetConcreteChunk.C0868.certificate_0868
  · exact FloquetConcreteChunk.C0868.certificate_0869
  · exact FloquetConcreteChunk.C0868.certificate_0870
  · exact FloquetConcreteChunk.C0868.certificate_0871
  · exact FloquetConcreteChunk.C0872.certificate_0872
  · exact FloquetConcreteChunk.C0872.certificate_0873
  · exact FloquetConcreteChunk.C0872.certificate_0874
  · exact FloquetConcreteChunk.C0872.certificate_0875
  · exact FloquetConcreteChunk.C0876.certificate_0876
  · exact FloquetConcreteChunk.C0876.certificate_0877
  · exact FloquetConcreteChunk.C0876.certificate_0878
  · exact FloquetConcreteChunk.C0876.certificate_0879
  · exact FloquetConcreteChunk.C0880.certificate_0880
  · exact FloquetConcreteChunk.C0880.certificate_0881
  · exact FloquetConcreteChunk.C0880.certificate_0882
  · exact FloquetConcreteChunk.C0880.certificate_0883
  · exact FloquetConcreteChunk.C0884.certificate_0884
  · exact FloquetConcreteChunk.C0884.certificate_0885
  · exact FloquetConcreteChunk.C0884.certificate_0886
  · exact FloquetConcreteChunk.C0884.certificate_0887
  · exact FloquetConcreteChunk.C0888.certificate_0888
  · exact FloquetConcreteChunk.C0888.certificate_0889
  · exact FloquetConcreteChunk.C0888.certificate_0890
  · exact FloquetConcreteChunk.C0888.certificate_0891
  · exact FloquetConcreteChunk.C0892.certificate_0892
  · exact FloquetConcreteChunk.C0892.certificate_0893
  · exact FloquetConcreteChunk.C0892.certificate_0894
  · exact FloquetConcreteChunk.C0892.certificate_0895
  · exact FloquetConcreteChunk.C0896.certificate_0896
  · exact FloquetConcreteChunk.C0896.certificate_0897
  · exact FloquetConcreteChunk.C0896.certificate_0898
  · exact FloquetConcreteChunk.C0896.certificate_0899

#print axioms FloquetWideShard.B0850.certs
end
end FloquetWideShard.B0850
end
