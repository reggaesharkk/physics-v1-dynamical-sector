module
public import CenterBlock1550
import WideChunk1550
import WideChunk1552
import WideChunk1556
import WideChunk1560
import WideChunk1564
import WideChunk1568
import WideChunk1572
import WideChunk1576
import WideChunk1580
import WideChunk1584
import WideChunk1588
import WideChunk1592
import Single1596
import Single1597
import Single1598
import Single1599

public section
namespace FloquetWideShard.B1550
open FloquetBridge FloquetV45 FloquetReturnData.Block1550
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C1550.certificate_1550
  · exact FloquetConcreteChunk.C1550.certificate_1551
  · exact FloquetConcreteChunk.C1552.certificate_1552
  · exact FloquetConcreteChunk.C1552.certificate_1553
  · exact FloquetConcreteChunk.C1552.certificate_1554
  · exact FloquetConcreteChunk.C1552.certificate_1555
  · exact FloquetConcreteChunk.C1556.certificate_1556
  · exact FloquetConcreteChunk.C1556.certificate_1557
  · exact FloquetConcreteChunk.C1556.certificate_1558
  · exact FloquetConcreteChunk.C1556.certificate_1559
  · exact FloquetConcreteChunk.C1560.certificate_1560
  · exact FloquetConcreteChunk.C1560.certificate_1561
  · exact FloquetConcreteChunk.C1560.certificate_1562
  · exact FloquetConcreteChunk.C1560.certificate_1563
  · exact FloquetConcreteChunk.C1564.certificate_1564
  · exact FloquetConcreteChunk.C1564.certificate_1565
  · exact FloquetConcreteChunk.C1564.certificate_1566
  · exact FloquetConcreteChunk.C1564.certificate_1567
  · exact FloquetConcreteChunk.C1568.certificate_1568
  · exact FloquetConcreteChunk.C1568.certificate_1569
  · exact FloquetConcreteChunk.C1568.certificate_1570
  · exact FloquetConcreteChunk.C1568.certificate_1571
  · exact FloquetConcreteChunk.C1572.certificate_1572
  · exact FloquetConcreteChunk.C1572.certificate_1573
  · exact FloquetConcreteChunk.C1572.certificate_1574
  · exact FloquetConcreteChunk.C1572.certificate_1575
  · exact FloquetConcreteChunk.C1576.certificate_1576
  · exact FloquetConcreteChunk.C1576.certificate_1577
  · exact FloquetConcreteChunk.C1576.certificate_1578
  · exact FloquetConcreteChunk.C1576.certificate_1579
  · exact FloquetConcreteChunk.C1580.certificate_1580
  · exact FloquetConcreteChunk.C1580.certificate_1581
  · exact FloquetConcreteChunk.C1580.certificate_1582
  · exact FloquetConcreteChunk.C1580.certificate_1583
  · exact FloquetConcreteChunk.C1584.certificate_1584
  · exact FloquetConcreteChunk.C1584.certificate_1585
  · exact FloquetConcreteChunk.C1584.certificate_1586
  · exact FloquetConcreteChunk.C1584.certificate_1587
  · exact FloquetConcreteChunk.C1588.certificate_1588
  · exact FloquetConcreteChunk.C1588.certificate_1589
  · exact FloquetConcreteChunk.C1588.certificate_1590
  · exact FloquetConcreteChunk.C1588.certificate_1591
  · exact FloquetConcreteChunk.C1592.certificate_1592
  · exact FloquetConcreteChunk.C1592.certificate_1593
  · exact FloquetConcreteChunk.C1592.certificate_1594
  · exact FloquetConcreteChunk.C1592.certificate_1595
  · exact FloquetConcreteChunk.C1596.certificate_1596
  · exact FloquetConcreteChunk.C1597.certificate_1597
  · exact FloquetConcreteChunk.C1598.certificate_1598
  · exact FloquetConcreteChunk.C1599.certificate_1599

#print axioms FloquetWideShard.B1550.certs
end
end FloquetWideShard.B1550
end
