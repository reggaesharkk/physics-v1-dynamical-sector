module
public import CenterBlock2300
import WideChunk2300
import WideChunk2304
import WideChunk2308
import WideChunk2312
import WideChunk2316
import WideChunk2320
import WideChunk2324
import WideChunk2328
import WideChunk2332
import WideChunk2336
import WideChunk2340
import WideChunk2344
import WideChunk2348

public section
namespace FloquetWideShard.B2300
open FloquetBridge FloquetV45 FloquetReturnData.Block2300
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C2300.certificate_2300
  · exact FloquetConcreteChunk.C2300.certificate_2301
  · exact FloquetConcreteChunk.C2300.certificate_2302
  · exact FloquetConcreteChunk.C2300.certificate_2303
  · exact FloquetConcreteChunk.C2304.certificate_2304
  · exact FloquetConcreteChunk.C2304.certificate_2305
  · exact FloquetConcreteChunk.C2304.certificate_2306
  · exact FloquetConcreteChunk.C2304.certificate_2307
  · exact FloquetConcreteChunk.C2308.certificate_2308
  · exact FloquetConcreteChunk.C2308.certificate_2309
  · exact FloquetConcreteChunk.C2308.certificate_2310
  · exact FloquetConcreteChunk.C2308.certificate_2311
  · exact FloquetConcreteChunk.C2312.certificate_2312
  · exact FloquetConcreteChunk.C2312.certificate_2313
  · exact FloquetConcreteChunk.C2312.certificate_2314
  · exact FloquetConcreteChunk.C2312.certificate_2315
  · exact FloquetConcreteChunk.C2316.certificate_2316
  · exact FloquetConcreteChunk.C2316.certificate_2317
  · exact FloquetConcreteChunk.C2316.certificate_2318
  · exact FloquetConcreteChunk.C2316.certificate_2319
  · exact FloquetConcreteChunk.C2320.certificate_2320
  · exact FloquetConcreteChunk.C2320.certificate_2321
  · exact FloquetConcreteChunk.C2320.certificate_2322
  · exact FloquetConcreteChunk.C2320.certificate_2323
  · exact FloquetConcreteChunk.C2324.certificate_2324
  · exact FloquetConcreteChunk.C2324.certificate_2325
  · exact FloquetConcreteChunk.C2324.certificate_2326
  · exact FloquetConcreteChunk.C2324.certificate_2327
  · exact FloquetConcreteChunk.C2328.certificate_2328
  · exact FloquetConcreteChunk.C2328.certificate_2329
  · exact FloquetConcreteChunk.C2328.certificate_2330
  · exact FloquetConcreteChunk.C2328.certificate_2331
  · exact FloquetConcreteChunk.C2332.certificate_2332
  · exact FloquetConcreteChunk.C2332.certificate_2333
  · exact FloquetConcreteChunk.C2332.certificate_2334
  · exact FloquetConcreteChunk.C2332.certificate_2335
  · exact FloquetConcreteChunk.C2336.certificate_2336
  · exact FloquetConcreteChunk.C2336.certificate_2337
  · exact FloquetConcreteChunk.C2336.certificate_2338
  · exact FloquetConcreteChunk.C2336.certificate_2339
  · exact FloquetConcreteChunk.C2340.certificate_2340
  · exact FloquetConcreteChunk.C2340.certificate_2341
  · exact FloquetConcreteChunk.C2340.certificate_2342
  · exact FloquetConcreteChunk.C2340.certificate_2343
  · exact FloquetConcreteChunk.C2344.certificate_2344
  · exact FloquetConcreteChunk.C2344.certificate_2345
  · exact FloquetConcreteChunk.C2344.certificate_2346
  · exact FloquetConcreteChunk.C2344.certificate_2347
  · exact FloquetConcreteChunk.C2348.certificate_2348
  · exact FloquetConcreteChunk.C2348.certificate_2349

#print axioms FloquetWideShard.B2300.certs
end
end FloquetWideShard.B2300
end
