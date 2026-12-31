module
public import CenterBlock2150
import WideChunk2150
import WideChunk2152
import WideChunk2156
import WideChunk2160
import WideChunk2164
import WideChunk2168
import WideChunk2172
import WideChunk2176
import WideChunk2180
import WideChunk2184
import WideChunk2188
import WideChunk2192
import WideChunk2196

public section
namespace FloquetWideShard.B2150
open FloquetBridge FloquetV45 FloquetReturnData.Block2150
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C2150.certificate_2150
  · exact FloquetConcreteChunk.C2150.certificate_2151
  · exact FloquetConcreteChunk.C2152.certificate_2152
  · exact FloquetConcreteChunk.C2152.certificate_2153
  · exact FloquetConcreteChunk.C2152.certificate_2154
  · exact FloquetConcreteChunk.C2152.certificate_2155
  · exact FloquetConcreteChunk.C2156.certificate_2156
  · exact FloquetConcreteChunk.C2156.certificate_2157
  · exact FloquetConcreteChunk.C2156.certificate_2158
  · exact FloquetConcreteChunk.C2156.certificate_2159
  · exact FloquetConcreteChunk.C2160.certificate_2160
  · exact FloquetConcreteChunk.C2160.certificate_2161
  · exact FloquetConcreteChunk.C2160.certificate_2162
  · exact FloquetConcreteChunk.C2160.certificate_2163
  · exact FloquetConcreteChunk.C2164.certificate_2164
  · exact FloquetConcreteChunk.C2164.certificate_2165
  · exact FloquetConcreteChunk.C2164.certificate_2166
  · exact FloquetConcreteChunk.C2164.certificate_2167
  · exact FloquetConcreteChunk.C2168.certificate_2168
  · exact FloquetConcreteChunk.C2168.certificate_2169
  · exact FloquetConcreteChunk.C2168.certificate_2170
  · exact FloquetConcreteChunk.C2168.certificate_2171
  · exact FloquetConcreteChunk.C2172.certificate_2172
  · exact FloquetConcreteChunk.C2172.certificate_2173
  · exact FloquetConcreteChunk.C2172.certificate_2174
  · exact FloquetConcreteChunk.C2172.certificate_2175
  · exact FloquetConcreteChunk.C2176.certificate_2176
  · exact FloquetConcreteChunk.C2176.certificate_2177
  · exact FloquetConcreteChunk.C2176.certificate_2178
  · exact FloquetConcreteChunk.C2176.certificate_2179
  · exact FloquetConcreteChunk.C2180.certificate_2180
  · exact FloquetConcreteChunk.C2180.certificate_2181
  · exact FloquetConcreteChunk.C2180.certificate_2182
  · exact FloquetConcreteChunk.C2180.certificate_2183
  · exact FloquetConcreteChunk.C2184.certificate_2184
  · exact FloquetConcreteChunk.C2184.certificate_2185
  · exact FloquetConcreteChunk.C2184.certificate_2186
  · exact FloquetConcreteChunk.C2184.certificate_2187
  · exact FloquetConcreteChunk.C2188.certificate_2188
  · exact FloquetConcreteChunk.C2188.certificate_2189
  · exact FloquetConcreteChunk.C2188.certificate_2190
  · exact FloquetConcreteChunk.C2188.certificate_2191
  · exact FloquetConcreteChunk.C2192.certificate_2192
  · exact FloquetConcreteChunk.C2192.certificate_2193
  · exact FloquetConcreteChunk.C2192.certificate_2194
  · exact FloquetConcreteChunk.C2192.certificate_2195
  · exact FloquetConcreteChunk.C2196.certificate_2196
  · exact FloquetConcreteChunk.C2196.certificate_2197
  · exact FloquetConcreteChunk.C2196.certificate_2198
  · exact FloquetConcreteChunk.C2196.certificate_2199

#print axioms FloquetWideShard.B2150.certs
end
end FloquetWideShard.B2150
end
