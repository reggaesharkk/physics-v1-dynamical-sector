module
public import CenterBlock1600
import WideChunk1600
import WideChunk1604
import WideChunk1608
import WideChunk1612
import WideChunk1616
import WideChunk1620
import WideChunk1624
import WideChunk1628
import WideChunk1632
import WideChunk1636
import WideChunk1640
import WideChunk1644
import WideChunk1648

public section
namespace FloquetWideShard.B1600
open FloquetBridge FloquetV45 FloquetReturnData.Block1600
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C1600.certificate_1600
  · exact FloquetConcreteChunk.C1600.certificate_1601
  · exact FloquetConcreteChunk.C1600.certificate_1602
  · exact FloquetConcreteChunk.C1600.certificate_1603
  · exact FloquetConcreteChunk.C1604.certificate_1604
  · exact FloquetConcreteChunk.C1604.certificate_1605
  · exact FloquetConcreteChunk.C1604.certificate_1606
  · exact FloquetConcreteChunk.C1604.certificate_1607
  · exact FloquetConcreteChunk.C1608.certificate_1608
  · exact FloquetConcreteChunk.C1608.certificate_1609
  · exact FloquetConcreteChunk.C1608.certificate_1610
  · exact FloquetConcreteChunk.C1608.certificate_1611
  · exact FloquetConcreteChunk.C1612.certificate_1612
  · exact FloquetConcreteChunk.C1612.certificate_1613
  · exact FloquetConcreteChunk.C1612.certificate_1614
  · exact FloquetConcreteChunk.C1612.certificate_1615
  · exact FloquetConcreteChunk.C1616.certificate_1616
  · exact FloquetConcreteChunk.C1616.certificate_1617
  · exact FloquetConcreteChunk.C1616.certificate_1618
  · exact FloquetConcreteChunk.C1616.certificate_1619
  · exact FloquetConcreteChunk.C1620.certificate_1620
  · exact FloquetConcreteChunk.C1620.certificate_1621
  · exact FloquetConcreteChunk.C1620.certificate_1622
  · exact FloquetConcreteChunk.C1620.certificate_1623
  · exact FloquetConcreteChunk.C1624.certificate_1624
  · exact FloquetConcreteChunk.C1624.certificate_1625
  · exact FloquetConcreteChunk.C1624.certificate_1626
  · exact FloquetConcreteChunk.C1624.certificate_1627
  · exact FloquetConcreteChunk.C1628.certificate_1628
  · exact FloquetConcreteChunk.C1628.certificate_1629
  · exact FloquetConcreteChunk.C1628.certificate_1630
  · exact FloquetConcreteChunk.C1628.certificate_1631
  · exact FloquetConcreteChunk.C1632.certificate_1632
  · exact FloquetConcreteChunk.C1632.certificate_1633
  · exact FloquetConcreteChunk.C1632.certificate_1634
  · exact FloquetConcreteChunk.C1632.certificate_1635
  · exact FloquetConcreteChunk.C1636.certificate_1636
  · exact FloquetConcreteChunk.C1636.certificate_1637
  · exact FloquetConcreteChunk.C1636.certificate_1638
  · exact FloquetConcreteChunk.C1636.certificate_1639
  · exact FloquetConcreteChunk.C1640.certificate_1640
  · exact FloquetConcreteChunk.C1640.certificate_1641
  · exact FloquetConcreteChunk.C1640.certificate_1642
  · exact FloquetConcreteChunk.C1640.certificate_1643
  · exact FloquetConcreteChunk.C1644.certificate_1644
  · exact FloquetConcreteChunk.C1644.certificate_1645
  · exact FloquetConcreteChunk.C1644.certificate_1646
  · exact FloquetConcreteChunk.C1644.certificate_1647
  · exact FloquetConcreteChunk.C1648.certificate_1648
  · exact FloquetConcreteChunk.C1648.certificate_1649

#print axioms FloquetWideShard.B1600.certs
end
end FloquetWideShard.B1600
end
