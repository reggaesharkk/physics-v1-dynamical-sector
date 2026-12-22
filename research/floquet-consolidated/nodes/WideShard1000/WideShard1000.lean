module
public import CenterBlock1000
import WideChunk1000
import WideChunk1004
import WideChunk1008
import WideChunk1012
import WideChunk1016
import WideChunk1020
import WideChunk1024
import WideChunk1028
import WideChunk1032
import WideChunk1036
import WideChunk1040
import WideChunk1044
import WideChunk1048

public section
namespace FloquetWideShard.B1000
open FloquetBridge FloquetV45 FloquetReturnData.Block1000
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C1000.certificate_1000
  · exact FloquetConcreteChunk.C1000.certificate_1001
  · exact FloquetConcreteChunk.C1000.certificate_1002
  · exact FloquetConcreteChunk.C1000.certificate_1003
  · exact FloquetConcreteChunk.C1004.certificate_1004
  · exact FloquetConcreteChunk.C1004.certificate_1005
  · exact FloquetConcreteChunk.C1004.certificate_1006
  · exact FloquetConcreteChunk.C1004.certificate_1007
  · exact FloquetConcreteChunk.C1008.certificate_1008
  · exact FloquetConcreteChunk.C1008.certificate_1009
  · exact FloquetConcreteChunk.C1008.certificate_1010
  · exact FloquetConcreteChunk.C1008.certificate_1011
  · exact FloquetConcreteChunk.C1012.certificate_1012
  · exact FloquetConcreteChunk.C1012.certificate_1013
  · exact FloquetConcreteChunk.C1012.certificate_1014
  · exact FloquetConcreteChunk.C1012.certificate_1015
  · exact FloquetConcreteChunk.C1016.certificate_1016
  · exact FloquetConcreteChunk.C1016.certificate_1017
  · exact FloquetConcreteChunk.C1016.certificate_1018
  · exact FloquetConcreteChunk.C1016.certificate_1019
  · exact FloquetConcreteChunk.C1020.certificate_1020
  · exact FloquetConcreteChunk.C1020.certificate_1021
  · exact FloquetConcreteChunk.C1020.certificate_1022
  · exact FloquetConcreteChunk.C1020.certificate_1023
  · exact FloquetConcreteChunk.C1024.certificate_1024
  · exact FloquetConcreteChunk.C1024.certificate_1025
  · exact FloquetConcreteChunk.C1024.certificate_1026
  · exact FloquetConcreteChunk.C1024.certificate_1027
  · exact FloquetConcreteChunk.C1028.certificate_1028
  · exact FloquetConcreteChunk.C1028.certificate_1029
  · exact FloquetConcreteChunk.C1028.certificate_1030
  · exact FloquetConcreteChunk.C1028.certificate_1031
  · exact FloquetConcreteChunk.C1032.certificate_1032
  · exact FloquetConcreteChunk.C1032.certificate_1033
  · exact FloquetConcreteChunk.C1032.certificate_1034
  · exact FloquetConcreteChunk.C1032.certificate_1035
  · exact FloquetConcreteChunk.C1036.certificate_1036
  · exact FloquetConcreteChunk.C1036.certificate_1037
  · exact FloquetConcreteChunk.C1036.certificate_1038
  · exact FloquetConcreteChunk.C1036.certificate_1039
  · exact FloquetConcreteChunk.C1040.certificate_1040
  · exact FloquetConcreteChunk.C1040.certificate_1041
  · exact FloquetConcreteChunk.C1040.certificate_1042
  · exact FloquetConcreteChunk.C1040.certificate_1043
  · exact FloquetConcreteChunk.C1044.certificate_1044
  · exact FloquetConcreteChunk.C1044.certificate_1045
  · exact FloquetConcreteChunk.C1044.certificate_1046
  · exact FloquetConcreteChunk.C1044.certificate_1047
  · exact FloquetConcreteChunk.C1048.certificate_1048
  · exact FloquetConcreteChunk.C1048.certificate_1049

#print axioms FloquetWideShard.B1000.certs
end
end FloquetWideShard.B1000
end
