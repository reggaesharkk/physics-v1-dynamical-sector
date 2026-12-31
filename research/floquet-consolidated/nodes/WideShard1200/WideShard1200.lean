module
public import CenterBlock1200
import WideChunk1200
import WideChunk1204
import WideChunk1208
import WideChunk1212
import WideChunk1216
import WideChunk1220
import WideChunk1224
import WideChunk1228
import WideChunk1232
import WideChunk1236
import WideChunk1240
import WideChunk1244
import WideChunk1248

public section
namespace FloquetWideShard.B1200
open FloquetBridge FloquetV45 FloquetReturnData.Block1200
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C1200.certificate_1200
  · exact FloquetConcreteChunk.C1200.certificate_1201
  · exact FloquetConcreteChunk.C1200.certificate_1202
  · exact FloquetConcreteChunk.C1200.certificate_1203
  · exact FloquetConcreteChunk.C1204.certificate_1204
  · exact FloquetConcreteChunk.C1204.certificate_1205
  · exact FloquetConcreteChunk.C1204.certificate_1206
  · exact FloquetConcreteChunk.C1204.certificate_1207
  · exact FloquetConcreteChunk.C1208.certificate_1208
  · exact FloquetConcreteChunk.C1208.certificate_1209
  · exact FloquetConcreteChunk.C1208.certificate_1210
  · exact FloquetConcreteChunk.C1208.certificate_1211
  · exact FloquetConcreteChunk.C1212.certificate_1212
  · exact FloquetConcreteChunk.C1212.certificate_1213
  · exact FloquetConcreteChunk.C1212.certificate_1214
  · exact FloquetConcreteChunk.C1212.certificate_1215
  · exact FloquetConcreteChunk.C1216.certificate_1216
  · exact FloquetConcreteChunk.C1216.certificate_1217
  · exact FloquetConcreteChunk.C1216.certificate_1218
  · exact FloquetConcreteChunk.C1216.certificate_1219
  · exact FloquetConcreteChunk.C1220.certificate_1220
  · exact FloquetConcreteChunk.C1220.certificate_1221
  · exact FloquetConcreteChunk.C1220.certificate_1222
  · exact FloquetConcreteChunk.C1220.certificate_1223
  · exact FloquetConcreteChunk.C1224.certificate_1224
  · exact FloquetConcreteChunk.C1224.certificate_1225
  · exact FloquetConcreteChunk.C1224.certificate_1226
  · exact FloquetConcreteChunk.C1224.certificate_1227
  · exact FloquetConcreteChunk.C1228.certificate_1228
  · exact FloquetConcreteChunk.C1228.certificate_1229
  · exact FloquetConcreteChunk.C1228.certificate_1230
  · exact FloquetConcreteChunk.C1228.certificate_1231
  · exact FloquetConcreteChunk.C1232.certificate_1232
  · exact FloquetConcreteChunk.C1232.certificate_1233
  · exact FloquetConcreteChunk.C1232.certificate_1234
  · exact FloquetConcreteChunk.C1232.certificate_1235
  · exact FloquetConcreteChunk.C1236.certificate_1236
  · exact FloquetConcreteChunk.C1236.certificate_1237
  · exact FloquetConcreteChunk.C1236.certificate_1238
  · exact FloquetConcreteChunk.C1236.certificate_1239
  · exact FloquetConcreteChunk.C1240.certificate_1240
  · exact FloquetConcreteChunk.C1240.certificate_1241
  · exact FloquetConcreteChunk.C1240.certificate_1242
  · exact FloquetConcreteChunk.C1240.certificate_1243
  · exact FloquetConcreteChunk.C1244.certificate_1244
  · exact FloquetConcreteChunk.C1244.certificate_1245
  · exact FloquetConcreteChunk.C1244.certificate_1246
  · exact FloquetConcreteChunk.C1244.certificate_1247
  · exact FloquetConcreteChunk.C1248.certificate_1248
  · exact FloquetConcreteChunk.C1248.certificate_1249

#print axioms FloquetWideShard.B1200.certs
end
end FloquetWideShard.B1200
end
