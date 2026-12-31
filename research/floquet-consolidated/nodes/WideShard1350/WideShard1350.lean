module
public import CenterBlock1350
import WideChunk1350
import WideChunk1352
import WideChunk1356
import WideChunk1360
import WideChunk1364
import WideChunk1368
import WideChunk1372
import WideChunk1376
import WideChunk1380
import WideChunk1384
import WideChunk1388
import WideChunk1392
import WideChunk1396

public section
namespace FloquetWideShard.B1350
open FloquetBridge FloquetV45 FloquetReturnData.Block1350
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C1350.certificate_1350
  · exact FloquetConcreteChunk.C1350.certificate_1351
  · exact FloquetConcreteChunk.C1352.certificate_1352
  · exact FloquetConcreteChunk.C1352.certificate_1353
  · exact FloquetConcreteChunk.C1352.certificate_1354
  · exact FloquetConcreteChunk.C1352.certificate_1355
  · exact FloquetConcreteChunk.C1356.certificate_1356
  · exact FloquetConcreteChunk.C1356.certificate_1357
  · exact FloquetConcreteChunk.C1356.certificate_1358
  · exact FloquetConcreteChunk.C1356.certificate_1359
  · exact FloquetConcreteChunk.C1360.certificate_1360
  · exact FloquetConcreteChunk.C1360.certificate_1361
  · exact FloquetConcreteChunk.C1360.certificate_1362
  · exact FloquetConcreteChunk.C1360.certificate_1363
  · exact FloquetConcreteChunk.C1364.certificate_1364
  · exact FloquetConcreteChunk.C1364.certificate_1365
  · exact FloquetConcreteChunk.C1364.certificate_1366
  · exact FloquetConcreteChunk.C1364.certificate_1367
  · exact FloquetConcreteChunk.C1368.certificate_1368
  · exact FloquetConcreteChunk.C1368.certificate_1369
  · exact FloquetConcreteChunk.C1368.certificate_1370
  · exact FloquetConcreteChunk.C1368.certificate_1371
  · exact FloquetConcreteChunk.C1372.certificate_1372
  · exact FloquetConcreteChunk.C1372.certificate_1373
  · exact FloquetConcreteChunk.C1372.certificate_1374
  · exact FloquetConcreteChunk.C1372.certificate_1375
  · exact FloquetConcreteChunk.C1376.certificate_1376
  · exact FloquetConcreteChunk.C1376.certificate_1377
  · exact FloquetConcreteChunk.C1376.certificate_1378
  · exact FloquetConcreteChunk.C1376.certificate_1379
  · exact FloquetConcreteChunk.C1380.certificate_1380
  · exact FloquetConcreteChunk.C1380.certificate_1381
  · exact FloquetConcreteChunk.C1380.certificate_1382
  · exact FloquetConcreteChunk.C1380.certificate_1383
  · exact FloquetConcreteChunk.C1384.certificate_1384
  · exact FloquetConcreteChunk.C1384.certificate_1385
  · exact FloquetConcreteChunk.C1384.certificate_1386
  · exact FloquetConcreteChunk.C1384.certificate_1387
  · exact FloquetConcreteChunk.C1388.certificate_1388
  · exact FloquetConcreteChunk.C1388.certificate_1389
  · exact FloquetConcreteChunk.C1388.certificate_1390
  · exact FloquetConcreteChunk.C1388.certificate_1391
  · exact FloquetConcreteChunk.C1392.certificate_1392
  · exact FloquetConcreteChunk.C1392.certificate_1393
  · exact FloquetConcreteChunk.C1392.certificate_1394
  · exact FloquetConcreteChunk.C1392.certificate_1395
  · exact FloquetConcreteChunk.C1396.certificate_1396
  · exact FloquetConcreteChunk.C1396.certificate_1397
  · exact FloquetConcreteChunk.C1396.certificate_1398
  · exact FloquetConcreteChunk.C1396.certificate_1399

#print axioms FloquetWideShard.B1350.certs
end
end FloquetWideShard.B1350
end
