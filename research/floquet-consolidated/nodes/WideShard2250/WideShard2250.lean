module
public import CenterBlock2250
import WideChunk2250
import WideChunk2252
import WideChunk2256
import WideChunk2260
import WideChunk2264
import WideChunk2268
import WideChunk2272
import WideChunk2276
import WideChunk2280
import WideChunk2284
import WideChunk2288
import WideChunk2292
import WideChunk2296

public section
namespace FloquetWideShard.B2250
open FloquetBridge FloquetV45 FloquetReturnData.Block2250
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C2250.certificate_2250
  · exact FloquetConcreteChunk.C2250.certificate_2251
  · exact FloquetConcreteChunk.C2252.certificate_2252
  · exact FloquetConcreteChunk.C2252.certificate_2253
  · exact FloquetConcreteChunk.C2252.certificate_2254
  · exact FloquetConcreteChunk.C2252.certificate_2255
  · exact FloquetConcreteChunk.C2256.certificate_2256
  · exact FloquetConcreteChunk.C2256.certificate_2257
  · exact FloquetConcreteChunk.C2256.certificate_2258
  · exact FloquetConcreteChunk.C2256.certificate_2259
  · exact FloquetConcreteChunk.C2260.certificate_2260
  · exact FloquetConcreteChunk.C2260.certificate_2261
  · exact FloquetConcreteChunk.C2260.certificate_2262
  · exact FloquetConcreteChunk.C2260.certificate_2263
  · exact FloquetConcreteChunk.C2264.certificate_2264
  · exact FloquetConcreteChunk.C2264.certificate_2265
  · exact FloquetConcreteChunk.C2264.certificate_2266
  · exact FloquetConcreteChunk.C2264.certificate_2267
  · exact FloquetConcreteChunk.C2268.certificate_2268
  · exact FloquetConcreteChunk.C2268.certificate_2269
  · exact FloquetConcreteChunk.C2268.certificate_2270
  · exact FloquetConcreteChunk.C2268.certificate_2271
  · exact FloquetConcreteChunk.C2272.certificate_2272
  · exact FloquetConcreteChunk.C2272.certificate_2273
  · exact FloquetConcreteChunk.C2272.certificate_2274
  · exact FloquetConcreteChunk.C2272.certificate_2275
  · exact FloquetConcreteChunk.C2276.certificate_2276
  · exact FloquetConcreteChunk.C2276.certificate_2277
  · exact FloquetConcreteChunk.C2276.certificate_2278
  · exact FloquetConcreteChunk.C2276.certificate_2279
  · exact FloquetConcreteChunk.C2280.certificate_2280
  · exact FloquetConcreteChunk.C2280.certificate_2281
  · exact FloquetConcreteChunk.C2280.certificate_2282
  · exact FloquetConcreteChunk.C2280.certificate_2283
  · exact FloquetConcreteChunk.C2284.certificate_2284
  · exact FloquetConcreteChunk.C2284.certificate_2285
  · exact FloquetConcreteChunk.C2284.certificate_2286
  · exact FloquetConcreteChunk.C2284.certificate_2287
  · exact FloquetConcreteChunk.C2288.certificate_2288
  · exact FloquetConcreteChunk.C2288.certificate_2289
  · exact FloquetConcreteChunk.C2288.certificate_2290
  · exact FloquetConcreteChunk.C2288.certificate_2291
  · exact FloquetConcreteChunk.C2292.certificate_2292
  · exact FloquetConcreteChunk.C2292.certificate_2293
  · exact FloquetConcreteChunk.C2292.certificate_2294
  · exact FloquetConcreteChunk.C2292.certificate_2295
  · exact FloquetConcreteChunk.C2296.certificate_2296
  · exact FloquetConcreteChunk.C2296.certificate_2297
  · exact FloquetConcreteChunk.C2296.certificate_2298
  · exact FloquetConcreteChunk.C2296.certificate_2299

#print axioms FloquetWideShard.B2250.certs
end
end FloquetWideShard.B2250
end
