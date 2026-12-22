module
public import CenterBlock1700
import WideChunk1700
import WideChunk1704
import WideChunk1708
import WideChunk1712
import WideChunk1716
import WideChunk1720
import WideChunk1724
import WideChunk1728
import WideChunk1732
import WideChunk1736
import WideChunk1740
import WideChunk1744
import WideChunk1748

public section
namespace FloquetWideShard.B1700
open FloquetBridge FloquetV45 FloquetReturnData.Block1700
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C1700.certificate_1700
  · exact FloquetConcreteChunk.C1700.certificate_1701
  · exact FloquetConcreteChunk.C1700.certificate_1702
  · exact FloquetConcreteChunk.C1700.certificate_1703
  · exact FloquetConcreteChunk.C1704.certificate_1704
  · exact FloquetConcreteChunk.C1704.certificate_1705
  · exact FloquetConcreteChunk.C1704.certificate_1706
  · exact FloquetConcreteChunk.C1704.certificate_1707
  · exact FloquetConcreteChunk.C1708.certificate_1708
  · exact FloquetConcreteChunk.C1708.certificate_1709
  · exact FloquetConcreteChunk.C1708.certificate_1710
  · exact FloquetConcreteChunk.C1708.certificate_1711
  · exact FloquetConcreteChunk.C1712.certificate_1712
  · exact FloquetConcreteChunk.C1712.certificate_1713
  · exact FloquetConcreteChunk.C1712.certificate_1714
  · exact FloquetConcreteChunk.C1712.certificate_1715
  · exact FloquetConcreteChunk.C1716.certificate_1716
  · exact FloquetConcreteChunk.C1716.certificate_1717
  · exact FloquetConcreteChunk.C1716.certificate_1718
  · exact FloquetConcreteChunk.C1716.certificate_1719
  · exact FloquetConcreteChunk.C1720.certificate_1720
  · exact FloquetConcreteChunk.C1720.certificate_1721
  · exact FloquetConcreteChunk.C1720.certificate_1722
  · exact FloquetConcreteChunk.C1720.certificate_1723
  · exact FloquetConcreteChunk.C1724.certificate_1724
  · exact FloquetConcreteChunk.C1724.certificate_1725
  · exact FloquetConcreteChunk.C1724.certificate_1726
  · exact FloquetConcreteChunk.C1724.certificate_1727
  · exact FloquetConcreteChunk.C1728.certificate_1728
  · exact FloquetConcreteChunk.C1728.certificate_1729
  · exact FloquetConcreteChunk.C1728.certificate_1730
  · exact FloquetConcreteChunk.C1728.certificate_1731
  · exact FloquetConcreteChunk.C1732.certificate_1732
  · exact FloquetConcreteChunk.C1732.certificate_1733
  · exact FloquetConcreteChunk.C1732.certificate_1734
  · exact FloquetConcreteChunk.C1732.certificate_1735
  · exact FloquetConcreteChunk.C1736.certificate_1736
  · exact FloquetConcreteChunk.C1736.certificate_1737
  · exact FloquetConcreteChunk.C1736.certificate_1738
  · exact FloquetConcreteChunk.C1736.certificate_1739
  · exact FloquetConcreteChunk.C1740.certificate_1740
  · exact FloquetConcreteChunk.C1740.certificate_1741
  · exact FloquetConcreteChunk.C1740.certificate_1742
  · exact FloquetConcreteChunk.C1740.certificate_1743
  · exact FloquetConcreteChunk.C1744.certificate_1744
  · exact FloquetConcreteChunk.C1744.certificate_1745
  · exact FloquetConcreteChunk.C1744.certificate_1746
  · exact FloquetConcreteChunk.C1744.certificate_1747
  · exact FloquetConcreteChunk.C1748.certificate_1748
  · exact FloquetConcreteChunk.C1748.certificate_1749

#print axioms FloquetWideShard.B1700.certs
end
end FloquetWideShard.B1700
end
