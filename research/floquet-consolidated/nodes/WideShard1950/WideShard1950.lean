module
public import CenterBlock1950
import WideChunk1950
import WideChunk1952
import WideChunk1956
import WideChunk1960
import WideChunk1964
import WideChunk1968
import WideChunk1972
import WideChunk1976
import WideChunk1980
import WideChunk1984
import WideChunk1988
import WideChunk1992
import WideChunk1996

public section
namespace FloquetWideShard.B1950
open FloquetBridge FloquetV45 FloquetReturnData.Block1950
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C1950.certificate_1950
  · exact FloquetConcreteChunk.C1950.certificate_1951
  · exact FloquetConcreteChunk.C1952.certificate_1952
  · exact FloquetConcreteChunk.C1952.certificate_1953
  · exact FloquetConcreteChunk.C1952.certificate_1954
  · exact FloquetConcreteChunk.C1952.certificate_1955
  · exact FloquetConcreteChunk.C1956.certificate_1956
  · exact FloquetConcreteChunk.C1956.certificate_1957
  · exact FloquetConcreteChunk.C1956.certificate_1958
  · exact FloquetConcreteChunk.C1956.certificate_1959
  · exact FloquetConcreteChunk.C1960.certificate_1960
  · exact FloquetConcreteChunk.C1960.certificate_1961
  · exact FloquetConcreteChunk.C1960.certificate_1962
  · exact FloquetConcreteChunk.C1960.certificate_1963
  · exact FloquetConcreteChunk.C1964.certificate_1964
  · exact FloquetConcreteChunk.C1964.certificate_1965
  · exact FloquetConcreteChunk.C1964.certificate_1966
  · exact FloquetConcreteChunk.C1964.certificate_1967
  · exact FloquetConcreteChunk.C1968.certificate_1968
  · exact FloquetConcreteChunk.C1968.certificate_1969
  · exact FloquetConcreteChunk.C1968.certificate_1970
  · exact FloquetConcreteChunk.C1968.certificate_1971
  · exact FloquetConcreteChunk.C1972.certificate_1972
  · exact FloquetConcreteChunk.C1972.certificate_1973
  · exact FloquetConcreteChunk.C1972.certificate_1974
  · exact FloquetConcreteChunk.C1972.certificate_1975
  · exact FloquetConcreteChunk.C1976.certificate_1976
  · exact FloquetConcreteChunk.C1976.certificate_1977
  · exact FloquetConcreteChunk.C1976.certificate_1978
  · exact FloquetConcreteChunk.C1976.certificate_1979
  · exact FloquetConcreteChunk.C1980.certificate_1980
  · exact FloquetConcreteChunk.C1980.certificate_1981
  · exact FloquetConcreteChunk.C1980.certificate_1982
  · exact FloquetConcreteChunk.C1980.certificate_1983
  · exact FloquetConcreteChunk.C1984.certificate_1984
  · exact FloquetConcreteChunk.C1984.certificate_1985
  · exact FloquetConcreteChunk.C1984.certificate_1986
  · exact FloquetConcreteChunk.C1984.certificate_1987
  · exact FloquetConcreteChunk.C1988.certificate_1988
  · exact FloquetConcreteChunk.C1988.certificate_1989
  · exact FloquetConcreteChunk.C1988.certificate_1990
  · exact FloquetConcreteChunk.C1988.certificate_1991
  · exact FloquetConcreteChunk.C1992.certificate_1992
  · exact FloquetConcreteChunk.C1992.certificate_1993
  · exact FloquetConcreteChunk.C1992.certificate_1994
  · exact FloquetConcreteChunk.C1992.certificate_1995
  · exact FloquetConcreteChunk.C1996.certificate_1996
  · exact FloquetConcreteChunk.C1996.certificate_1997
  · exact FloquetConcreteChunk.C1996.certificate_1998
  · exact FloquetConcreteChunk.C1996.certificate_1999

#print axioms FloquetWideShard.B1950.certs
end
end FloquetWideShard.B1950
end
