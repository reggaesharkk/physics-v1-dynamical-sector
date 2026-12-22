module
public import CenterBlock1750
import WideChunk1750
import WideChunk1752
import WideChunk1756
import WideChunk1760
import WideChunk1764
import WideChunk1768
import WideChunk1772
import WideChunk1776
import WideChunk1780
import WideChunk1784
import WideChunk1788
import WideChunk1792
import WideChunk1796

public section
namespace FloquetWideShard.B1750
open FloquetBridge FloquetV45 FloquetReturnData.Block1750
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C1750.certificate_1750
  · exact FloquetConcreteChunk.C1750.certificate_1751
  · exact FloquetConcreteChunk.C1752.certificate_1752
  · exact FloquetConcreteChunk.C1752.certificate_1753
  · exact FloquetConcreteChunk.C1752.certificate_1754
  · exact FloquetConcreteChunk.C1752.certificate_1755
  · exact FloquetConcreteChunk.C1756.certificate_1756
  · exact FloquetConcreteChunk.C1756.certificate_1757
  · exact FloquetConcreteChunk.C1756.certificate_1758
  · exact FloquetConcreteChunk.C1756.certificate_1759
  · exact FloquetConcreteChunk.C1760.certificate_1760
  · exact FloquetConcreteChunk.C1760.certificate_1761
  · exact FloquetConcreteChunk.C1760.certificate_1762
  · exact FloquetConcreteChunk.C1760.certificate_1763
  · exact FloquetConcreteChunk.C1764.certificate_1764
  · exact FloquetConcreteChunk.C1764.certificate_1765
  · exact FloquetConcreteChunk.C1764.certificate_1766
  · exact FloquetConcreteChunk.C1764.certificate_1767
  · exact FloquetConcreteChunk.C1768.certificate_1768
  · exact FloquetConcreteChunk.C1768.certificate_1769
  · exact FloquetConcreteChunk.C1768.certificate_1770
  · exact FloquetConcreteChunk.C1768.certificate_1771
  · exact FloquetConcreteChunk.C1772.certificate_1772
  · exact FloquetConcreteChunk.C1772.certificate_1773
  · exact FloquetConcreteChunk.C1772.certificate_1774
  · exact FloquetConcreteChunk.C1772.certificate_1775
  · exact FloquetConcreteChunk.C1776.certificate_1776
  · exact FloquetConcreteChunk.C1776.certificate_1777
  · exact FloquetConcreteChunk.C1776.certificate_1778
  · exact FloquetConcreteChunk.C1776.certificate_1779
  · exact FloquetConcreteChunk.C1780.certificate_1780
  · exact FloquetConcreteChunk.C1780.certificate_1781
  · exact FloquetConcreteChunk.C1780.certificate_1782
  · exact FloquetConcreteChunk.C1780.certificate_1783
  · exact FloquetConcreteChunk.C1784.certificate_1784
  · exact FloquetConcreteChunk.C1784.certificate_1785
  · exact FloquetConcreteChunk.C1784.certificate_1786
  · exact FloquetConcreteChunk.C1784.certificate_1787
  · exact FloquetConcreteChunk.C1788.certificate_1788
  · exact FloquetConcreteChunk.C1788.certificate_1789
  · exact FloquetConcreteChunk.C1788.certificate_1790
  · exact FloquetConcreteChunk.C1788.certificate_1791
  · exact FloquetConcreteChunk.C1792.certificate_1792
  · exact FloquetConcreteChunk.C1792.certificate_1793
  · exact FloquetConcreteChunk.C1792.certificate_1794
  · exact FloquetConcreteChunk.C1792.certificate_1795
  · exact FloquetConcreteChunk.C1796.certificate_1796
  · exact FloquetConcreteChunk.C1796.certificate_1797
  · exact FloquetConcreteChunk.C1796.certificate_1798
  · exact FloquetConcreteChunk.C1796.certificate_1799

#print axioms FloquetWideShard.B1750.certs
end
end FloquetWideShard.B1750
end
