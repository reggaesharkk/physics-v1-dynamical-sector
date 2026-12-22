module
public import CenterBlock2050
import WideChunk2050
import WideChunk2052
import WideChunk2056
import WideChunk2060
import WideChunk2064
import WideChunk2068
import WideChunk2072
import WideChunk2076
import WideChunk2080
import WideChunk2084
import WideChunk2088
import WideChunk2092
import WideChunk2096

public section
namespace FloquetWideShard.B2050
open FloquetBridge FloquetV45 FloquetReturnData.Block2050
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C2050.certificate_2050
  · exact FloquetConcreteChunk.C2050.certificate_2051
  · exact FloquetConcreteChunk.C2052.certificate_2052
  · exact FloquetConcreteChunk.C2052.certificate_2053
  · exact FloquetConcreteChunk.C2052.certificate_2054
  · exact FloquetConcreteChunk.C2052.certificate_2055
  · exact FloquetConcreteChunk.C2056.certificate_2056
  · exact FloquetConcreteChunk.C2056.certificate_2057
  · exact FloquetConcreteChunk.C2056.certificate_2058
  · exact FloquetConcreteChunk.C2056.certificate_2059
  · exact FloquetConcreteChunk.C2060.certificate_2060
  · exact FloquetConcreteChunk.C2060.certificate_2061
  · exact FloquetConcreteChunk.C2060.certificate_2062
  · exact FloquetConcreteChunk.C2060.certificate_2063
  · exact FloquetConcreteChunk.C2064.certificate_2064
  · exact FloquetConcreteChunk.C2064.certificate_2065
  · exact FloquetConcreteChunk.C2064.certificate_2066
  · exact FloquetConcreteChunk.C2064.certificate_2067
  · exact FloquetConcreteChunk.C2068.certificate_2068
  · exact FloquetConcreteChunk.C2068.certificate_2069
  · exact FloquetConcreteChunk.C2068.certificate_2070
  · exact FloquetConcreteChunk.C2068.certificate_2071
  · exact FloquetConcreteChunk.C2072.certificate_2072
  · exact FloquetConcreteChunk.C2072.certificate_2073
  · exact FloquetConcreteChunk.C2072.certificate_2074
  · exact FloquetConcreteChunk.C2072.certificate_2075
  · exact FloquetConcreteChunk.C2076.certificate_2076
  · exact FloquetConcreteChunk.C2076.certificate_2077
  · exact FloquetConcreteChunk.C2076.certificate_2078
  · exact FloquetConcreteChunk.C2076.certificate_2079
  · exact FloquetConcreteChunk.C2080.certificate_2080
  · exact FloquetConcreteChunk.C2080.certificate_2081
  · exact FloquetConcreteChunk.C2080.certificate_2082
  · exact FloquetConcreteChunk.C2080.certificate_2083
  · exact FloquetConcreteChunk.C2084.certificate_2084
  · exact FloquetConcreteChunk.C2084.certificate_2085
  · exact FloquetConcreteChunk.C2084.certificate_2086
  · exact FloquetConcreteChunk.C2084.certificate_2087
  · exact FloquetConcreteChunk.C2088.certificate_2088
  · exact FloquetConcreteChunk.C2088.certificate_2089
  · exact FloquetConcreteChunk.C2088.certificate_2090
  · exact FloquetConcreteChunk.C2088.certificate_2091
  · exact FloquetConcreteChunk.C2092.certificate_2092
  · exact FloquetConcreteChunk.C2092.certificate_2093
  · exact FloquetConcreteChunk.C2092.certificate_2094
  · exact FloquetConcreteChunk.C2092.certificate_2095
  · exact FloquetConcreteChunk.C2096.certificate_2096
  · exact FloquetConcreteChunk.C2096.certificate_2097
  · exact FloquetConcreteChunk.C2096.certificate_2098
  · exact FloquetConcreteChunk.C2096.certificate_2099

#print axioms FloquetWideShard.B2050.certs
end
end FloquetWideShard.B2050
end
