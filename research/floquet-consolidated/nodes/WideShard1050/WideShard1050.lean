module
public import CenterBlock1050
import WideChunk1050
import WideChunk1052
import WideChunk1056
import WideChunk1060
import WideChunk1064
import WideChunk1068
import WideChunk1072
import WideChunk1076
import WideChunk1080
import WideChunk1084
import WideChunk1088
import WideChunk1092
import WideChunk1096

public section
namespace FloquetWideShard.B1050
open FloquetBridge FloquetV45 FloquetReturnData.Block1050
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C1050.certificate_1050
  · exact FloquetConcreteChunk.C1050.certificate_1051
  · exact FloquetConcreteChunk.C1052.certificate_1052
  · exact FloquetConcreteChunk.C1052.certificate_1053
  · exact FloquetConcreteChunk.C1052.certificate_1054
  · exact FloquetConcreteChunk.C1052.certificate_1055
  · exact FloquetConcreteChunk.C1056.certificate_1056
  · exact FloquetConcreteChunk.C1056.certificate_1057
  · exact FloquetConcreteChunk.C1056.certificate_1058
  · exact FloquetConcreteChunk.C1056.certificate_1059
  · exact FloquetConcreteChunk.C1060.certificate_1060
  · exact FloquetConcreteChunk.C1060.certificate_1061
  · exact FloquetConcreteChunk.C1060.certificate_1062
  · exact FloquetConcreteChunk.C1060.certificate_1063
  · exact FloquetConcreteChunk.C1064.certificate_1064
  · exact FloquetConcreteChunk.C1064.certificate_1065
  · exact FloquetConcreteChunk.C1064.certificate_1066
  · exact FloquetConcreteChunk.C1064.certificate_1067
  · exact FloquetConcreteChunk.C1068.certificate_1068
  · exact FloquetConcreteChunk.C1068.certificate_1069
  · exact FloquetConcreteChunk.C1068.certificate_1070
  · exact FloquetConcreteChunk.C1068.certificate_1071
  · exact FloquetConcreteChunk.C1072.certificate_1072
  · exact FloquetConcreteChunk.C1072.certificate_1073
  · exact FloquetConcreteChunk.C1072.certificate_1074
  · exact FloquetConcreteChunk.C1072.certificate_1075
  · exact FloquetConcreteChunk.C1076.certificate_1076
  · exact FloquetConcreteChunk.C1076.certificate_1077
  · exact FloquetConcreteChunk.C1076.certificate_1078
  · exact FloquetConcreteChunk.C1076.certificate_1079
  · exact FloquetConcreteChunk.C1080.certificate_1080
  · exact FloquetConcreteChunk.C1080.certificate_1081
  · exact FloquetConcreteChunk.C1080.certificate_1082
  · exact FloquetConcreteChunk.C1080.certificate_1083
  · exact FloquetConcreteChunk.C1084.certificate_1084
  · exact FloquetConcreteChunk.C1084.certificate_1085
  · exact FloquetConcreteChunk.C1084.certificate_1086
  · exact FloquetConcreteChunk.C1084.certificate_1087
  · exact FloquetConcreteChunk.C1088.certificate_1088
  · exact FloquetConcreteChunk.C1088.certificate_1089
  · exact FloquetConcreteChunk.C1088.certificate_1090
  · exact FloquetConcreteChunk.C1088.certificate_1091
  · exact FloquetConcreteChunk.C1092.certificate_1092
  · exact FloquetConcreteChunk.C1092.certificate_1093
  · exact FloquetConcreteChunk.C1092.certificate_1094
  · exact FloquetConcreteChunk.C1092.certificate_1095
  · exact FloquetConcreteChunk.C1096.certificate_1096
  · exact FloquetConcreteChunk.C1096.certificate_1097
  · exact FloquetConcreteChunk.C1096.certificate_1098
  · exact FloquetConcreteChunk.C1096.certificate_1099

#print axioms FloquetWideShard.B1050.certs
end
end FloquetWideShard.B1050
end
