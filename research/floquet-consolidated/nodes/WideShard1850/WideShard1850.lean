module
public import CenterBlock1850
import WideChunk1850
import WideChunk1852
import WideChunk1856
import WideChunk1860
import WideChunk1864
import WideChunk1868
import WideChunk1872
import WideChunk1876
import WideChunk1880
import WideChunk1884
import WideChunk1888
import WideChunk1892
import WideChunk1896

public section
namespace FloquetWideShard.B1850
open FloquetBridge FloquetV45 FloquetReturnData.Block1850
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C1850.certificate_1850
  · exact FloquetConcreteChunk.C1850.certificate_1851
  · exact FloquetConcreteChunk.C1852.certificate_1852
  · exact FloquetConcreteChunk.C1852.certificate_1853
  · exact FloquetConcreteChunk.C1852.certificate_1854
  · exact FloquetConcreteChunk.C1852.certificate_1855
  · exact FloquetConcreteChunk.C1856.certificate_1856
  · exact FloquetConcreteChunk.C1856.certificate_1857
  · exact FloquetConcreteChunk.C1856.certificate_1858
  · exact FloquetConcreteChunk.C1856.certificate_1859
  · exact FloquetConcreteChunk.C1860.certificate_1860
  · exact FloquetConcreteChunk.C1860.certificate_1861
  · exact FloquetConcreteChunk.C1860.certificate_1862
  · exact FloquetConcreteChunk.C1860.certificate_1863
  · exact FloquetConcreteChunk.C1864.certificate_1864
  · exact FloquetConcreteChunk.C1864.certificate_1865
  · exact FloquetConcreteChunk.C1864.certificate_1866
  · exact FloquetConcreteChunk.C1864.certificate_1867
  · exact FloquetConcreteChunk.C1868.certificate_1868
  · exact FloquetConcreteChunk.C1868.certificate_1869
  · exact FloquetConcreteChunk.C1868.certificate_1870
  · exact FloquetConcreteChunk.C1868.certificate_1871
  · exact FloquetConcreteChunk.C1872.certificate_1872
  · exact FloquetConcreteChunk.C1872.certificate_1873
  · exact FloquetConcreteChunk.C1872.certificate_1874
  · exact FloquetConcreteChunk.C1872.certificate_1875
  · exact FloquetConcreteChunk.C1876.certificate_1876
  · exact FloquetConcreteChunk.C1876.certificate_1877
  · exact FloquetConcreteChunk.C1876.certificate_1878
  · exact FloquetConcreteChunk.C1876.certificate_1879
  · exact FloquetConcreteChunk.C1880.certificate_1880
  · exact FloquetConcreteChunk.C1880.certificate_1881
  · exact FloquetConcreteChunk.C1880.certificate_1882
  · exact FloquetConcreteChunk.C1880.certificate_1883
  · exact FloquetConcreteChunk.C1884.certificate_1884
  · exact FloquetConcreteChunk.C1884.certificate_1885
  · exact FloquetConcreteChunk.C1884.certificate_1886
  · exact FloquetConcreteChunk.C1884.certificate_1887
  · exact FloquetConcreteChunk.C1888.certificate_1888
  · exact FloquetConcreteChunk.C1888.certificate_1889
  · exact FloquetConcreteChunk.C1888.certificate_1890
  · exact FloquetConcreteChunk.C1888.certificate_1891
  · exact FloquetConcreteChunk.C1892.certificate_1892
  · exact FloquetConcreteChunk.C1892.certificate_1893
  · exact FloquetConcreteChunk.C1892.certificate_1894
  · exact FloquetConcreteChunk.C1892.certificate_1895
  · exact FloquetConcreteChunk.C1896.certificate_1896
  · exact FloquetConcreteChunk.C1896.certificate_1897
  · exact FloquetConcreteChunk.C1896.certificate_1898
  · exact FloquetConcreteChunk.C1896.certificate_1899

#print axioms FloquetWideShard.B1850.certs
end
end FloquetWideShard.B1850
end
