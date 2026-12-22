module
public import CenterBlock1650
import WideChunk1650
import WideChunk1652
import WideChunk1656
import WideChunk1660
import WideChunk1664
import WideChunk1668
import WideChunk1672
import WideChunk1676
import WideChunk1680
import WideChunk1684
import WideChunk1688
import WideChunk1692
import WideChunk1696

public section
namespace FloquetWideShard.B1650
open FloquetBridge FloquetV45 FloquetReturnData.Block1650
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C1650.certificate_1650
  · exact FloquetConcreteChunk.C1650.certificate_1651
  · exact FloquetConcreteChunk.C1652.certificate_1652
  · exact FloquetConcreteChunk.C1652.certificate_1653
  · exact FloquetConcreteChunk.C1652.certificate_1654
  · exact FloquetConcreteChunk.C1652.certificate_1655
  · exact FloquetConcreteChunk.C1656.certificate_1656
  · exact FloquetConcreteChunk.C1656.certificate_1657
  · exact FloquetConcreteChunk.C1656.certificate_1658
  · exact FloquetConcreteChunk.C1656.certificate_1659
  · exact FloquetConcreteChunk.C1660.certificate_1660
  · exact FloquetConcreteChunk.C1660.certificate_1661
  · exact FloquetConcreteChunk.C1660.certificate_1662
  · exact FloquetConcreteChunk.C1660.certificate_1663
  · exact FloquetConcreteChunk.C1664.certificate_1664
  · exact FloquetConcreteChunk.C1664.certificate_1665
  · exact FloquetConcreteChunk.C1664.certificate_1666
  · exact FloquetConcreteChunk.C1664.certificate_1667
  · exact FloquetConcreteChunk.C1668.certificate_1668
  · exact FloquetConcreteChunk.C1668.certificate_1669
  · exact FloquetConcreteChunk.C1668.certificate_1670
  · exact FloquetConcreteChunk.C1668.certificate_1671
  · exact FloquetConcreteChunk.C1672.certificate_1672
  · exact FloquetConcreteChunk.C1672.certificate_1673
  · exact FloquetConcreteChunk.C1672.certificate_1674
  · exact FloquetConcreteChunk.C1672.certificate_1675
  · exact FloquetConcreteChunk.C1676.certificate_1676
  · exact FloquetConcreteChunk.C1676.certificate_1677
  · exact FloquetConcreteChunk.C1676.certificate_1678
  · exact FloquetConcreteChunk.C1676.certificate_1679
  · exact FloquetConcreteChunk.C1680.certificate_1680
  · exact FloquetConcreteChunk.C1680.certificate_1681
  · exact FloquetConcreteChunk.C1680.certificate_1682
  · exact FloquetConcreteChunk.C1680.certificate_1683
  · exact FloquetConcreteChunk.C1684.certificate_1684
  · exact FloquetConcreteChunk.C1684.certificate_1685
  · exact FloquetConcreteChunk.C1684.certificate_1686
  · exact FloquetConcreteChunk.C1684.certificate_1687
  · exact FloquetConcreteChunk.C1688.certificate_1688
  · exact FloquetConcreteChunk.C1688.certificate_1689
  · exact FloquetConcreteChunk.C1688.certificate_1690
  · exact FloquetConcreteChunk.C1688.certificate_1691
  · exact FloquetConcreteChunk.C1692.certificate_1692
  · exact FloquetConcreteChunk.C1692.certificate_1693
  · exact FloquetConcreteChunk.C1692.certificate_1694
  · exact FloquetConcreteChunk.C1692.certificate_1695
  · exact FloquetConcreteChunk.C1696.certificate_1696
  · exact FloquetConcreteChunk.C1696.certificate_1697
  · exact FloquetConcreteChunk.C1696.certificate_1698
  · exact FloquetConcreteChunk.C1696.certificate_1699

#print axioms FloquetWideShard.B1650.certs
end
end FloquetWideShard.B1650
end
