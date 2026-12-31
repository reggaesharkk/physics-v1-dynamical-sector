module
public import CenterBlock1450
import WideChunk1450
import WideChunk1452
import WideChunk1456
import WideChunk1460
import WideChunk1464
import WideChunk1468
import WideChunk1472
import WideChunk1476
import WideChunk1480
import WideChunk1484
import WideChunk1488
import WideChunk1492
import WideChunk1496

public section
namespace FloquetWideShard.B1450
open FloquetBridge FloquetV45 FloquetReturnData.Block1450
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C1450.certificate_1450
  · exact FloquetConcreteChunk.C1450.certificate_1451
  · exact FloquetConcreteChunk.C1452.certificate_1452
  · exact FloquetConcreteChunk.C1452.certificate_1453
  · exact FloquetConcreteChunk.C1452.certificate_1454
  · exact FloquetConcreteChunk.C1452.certificate_1455
  · exact FloquetConcreteChunk.C1456.certificate_1456
  · exact FloquetConcreteChunk.C1456.certificate_1457
  · exact FloquetConcreteChunk.C1456.certificate_1458
  · exact FloquetConcreteChunk.C1456.certificate_1459
  · exact FloquetConcreteChunk.C1460.certificate_1460
  · exact FloquetConcreteChunk.C1460.certificate_1461
  · exact FloquetConcreteChunk.C1460.certificate_1462
  · exact FloquetConcreteChunk.C1460.certificate_1463
  · exact FloquetConcreteChunk.C1464.certificate_1464
  · exact FloquetConcreteChunk.C1464.certificate_1465
  · exact FloquetConcreteChunk.C1464.certificate_1466
  · exact FloquetConcreteChunk.C1464.certificate_1467
  · exact FloquetConcreteChunk.C1468.certificate_1468
  · exact FloquetConcreteChunk.C1468.certificate_1469
  · exact FloquetConcreteChunk.C1468.certificate_1470
  · exact FloquetConcreteChunk.C1468.certificate_1471
  · exact FloquetConcreteChunk.C1472.certificate_1472
  · exact FloquetConcreteChunk.C1472.certificate_1473
  · exact FloquetConcreteChunk.C1472.certificate_1474
  · exact FloquetConcreteChunk.C1472.certificate_1475
  · exact FloquetConcreteChunk.C1476.certificate_1476
  · exact FloquetConcreteChunk.C1476.certificate_1477
  · exact FloquetConcreteChunk.C1476.certificate_1478
  · exact FloquetConcreteChunk.C1476.certificate_1479
  · exact FloquetConcreteChunk.C1480.certificate_1480
  · exact FloquetConcreteChunk.C1480.certificate_1481
  · exact FloquetConcreteChunk.C1480.certificate_1482
  · exact FloquetConcreteChunk.C1480.certificate_1483
  · exact FloquetConcreteChunk.C1484.certificate_1484
  · exact FloquetConcreteChunk.C1484.certificate_1485
  · exact FloquetConcreteChunk.C1484.certificate_1486
  · exact FloquetConcreteChunk.C1484.certificate_1487
  · exact FloquetConcreteChunk.C1488.certificate_1488
  · exact FloquetConcreteChunk.C1488.certificate_1489
  · exact FloquetConcreteChunk.C1488.certificate_1490
  · exact FloquetConcreteChunk.C1488.certificate_1491
  · exact FloquetConcreteChunk.C1492.certificate_1492
  · exact FloquetConcreteChunk.C1492.certificate_1493
  · exact FloquetConcreteChunk.C1492.certificate_1494
  · exact FloquetConcreteChunk.C1492.certificate_1495
  · exact FloquetConcreteChunk.C1496.certificate_1496
  · exact FloquetConcreteChunk.C1496.certificate_1497
  · exact FloquetConcreteChunk.C1496.certificate_1498
  · exact FloquetConcreteChunk.C1496.certificate_1499

#print axioms FloquetWideShard.B1450.certs
end
end FloquetWideShard.B1450
end
