module
public import CenterBlock1400
import WideChunk1400
import WideChunk1404
import WideChunk1408
import WideChunk1412
import WideChunk1416
import WideChunk1420
import WideChunk1424
import WideChunk1428
import WideChunk1432
import WideChunk1436
import WideChunk1440
import WideChunk1444
import WideChunk1448

public section
namespace FloquetWideShard.B1400
open FloquetBridge FloquetV45 FloquetReturnData.Block1400
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C1400.certificate_1400
  · exact FloquetConcreteChunk.C1400.certificate_1401
  · exact FloquetConcreteChunk.C1400.certificate_1402
  · exact FloquetConcreteChunk.C1400.certificate_1403
  · exact FloquetConcreteChunk.C1404.certificate_1404
  · exact FloquetConcreteChunk.C1404.certificate_1405
  · exact FloquetConcreteChunk.C1404.certificate_1406
  · exact FloquetConcreteChunk.C1404.certificate_1407
  · exact FloquetConcreteChunk.C1408.certificate_1408
  · exact FloquetConcreteChunk.C1408.certificate_1409
  · exact FloquetConcreteChunk.C1408.certificate_1410
  · exact FloquetConcreteChunk.C1408.certificate_1411
  · exact FloquetConcreteChunk.C1412.certificate_1412
  · exact FloquetConcreteChunk.C1412.certificate_1413
  · exact FloquetConcreteChunk.C1412.certificate_1414
  · exact FloquetConcreteChunk.C1412.certificate_1415
  · exact FloquetConcreteChunk.C1416.certificate_1416
  · exact FloquetConcreteChunk.C1416.certificate_1417
  · exact FloquetConcreteChunk.C1416.certificate_1418
  · exact FloquetConcreteChunk.C1416.certificate_1419
  · exact FloquetConcreteChunk.C1420.certificate_1420
  · exact FloquetConcreteChunk.C1420.certificate_1421
  · exact FloquetConcreteChunk.C1420.certificate_1422
  · exact FloquetConcreteChunk.C1420.certificate_1423
  · exact FloquetConcreteChunk.C1424.certificate_1424
  · exact FloquetConcreteChunk.C1424.certificate_1425
  · exact FloquetConcreteChunk.C1424.certificate_1426
  · exact FloquetConcreteChunk.C1424.certificate_1427
  · exact FloquetConcreteChunk.C1428.certificate_1428
  · exact FloquetConcreteChunk.C1428.certificate_1429
  · exact FloquetConcreteChunk.C1428.certificate_1430
  · exact FloquetConcreteChunk.C1428.certificate_1431
  · exact FloquetConcreteChunk.C1432.certificate_1432
  · exact FloquetConcreteChunk.C1432.certificate_1433
  · exact FloquetConcreteChunk.C1432.certificate_1434
  · exact FloquetConcreteChunk.C1432.certificate_1435
  · exact FloquetConcreteChunk.C1436.certificate_1436
  · exact FloquetConcreteChunk.C1436.certificate_1437
  · exact FloquetConcreteChunk.C1436.certificate_1438
  · exact FloquetConcreteChunk.C1436.certificate_1439
  · exact FloquetConcreteChunk.C1440.certificate_1440
  · exact FloquetConcreteChunk.C1440.certificate_1441
  · exact FloquetConcreteChunk.C1440.certificate_1442
  · exact FloquetConcreteChunk.C1440.certificate_1443
  · exact FloquetConcreteChunk.C1444.certificate_1444
  · exact FloquetConcreteChunk.C1444.certificate_1445
  · exact FloquetConcreteChunk.C1444.certificate_1446
  · exact FloquetConcreteChunk.C1444.certificate_1447
  · exact FloquetConcreteChunk.C1448.certificate_1448
  · exact FloquetConcreteChunk.C1448.certificate_1449

#print axioms FloquetWideShard.B1400.certs
end
end FloquetWideShard.B1400
end
