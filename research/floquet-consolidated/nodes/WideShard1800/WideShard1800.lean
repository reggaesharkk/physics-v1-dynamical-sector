module
public import CenterBlock1800
import WideChunk1800
import WideChunk1804
import WideChunk1808
import WideChunk1812
import WideChunk1816
import WideChunk1820
import WideChunk1824
import WideChunk1828
import WideChunk1832
import WideChunk1836
import WideChunk1840
import WideChunk1844
import WideChunk1848

public section
namespace FloquetWideShard.B1800
open FloquetBridge FloquetV45 FloquetReturnData.Block1800
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C1800.certificate_1800
  · exact FloquetConcreteChunk.C1800.certificate_1801
  · exact FloquetConcreteChunk.C1800.certificate_1802
  · exact FloquetConcreteChunk.C1800.certificate_1803
  · exact FloquetConcreteChunk.C1804.certificate_1804
  · exact FloquetConcreteChunk.C1804.certificate_1805
  · exact FloquetConcreteChunk.C1804.certificate_1806
  · exact FloquetConcreteChunk.C1804.certificate_1807
  · exact FloquetConcreteChunk.C1808.certificate_1808
  · exact FloquetConcreteChunk.C1808.certificate_1809
  · exact FloquetConcreteChunk.C1808.certificate_1810
  · exact FloquetConcreteChunk.C1808.certificate_1811
  · exact FloquetConcreteChunk.C1812.certificate_1812
  · exact FloquetConcreteChunk.C1812.certificate_1813
  · exact FloquetConcreteChunk.C1812.certificate_1814
  · exact FloquetConcreteChunk.C1812.certificate_1815
  · exact FloquetConcreteChunk.C1816.certificate_1816
  · exact FloquetConcreteChunk.C1816.certificate_1817
  · exact FloquetConcreteChunk.C1816.certificate_1818
  · exact FloquetConcreteChunk.C1816.certificate_1819
  · exact FloquetConcreteChunk.C1820.certificate_1820
  · exact FloquetConcreteChunk.C1820.certificate_1821
  · exact FloquetConcreteChunk.C1820.certificate_1822
  · exact FloquetConcreteChunk.C1820.certificate_1823
  · exact FloquetConcreteChunk.C1824.certificate_1824
  · exact FloquetConcreteChunk.C1824.certificate_1825
  · exact FloquetConcreteChunk.C1824.certificate_1826
  · exact FloquetConcreteChunk.C1824.certificate_1827
  · exact FloquetConcreteChunk.C1828.certificate_1828
  · exact FloquetConcreteChunk.C1828.certificate_1829
  · exact FloquetConcreteChunk.C1828.certificate_1830
  · exact FloquetConcreteChunk.C1828.certificate_1831
  · exact FloquetConcreteChunk.C1832.certificate_1832
  · exact FloquetConcreteChunk.C1832.certificate_1833
  · exact FloquetConcreteChunk.C1832.certificate_1834
  · exact FloquetConcreteChunk.C1832.certificate_1835
  · exact FloquetConcreteChunk.C1836.certificate_1836
  · exact FloquetConcreteChunk.C1836.certificate_1837
  · exact FloquetConcreteChunk.C1836.certificate_1838
  · exact FloquetConcreteChunk.C1836.certificate_1839
  · exact FloquetConcreteChunk.C1840.certificate_1840
  · exact FloquetConcreteChunk.C1840.certificate_1841
  · exact FloquetConcreteChunk.C1840.certificate_1842
  · exact FloquetConcreteChunk.C1840.certificate_1843
  · exact FloquetConcreteChunk.C1844.certificate_1844
  · exact FloquetConcreteChunk.C1844.certificate_1845
  · exact FloquetConcreteChunk.C1844.certificate_1846
  · exact FloquetConcreteChunk.C1844.certificate_1847
  · exact FloquetConcreteChunk.C1848.certificate_1848
  · exact FloquetConcreteChunk.C1848.certificate_1849

#print axioms FloquetWideShard.B1800.certs
end
end FloquetWideShard.B1800
end
