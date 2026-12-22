module
public import CenterBlock1100
import WideChunk1100
import WideChunk1104
import WideChunk1108
import WideChunk1112
import WideChunk1116
import WideChunk1120
import WideChunk1124
import WideChunk1128
import WideChunk1132
import WideChunk1136
import WideChunk1140
import WideChunk1144
import WideChunk1148

public section
namespace FloquetWideShard.B1100
open FloquetBridge FloquetV45 FloquetReturnData.Block1100
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C1100.certificate_1100
  · exact FloquetConcreteChunk.C1100.certificate_1101
  · exact FloquetConcreteChunk.C1100.certificate_1102
  · exact FloquetConcreteChunk.C1100.certificate_1103
  · exact FloquetConcreteChunk.C1104.certificate_1104
  · exact FloquetConcreteChunk.C1104.certificate_1105
  · exact FloquetConcreteChunk.C1104.certificate_1106
  · exact FloquetConcreteChunk.C1104.certificate_1107
  · exact FloquetConcreteChunk.C1108.certificate_1108
  · exact FloquetConcreteChunk.C1108.certificate_1109
  · exact FloquetConcreteChunk.C1108.certificate_1110
  · exact FloquetConcreteChunk.C1108.certificate_1111
  · exact FloquetConcreteChunk.C1112.certificate_1112
  · exact FloquetConcreteChunk.C1112.certificate_1113
  · exact FloquetConcreteChunk.C1112.certificate_1114
  · exact FloquetConcreteChunk.C1112.certificate_1115
  · exact FloquetConcreteChunk.C1116.certificate_1116
  · exact FloquetConcreteChunk.C1116.certificate_1117
  · exact FloquetConcreteChunk.C1116.certificate_1118
  · exact FloquetConcreteChunk.C1116.certificate_1119
  · exact FloquetConcreteChunk.C1120.certificate_1120
  · exact FloquetConcreteChunk.C1120.certificate_1121
  · exact FloquetConcreteChunk.C1120.certificate_1122
  · exact FloquetConcreteChunk.C1120.certificate_1123
  · exact FloquetConcreteChunk.C1124.certificate_1124
  · exact FloquetConcreteChunk.C1124.certificate_1125
  · exact FloquetConcreteChunk.C1124.certificate_1126
  · exact FloquetConcreteChunk.C1124.certificate_1127
  · exact FloquetConcreteChunk.C1128.certificate_1128
  · exact FloquetConcreteChunk.C1128.certificate_1129
  · exact FloquetConcreteChunk.C1128.certificate_1130
  · exact FloquetConcreteChunk.C1128.certificate_1131
  · exact FloquetConcreteChunk.C1132.certificate_1132
  · exact FloquetConcreteChunk.C1132.certificate_1133
  · exact FloquetConcreteChunk.C1132.certificate_1134
  · exact FloquetConcreteChunk.C1132.certificate_1135
  · exact FloquetConcreteChunk.C1136.certificate_1136
  · exact FloquetConcreteChunk.C1136.certificate_1137
  · exact FloquetConcreteChunk.C1136.certificate_1138
  · exact FloquetConcreteChunk.C1136.certificate_1139
  · exact FloquetConcreteChunk.C1140.certificate_1140
  · exact FloquetConcreteChunk.C1140.certificate_1141
  · exact FloquetConcreteChunk.C1140.certificate_1142
  · exact FloquetConcreteChunk.C1140.certificate_1143
  · exact FloquetConcreteChunk.C1144.certificate_1144
  · exact FloquetConcreteChunk.C1144.certificate_1145
  · exact FloquetConcreteChunk.C1144.certificate_1146
  · exact FloquetConcreteChunk.C1144.certificate_1147
  · exact FloquetConcreteChunk.C1148.certificate_1148
  · exact FloquetConcreteChunk.C1148.certificate_1149

#print axioms FloquetWideShard.B1100.certs
end
end FloquetWideShard.B1100
end
