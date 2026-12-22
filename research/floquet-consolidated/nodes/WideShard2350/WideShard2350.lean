module
public import CenterBlock2350
import WideChunk2350
import WideChunk2352
import WideChunk2356
import WideChunk2360
import WideChunk2364
import WideChunk2368
import WideChunk2372
import WideChunk2376
import WideChunk2380
import WideChunk2384
import WideChunk2388
import WideChunk2392
import Single2396
import Single2397
import Single2398
import Single2399

public section
namespace FloquetWideShard.B2350
open FloquetBridge FloquetV45 FloquetReturnData.Block2350
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C2350.certificate_2350
  · exact FloquetConcreteChunk.C2350.certificate_2351
  · exact FloquetConcreteChunk.C2352.certificate_2352
  · exact FloquetConcreteChunk.C2352.certificate_2353
  · exact FloquetConcreteChunk.C2352.certificate_2354
  · exact FloquetConcreteChunk.C2352.certificate_2355
  · exact FloquetConcreteChunk.C2356.certificate_2356
  · exact FloquetConcreteChunk.C2356.certificate_2357
  · exact FloquetConcreteChunk.C2356.certificate_2358
  · exact FloquetConcreteChunk.C2356.certificate_2359
  · exact FloquetConcreteChunk.C2360.certificate_2360
  · exact FloquetConcreteChunk.C2360.certificate_2361
  · exact FloquetConcreteChunk.C2360.certificate_2362
  · exact FloquetConcreteChunk.C2360.certificate_2363
  · exact FloquetConcreteChunk.C2364.certificate_2364
  · exact FloquetConcreteChunk.C2364.certificate_2365
  · exact FloquetConcreteChunk.C2364.certificate_2366
  · exact FloquetConcreteChunk.C2364.certificate_2367
  · exact FloquetConcreteChunk.C2368.certificate_2368
  · exact FloquetConcreteChunk.C2368.certificate_2369
  · exact FloquetConcreteChunk.C2368.certificate_2370
  · exact FloquetConcreteChunk.C2368.certificate_2371
  · exact FloquetConcreteChunk.C2372.certificate_2372
  · exact FloquetConcreteChunk.C2372.certificate_2373
  · exact FloquetConcreteChunk.C2372.certificate_2374
  · exact FloquetConcreteChunk.C2372.certificate_2375
  · exact FloquetConcreteChunk.C2376.certificate_2376
  · exact FloquetConcreteChunk.C2376.certificate_2377
  · exact FloquetConcreteChunk.C2376.certificate_2378
  · exact FloquetConcreteChunk.C2376.certificate_2379
  · exact FloquetConcreteChunk.C2380.certificate_2380
  · exact FloquetConcreteChunk.C2380.certificate_2381
  · exact FloquetConcreteChunk.C2380.certificate_2382
  · exact FloquetConcreteChunk.C2380.certificate_2383
  · exact FloquetConcreteChunk.C2384.certificate_2384
  · exact FloquetConcreteChunk.C2384.certificate_2385
  · exact FloquetConcreteChunk.C2384.certificate_2386
  · exact FloquetConcreteChunk.C2384.certificate_2387
  · exact FloquetConcreteChunk.C2388.certificate_2388
  · exact FloquetConcreteChunk.C2388.certificate_2389
  · exact FloquetConcreteChunk.C2388.certificate_2390
  · exact FloquetConcreteChunk.C2388.certificate_2391
  · exact FloquetConcreteChunk.C2392.certificate_2392
  · exact FloquetConcreteChunk.C2392.certificate_2393
  · exact FloquetConcreteChunk.C2392.certificate_2394
  · exact FloquetConcreteChunk.C2392.certificate_2395
  · exact FloquetConcreteChunk.C2396.certificate_2396
  · exact FloquetConcreteChunk.C2397.certificate_2397
  · exact FloquetConcreteChunk.C2398.certificate_2398
  · exact FloquetConcreteChunk.C2399.certificate_2399

#print axioms FloquetWideShard.B2350.certs
end
end FloquetWideShard.B2350
end
