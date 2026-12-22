module
public import CenterBlock1300
import WideChunk1300
import WideChunk1304
import WideChunk1308
import WideChunk1312
import WideChunk1316
import WideChunk1320
import WideChunk1324
import WideChunk1328
import WideChunk1332
import WideChunk1336
import WideChunk1340
import WideChunk1344
import WideChunk1348

public section
namespace FloquetWideShard.B1300
open FloquetBridge FloquetV45 FloquetReturnData.Block1300
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C1300.certificate_1300
  · exact FloquetConcreteChunk.C1300.certificate_1301
  · exact FloquetConcreteChunk.C1300.certificate_1302
  · exact FloquetConcreteChunk.C1300.certificate_1303
  · exact FloquetConcreteChunk.C1304.certificate_1304
  · exact FloquetConcreteChunk.C1304.certificate_1305
  · exact FloquetConcreteChunk.C1304.certificate_1306
  · exact FloquetConcreteChunk.C1304.certificate_1307
  · exact FloquetConcreteChunk.C1308.certificate_1308
  · exact FloquetConcreteChunk.C1308.certificate_1309
  · exact FloquetConcreteChunk.C1308.certificate_1310
  · exact FloquetConcreteChunk.C1308.certificate_1311
  · exact FloquetConcreteChunk.C1312.certificate_1312
  · exact FloquetConcreteChunk.C1312.certificate_1313
  · exact FloquetConcreteChunk.C1312.certificate_1314
  · exact FloquetConcreteChunk.C1312.certificate_1315
  · exact FloquetConcreteChunk.C1316.certificate_1316
  · exact FloquetConcreteChunk.C1316.certificate_1317
  · exact FloquetConcreteChunk.C1316.certificate_1318
  · exact FloquetConcreteChunk.C1316.certificate_1319
  · exact FloquetConcreteChunk.C1320.certificate_1320
  · exact FloquetConcreteChunk.C1320.certificate_1321
  · exact FloquetConcreteChunk.C1320.certificate_1322
  · exact FloquetConcreteChunk.C1320.certificate_1323
  · exact FloquetConcreteChunk.C1324.certificate_1324
  · exact FloquetConcreteChunk.C1324.certificate_1325
  · exact FloquetConcreteChunk.C1324.certificate_1326
  · exact FloquetConcreteChunk.C1324.certificate_1327
  · exact FloquetConcreteChunk.C1328.certificate_1328
  · exact FloquetConcreteChunk.C1328.certificate_1329
  · exact FloquetConcreteChunk.C1328.certificate_1330
  · exact FloquetConcreteChunk.C1328.certificate_1331
  · exact FloquetConcreteChunk.C1332.certificate_1332
  · exact FloquetConcreteChunk.C1332.certificate_1333
  · exact FloquetConcreteChunk.C1332.certificate_1334
  · exact FloquetConcreteChunk.C1332.certificate_1335
  · exact FloquetConcreteChunk.C1336.certificate_1336
  · exact FloquetConcreteChunk.C1336.certificate_1337
  · exact FloquetConcreteChunk.C1336.certificate_1338
  · exact FloquetConcreteChunk.C1336.certificate_1339
  · exact FloquetConcreteChunk.C1340.certificate_1340
  · exact FloquetConcreteChunk.C1340.certificate_1341
  · exact FloquetConcreteChunk.C1340.certificate_1342
  · exact FloquetConcreteChunk.C1340.certificate_1343
  · exact FloquetConcreteChunk.C1344.certificate_1344
  · exact FloquetConcreteChunk.C1344.certificate_1345
  · exact FloquetConcreteChunk.C1344.certificate_1346
  · exact FloquetConcreteChunk.C1344.certificate_1347
  · exact FloquetConcreteChunk.C1348.certificate_1348
  · exact FloquetConcreteChunk.C1348.certificate_1349

#print axioms FloquetWideShard.B1300.certs
end
end FloquetWideShard.B1300
end
