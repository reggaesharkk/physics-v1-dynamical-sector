module
public import CenterBlock1150
import WideChunk1150
import WideChunk1152
import WideChunk1156
import WideChunk1160
import WideChunk1164
import WideChunk1168
import WideChunk1172
import WideChunk1176
import WideChunk1180
import WideChunk1184
import WideChunk1188
import WideChunk1192
import WideChunk1196

public section
namespace FloquetWideShard.B1150
open FloquetBridge FloquetV45 FloquetReturnData.Block1150
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C1150.certificate_1150
  · exact FloquetConcreteChunk.C1150.certificate_1151
  · exact FloquetConcreteChunk.C1152.certificate_1152
  · exact FloquetConcreteChunk.C1152.certificate_1153
  · exact FloquetConcreteChunk.C1152.certificate_1154
  · exact FloquetConcreteChunk.C1152.certificate_1155
  · exact FloquetConcreteChunk.C1156.certificate_1156
  · exact FloquetConcreteChunk.C1156.certificate_1157
  · exact FloquetConcreteChunk.C1156.certificate_1158
  · exact FloquetConcreteChunk.C1156.certificate_1159
  · exact FloquetConcreteChunk.C1160.certificate_1160
  · exact FloquetConcreteChunk.C1160.certificate_1161
  · exact FloquetConcreteChunk.C1160.certificate_1162
  · exact FloquetConcreteChunk.C1160.certificate_1163
  · exact FloquetConcreteChunk.C1164.certificate_1164
  · exact FloquetConcreteChunk.C1164.certificate_1165
  · exact FloquetConcreteChunk.C1164.certificate_1166
  · exact FloquetConcreteChunk.C1164.certificate_1167
  · exact FloquetConcreteChunk.C1168.certificate_1168
  · exact FloquetConcreteChunk.C1168.certificate_1169
  · exact FloquetConcreteChunk.C1168.certificate_1170
  · exact FloquetConcreteChunk.C1168.certificate_1171
  · exact FloquetConcreteChunk.C1172.certificate_1172
  · exact FloquetConcreteChunk.C1172.certificate_1173
  · exact FloquetConcreteChunk.C1172.certificate_1174
  · exact FloquetConcreteChunk.C1172.certificate_1175
  · exact FloquetConcreteChunk.C1176.certificate_1176
  · exact FloquetConcreteChunk.C1176.certificate_1177
  · exact FloquetConcreteChunk.C1176.certificate_1178
  · exact FloquetConcreteChunk.C1176.certificate_1179
  · exact FloquetConcreteChunk.C1180.certificate_1180
  · exact FloquetConcreteChunk.C1180.certificate_1181
  · exact FloquetConcreteChunk.C1180.certificate_1182
  · exact FloquetConcreteChunk.C1180.certificate_1183
  · exact FloquetConcreteChunk.C1184.certificate_1184
  · exact FloquetConcreteChunk.C1184.certificate_1185
  · exact FloquetConcreteChunk.C1184.certificate_1186
  · exact FloquetConcreteChunk.C1184.certificate_1187
  · exact FloquetConcreteChunk.C1188.certificate_1188
  · exact FloquetConcreteChunk.C1188.certificate_1189
  · exact FloquetConcreteChunk.C1188.certificate_1190
  · exact FloquetConcreteChunk.C1188.certificate_1191
  · exact FloquetConcreteChunk.C1192.certificate_1192
  · exact FloquetConcreteChunk.C1192.certificate_1193
  · exact FloquetConcreteChunk.C1192.certificate_1194
  · exact FloquetConcreteChunk.C1192.certificate_1195
  · exact FloquetConcreteChunk.C1196.certificate_1196
  · exact FloquetConcreteChunk.C1196.certificate_1197
  · exact FloquetConcreteChunk.C1196.certificate_1198
  · exact FloquetConcreteChunk.C1196.certificate_1199

#print axioms FloquetWideShard.B1150.certs
end
end FloquetWideShard.B1150
end
