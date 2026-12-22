module
public import CenterBlock2200
import WideChunk2200
import WideChunk2204
import WideChunk2208
import WideChunk2212
import WideChunk2216
import WideChunk2220
import WideChunk2224
import WideChunk2228
import WideChunk2232
import WideChunk2236
import WideChunk2240
import WideChunk2244
import WideChunk2248

public section
namespace FloquetWideShard.B2200
open FloquetBridge FloquetV45 FloquetReturnData.Block2200
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C2200.certificate_2200
  · exact FloquetConcreteChunk.C2200.certificate_2201
  · exact FloquetConcreteChunk.C2200.certificate_2202
  · exact FloquetConcreteChunk.C2200.certificate_2203
  · exact FloquetConcreteChunk.C2204.certificate_2204
  · exact FloquetConcreteChunk.C2204.certificate_2205
  · exact FloquetConcreteChunk.C2204.certificate_2206
  · exact FloquetConcreteChunk.C2204.certificate_2207
  · exact FloquetConcreteChunk.C2208.certificate_2208
  · exact FloquetConcreteChunk.C2208.certificate_2209
  · exact FloquetConcreteChunk.C2208.certificate_2210
  · exact FloquetConcreteChunk.C2208.certificate_2211
  · exact FloquetConcreteChunk.C2212.certificate_2212
  · exact FloquetConcreteChunk.C2212.certificate_2213
  · exact FloquetConcreteChunk.C2212.certificate_2214
  · exact FloquetConcreteChunk.C2212.certificate_2215
  · exact FloquetConcreteChunk.C2216.certificate_2216
  · exact FloquetConcreteChunk.C2216.certificate_2217
  · exact FloquetConcreteChunk.C2216.certificate_2218
  · exact FloquetConcreteChunk.C2216.certificate_2219
  · exact FloquetConcreteChunk.C2220.certificate_2220
  · exact FloquetConcreteChunk.C2220.certificate_2221
  · exact FloquetConcreteChunk.C2220.certificate_2222
  · exact FloquetConcreteChunk.C2220.certificate_2223
  · exact FloquetConcreteChunk.C2224.certificate_2224
  · exact FloquetConcreteChunk.C2224.certificate_2225
  · exact FloquetConcreteChunk.C2224.certificate_2226
  · exact FloquetConcreteChunk.C2224.certificate_2227
  · exact FloquetConcreteChunk.C2228.certificate_2228
  · exact FloquetConcreteChunk.C2228.certificate_2229
  · exact FloquetConcreteChunk.C2228.certificate_2230
  · exact FloquetConcreteChunk.C2228.certificate_2231
  · exact FloquetConcreteChunk.C2232.certificate_2232
  · exact FloquetConcreteChunk.C2232.certificate_2233
  · exact FloquetConcreteChunk.C2232.certificate_2234
  · exact FloquetConcreteChunk.C2232.certificate_2235
  · exact FloquetConcreteChunk.C2236.certificate_2236
  · exact FloquetConcreteChunk.C2236.certificate_2237
  · exact FloquetConcreteChunk.C2236.certificate_2238
  · exact FloquetConcreteChunk.C2236.certificate_2239
  · exact FloquetConcreteChunk.C2240.certificate_2240
  · exact FloquetConcreteChunk.C2240.certificate_2241
  · exact FloquetConcreteChunk.C2240.certificate_2242
  · exact FloquetConcreteChunk.C2240.certificate_2243
  · exact FloquetConcreteChunk.C2244.certificate_2244
  · exact FloquetConcreteChunk.C2244.certificate_2245
  · exact FloquetConcreteChunk.C2244.certificate_2246
  · exact FloquetConcreteChunk.C2244.certificate_2247
  · exact FloquetConcreteChunk.C2248.certificate_2248
  · exact FloquetConcreteChunk.C2248.certificate_2249

#print axioms FloquetWideShard.B2200.certs
end
end FloquetWideShard.B2200
end
