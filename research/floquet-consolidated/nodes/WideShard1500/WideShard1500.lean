module
public import CenterBlock1500
import WideChunk1500
import WideChunk1504
import WideChunk1508
import WideChunk1512
import WideChunk1516
import WideChunk1520
import WideChunk1524
import WideChunk1528
import WideChunk1532
import WideChunk1536
import WideChunk1540
import WideChunk1544
import WideChunk1548

public section
namespace FloquetWideShard.B1500
open FloquetBridge FloquetV45 FloquetReturnData.Block1500
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C1500.certificate_1500
  · exact FloquetConcreteChunk.C1500.certificate_1501
  · exact FloquetConcreteChunk.C1500.certificate_1502
  · exact FloquetConcreteChunk.C1500.certificate_1503
  · exact FloquetConcreteChunk.C1504.certificate_1504
  · exact FloquetConcreteChunk.C1504.certificate_1505
  · exact FloquetConcreteChunk.C1504.certificate_1506
  · exact FloquetConcreteChunk.C1504.certificate_1507
  · exact FloquetConcreteChunk.C1508.certificate_1508
  · exact FloquetConcreteChunk.C1508.certificate_1509
  · exact FloquetConcreteChunk.C1508.certificate_1510
  · exact FloquetConcreteChunk.C1508.certificate_1511
  · exact FloquetConcreteChunk.C1512.certificate_1512
  · exact FloquetConcreteChunk.C1512.certificate_1513
  · exact FloquetConcreteChunk.C1512.certificate_1514
  · exact FloquetConcreteChunk.C1512.certificate_1515
  · exact FloquetConcreteChunk.C1516.certificate_1516
  · exact FloquetConcreteChunk.C1516.certificate_1517
  · exact FloquetConcreteChunk.C1516.certificate_1518
  · exact FloquetConcreteChunk.C1516.certificate_1519
  · exact FloquetConcreteChunk.C1520.certificate_1520
  · exact FloquetConcreteChunk.C1520.certificate_1521
  · exact FloquetConcreteChunk.C1520.certificate_1522
  · exact FloquetConcreteChunk.C1520.certificate_1523
  · exact FloquetConcreteChunk.C1524.certificate_1524
  · exact FloquetConcreteChunk.C1524.certificate_1525
  · exact FloquetConcreteChunk.C1524.certificate_1526
  · exact FloquetConcreteChunk.C1524.certificate_1527
  · exact FloquetConcreteChunk.C1528.certificate_1528
  · exact FloquetConcreteChunk.C1528.certificate_1529
  · exact FloquetConcreteChunk.C1528.certificate_1530
  · exact FloquetConcreteChunk.C1528.certificate_1531
  · exact FloquetConcreteChunk.C1532.certificate_1532
  · exact FloquetConcreteChunk.C1532.certificate_1533
  · exact FloquetConcreteChunk.C1532.certificate_1534
  · exact FloquetConcreteChunk.C1532.certificate_1535
  · exact FloquetConcreteChunk.C1536.certificate_1536
  · exact FloquetConcreteChunk.C1536.certificate_1537
  · exact FloquetConcreteChunk.C1536.certificate_1538
  · exact FloquetConcreteChunk.C1536.certificate_1539
  · exact FloquetConcreteChunk.C1540.certificate_1540
  · exact FloquetConcreteChunk.C1540.certificate_1541
  · exact FloquetConcreteChunk.C1540.certificate_1542
  · exact FloquetConcreteChunk.C1540.certificate_1543
  · exact FloquetConcreteChunk.C1544.certificate_1544
  · exact FloquetConcreteChunk.C1544.certificate_1545
  · exact FloquetConcreteChunk.C1544.certificate_1546
  · exact FloquetConcreteChunk.C1544.certificate_1547
  · exact FloquetConcreteChunk.C1548.certificate_1548
  · exact FloquetConcreteChunk.C1548.certificate_1549

#print axioms FloquetWideShard.B1500.certs
end
end FloquetWideShard.B1500
end
