module
public import CenterBlock1250
import WideChunk1250
import WideChunk1252
import WideChunk1256
import WideChunk1260
import WideChunk1264
import WideChunk1268
import WideChunk1272
import WideChunk1276
import WideChunk1280
import WideChunk1284
import WideChunk1288
import WideChunk1292
import WideChunk1296

public section
namespace FloquetWideShard.B1250
open FloquetBridge FloquetV45 FloquetReturnData.Block1250
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C1250.certificate_1250
  · exact FloquetConcreteChunk.C1250.certificate_1251
  · exact FloquetConcreteChunk.C1252.certificate_1252
  · exact FloquetConcreteChunk.C1252.certificate_1253
  · exact FloquetConcreteChunk.C1252.certificate_1254
  · exact FloquetConcreteChunk.C1252.certificate_1255
  · exact FloquetConcreteChunk.C1256.certificate_1256
  · exact FloquetConcreteChunk.C1256.certificate_1257
  · exact FloquetConcreteChunk.C1256.certificate_1258
  · exact FloquetConcreteChunk.C1256.certificate_1259
  · exact FloquetConcreteChunk.C1260.certificate_1260
  · exact FloquetConcreteChunk.C1260.certificate_1261
  · exact FloquetConcreteChunk.C1260.certificate_1262
  · exact FloquetConcreteChunk.C1260.certificate_1263
  · exact FloquetConcreteChunk.C1264.certificate_1264
  · exact FloquetConcreteChunk.C1264.certificate_1265
  · exact FloquetConcreteChunk.C1264.certificate_1266
  · exact FloquetConcreteChunk.C1264.certificate_1267
  · exact FloquetConcreteChunk.C1268.certificate_1268
  · exact FloquetConcreteChunk.C1268.certificate_1269
  · exact FloquetConcreteChunk.C1268.certificate_1270
  · exact FloquetConcreteChunk.C1268.certificate_1271
  · exact FloquetConcreteChunk.C1272.certificate_1272
  · exact FloquetConcreteChunk.C1272.certificate_1273
  · exact FloquetConcreteChunk.C1272.certificate_1274
  · exact FloquetConcreteChunk.C1272.certificate_1275
  · exact FloquetConcreteChunk.C1276.certificate_1276
  · exact FloquetConcreteChunk.C1276.certificate_1277
  · exact FloquetConcreteChunk.C1276.certificate_1278
  · exact FloquetConcreteChunk.C1276.certificate_1279
  · exact FloquetConcreteChunk.C1280.certificate_1280
  · exact FloquetConcreteChunk.C1280.certificate_1281
  · exact FloquetConcreteChunk.C1280.certificate_1282
  · exact FloquetConcreteChunk.C1280.certificate_1283
  · exact FloquetConcreteChunk.C1284.certificate_1284
  · exact FloquetConcreteChunk.C1284.certificate_1285
  · exact FloquetConcreteChunk.C1284.certificate_1286
  · exact FloquetConcreteChunk.C1284.certificate_1287
  · exact FloquetConcreteChunk.C1288.certificate_1288
  · exact FloquetConcreteChunk.C1288.certificate_1289
  · exact FloquetConcreteChunk.C1288.certificate_1290
  · exact FloquetConcreteChunk.C1288.certificate_1291
  · exact FloquetConcreteChunk.C1292.certificate_1292
  · exact FloquetConcreteChunk.C1292.certificate_1293
  · exact FloquetConcreteChunk.C1292.certificate_1294
  · exact FloquetConcreteChunk.C1292.certificate_1295
  · exact FloquetConcreteChunk.C1296.certificate_1296
  · exact FloquetConcreteChunk.C1296.certificate_1297
  · exact FloquetConcreteChunk.C1296.certificate_1298
  · exact FloquetConcreteChunk.C1296.certificate_1299

#print axioms FloquetWideShard.B1250.certs
end
end FloquetWideShard.B1250
end
