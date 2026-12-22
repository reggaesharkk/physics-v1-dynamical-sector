module
public import CenterBlock2100
import WideChunk2100
import WideChunk2104
import WideChunk2108
import WideChunk2112
import WideChunk2116
import WideChunk2120
import WideChunk2124
import WideChunk2128
import WideChunk2132
import WideChunk2136
import WideChunk2140
import WideChunk2144
import WideChunk2148

public section
namespace FloquetWideShard.B2100
open FloquetBridge FloquetV45 FloquetReturnData.Block2100
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C2100.certificate_2100
  · exact FloquetConcreteChunk.C2100.certificate_2101
  · exact FloquetConcreteChunk.C2100.certificate_2102
  · exact FloquetConcreteChunk.C2100.certificate_2103
  · exact FloquetConcreteChunk.C2104.certificate_2104
  · exact FloquetConcreteChunk.C2104.certificate_2105
  · exact FloquetConcreteChunk.C2104.certificate_2106
  · exact FloquetConcreteChunk.C2104.certificate_2107
  · exact FloquetConcreteChunk.C2108.certificate_2108
  · exact FloquetConcreteChunk.C2108.certificate_2109
  · exact FloquetConcreteChunk.C2108.certificate_2110
  · exact FloquetConcreteChunk.C2108.certificate_2111
  · exact FloquetConcreteChunk.C2112.certificate_2112
  · exact FloquetConcreteChunk.C2112.certificate_2113
  · exact FloquetConcreteChunk.C2112.certificate_2114
  · exact FloquetConcreteChunk.C2112.certificate_2115
  · exact FloquetConcreteChunk.C2116.certificate_2116
  · exact FloquetConcreteChunk.C2116.certificate_2117
  · exact FloquetConcreteChunk.C2116.certificate_2118
  · exact FloquetConcreteChunk.C2116.certificate_2119
  · exact FloquetConcreteChunk.C2120.certificate_2120
  · exact FloquetConcreteChunk.C2120.certificate_2121
  · exact FloquetConcreteChunk.C2120.certificate_2122
  · exact FloquetConcreteChunk.C2120.certificate_2123
  · exact FloquetConcreteChunk.C2124.certificate_2124
  · exact FloquetConcreteChunk.C2124.certificate_2125
  · exact FloquetConcreteChunk.C2124.certificate_2126
  · exact FloquetConcreteChunk.C2124.certificate_2127
  · exact FloquetConcreteChunk.C2128.certificate_2128
  · exact FloquetConcreteChunk.C2128.certificate_2129
  · exact FloquetConcreteChunk.C2128.certificate_2130
  · exact FloquetConcreteChunk.C2128.certificate_2131
  · exact FloquetConcreteChunk.C2132.certificate_2132
  · exact FloquetConcreteChunk.C2132.certificate_2133
  · exact FloquetConcreteChunk.C2132.certificate_2134
  · exact FloquetConcreteChunk.C2132.certificate_2135
  · exact FloquetConcreteChunk.C2136.certificate_2136
  · exact FloquetConcreteChunk.C2136.certificate_2137
  · exact FloquetConcreteChunk.C2136.certificate_2138
  · exact FloquetConcreteChunk.C2136.certificate_2139
  · exact FloquetConcreteChunk.C2140.certificate_2140
  · exact FloquetConcreteChunk.C2140.certificate_2141
  · exact FloquetConcreteChunk.C2140.certificate_2142
  · exact FloquetConcreteChunk.C2140.certificate_2143
  · exact FloquetConcreteChunk.C2144.certificate_2144
  · exact FloquetConcreteChunk.C2144.certificate_2145
  · exact FloquetConcreteChunk.C2144.certificate_2146
  · exact FloquetConcreteChunk.C2144.certificate_2147
  · exact FloquetConcreteChunk.C2148.certificate_2148
  · exact FloquetConcreteChunk.C2148.certificate_2149

#print axioms FloquetWideShard.B2100.certs
end
end FloquetWideShard.B2100
end
