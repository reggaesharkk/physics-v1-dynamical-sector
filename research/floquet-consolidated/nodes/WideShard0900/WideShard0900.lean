module
public import CenterBlock0900
import WideChunk0900
import WideChunk0904
import WideChunk0908
import WideChunk0912
import WideChunk0916
import WideChunk0920
import WideChunk0924
import WideChunk0928
import WideChunk0932
import WideChunk0936
import WideChunk0940
import WideChunk0944
import WideChunk0948

public section
namespace FloquetWideShard.B0900
open FloquetBridge FloquetV45 FloquetReturnData.Block0900
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C0900.certificate_0900
  · exact FloquetConcreteChunk.C0900.certificate_0901
  · exact FloquetConcreteChunk.C0900.certificate_0902
  · exact FloquetConcreteChunk.C0900.certificate_0903
  · exact FloquetConcreteChunk.C0904.certificate_0904
  · exact FloquetConcreteChunk.C0904.certificate_0905
  · exact FloquetConcreteChunk.C0904.certificate_0906
  · exact FloquetConcreteChunk.C0904.certificate_0907
  · exact FloquetConcreteChunk.C0908.certificate_0908
  · exact FloquetConcreteChunk.C0908.certificate_0909
  · exact FloquetConcreteChunk.C0908.certificate_0910
  · exact FloquetConcreteChunk.C0908.certificate_0911
  · exact FloquetConcreteChunk.C0912.certificate_0912
  · exact FloquetConcreteChunk.C0912.certificate_0913
  · exact FloquetConcreteChunk.C0912.certificate_0914
  · exact FloquetConcreteChunk.C0912.certificate_0915
  · exact FloquetConcreteChunk.C0916.certificate_0916
  · exact FloquetConcreteChunk.C0916.certificate_0917
  · exact FloquetConcreteChunk.C0916.certificate_0918
  · exact FloquetConcreteChunk.C0916.certificate_0919
  · exact FloquetConcreteChunk.C0920.certificate_0920
  · exact FloquetConcreteChunk.C0920.certificate_0921
  · exact FloquetConcreteChunk.C0920.certificate_0922
  · exact FloquetConcreteChunk.C0920.certificate_0923
  · exact FloquetConcreteChunk.C0924.certificate_0924
  · exact FloquetConcreteChunk.C0924.certificate_0925
  · exact FloquetConcreteChunk.C0924.certificate_0926
  · exact FloquetConcreteChunk.C0924.certificate_0927
  · exact FloquetConcreteChunk.C0928.certificate_0928
  · exact FloquetConcreteChunk.C0928.certificate_0929
  · exact FloquetConcreteChunk.C0928.certificate_0930
  · exact FloquetConcreteChunk.C0928.certificate_0931
  · exact FloquetConcreteChunk.C0932.certificate_0932
  · exact FloquetConcreteChunk.C0932.certificate_0933
  · exact FloquetConcreteChunk.C0932.certificate_0934
  · exact FloquetConcreteChunk.C0932.certificate_0935
  · exact FloquetConcreteChunk.C0936.certificate_0936
  · exact FloquetConcreteChunk.C0936.certificate_0937
  · exact FloquetConcreteChunk.C0936.certificate_0938
  · exact FloquetConcreteChunk.C0936.certificate_0939
  · exact FloquetConcreteChunk.C0940.certificate_0940
  · exact FloquetConcreteChunk.C0940.certificate_0941
  · exact FloquetConcreteChunk.C0940.certificate_0942
  · exact FloquetConcreteChunk.C0940.certificate_0943
  · exact FloquetConcreteChunk.C0944.certificate_0944
  · exact FloquetConcreteChunk.C0944.certificate_0945
  · exact FloquetConcreteChunk.C0944.certificate_0946
  · exact FloquetConcreteChunk.C0944.certificate_0947
  · exact FloquetConcreteChunk.C0948.certificate_0948
  · exact FloquetConcreteChunk.C0948.certificate_0949

#print axioms FloquetWideShard.B0900.certs
end
end FloquetWideShard.B0900
end
