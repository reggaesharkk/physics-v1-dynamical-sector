module
public import CenterBlock1900
import WideChunk1900
import WideChunk1904
import WideChunk1908
import WideChunk1912
import WideChunk1916
import WideChunk1920
import WideChunk1924
import WideChunk1928
import WideChunk1932
import WideChunk1936
import WideChunk1940
import WideChunk1944
import WideChunk1948

public section
namespace FloquetWideShard.B1900
open FloquetBridge FloquetV45 FloquetReturnData.Block1900
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C1900.certificate_1900
  · exact FloquetConcreteChunk.C1900.certificate_1901
  · exact FloquetConcreteChunk.C1900.certificate_1902
  · exact FloquetConcreteChunk.C1900.certificate_1903
  · exact FloquetConcreteChunk.C1904.certificate_1904
  · exact FloquetConcreteChunk.C1904.certificate_1905
  · exact FloquetConcreteChunk.C1904.certificate_1906
  · exact FloquetConcreteChunk.C1904.certificate_1907
  · exact FloquetConcreteChunk.C1908.certificate_1908
  · exact FloquetConcreteChunk.C1908.certificate_1909
  · exact FloquetConcreteChunk.C1908.certificate_1910
  · exact FloquetConcreteChunk.C1908.certificate_1911
  · exact FloquetConcreteChunk.C1912.certificate_1912
  · exact FloquetConcreteChunk.C1912.certificate_1913
  · exact FloquetConcreteChunk.C1912.certificate_1914
  · exact FloquetConcreteChunk.C1912.certificate_1915
  · exact FloquetConcreteChunk.C1916.certificate_1916
  · exact FloquetConcreteChunk.C1916.certificate_1917
  · exact FloquetConcreteChunk.C1916.certificate_1918
  · exact FloquetConcreteChunk.C1916.certificate_1919
  · exact FloquetConcreteChunk.C1920.certificate_1920
  · exact FloquetConcreteChunk.C1920.certificate_1921
  · exact FloquetConcreteChunk.C1920.certificate_1922
  · exact FloquetConcreteChunk.C1920.certificate_1923
  · exact FloquetConcreteChunk.C1924.certificate_1924
  · exact FloquetConcreteChunk.C1924.certificate_1925
  · exact FloquetConcreteChunk.C1924.certificate_1926
  · exact FloquetConcreteChunk.C1924.certificate_1927
  · exact FloquetConcreteChunk.C1928.certificate_1928
  · exact FloquetConcreteChunk.C1928.certificate_1929
  · exact FloquetConcreteChunk.C1928.certificate_1930
  · exact FloquetConcreteChunk.C1928.certificate_1931
  · exact FloquetConcreteChunk.C1932.certificate_1932
  · exact FloquetConcreteChunk.C1932.certificate_1933
  · exact FloquetConcreteChunk.C1932.certificate_1934
  · exact FloquetConcreteChunk.C1932.certificate_1935
  · exact FloquetConcreteChunk.C1936.certificate_1936
  · exact FloquetConcreteChunk.C1936.certificate_1937
  · exact FloquetConcreteChunk.C1936.certificate_1938
  · exact FloquetConcreteChunk.C1936.certificate_1939
  · exact FloquetConcreteChunk.C1940.certificate_1940
  · exact FloquetConcreteChunk.C1940.certificate_1941
  · exact FloquetConcreteChunk.C1940.certificate_1942
  · exact FloquetConcreteChunk.C1940.certificate_1943
  · exact FloquetConcreteChunk.C1944.certificate_1944
  · exact FloquetConcreteChunk.C1944.certificate_1945
  · exact FloquetConcreteChunk.C1944.certificate_1946
  · exact FloquetConcreteChunk.C1944.certificate_1947
  · exact FloquetConcreteChunk.C1948.certificate_1948
  · exact FloquetConcreteChunk.C1948.certificate_1949

#print axioms FloquetWideShard.B1900.certs
end
end FloquetWideShard.B1900
end
