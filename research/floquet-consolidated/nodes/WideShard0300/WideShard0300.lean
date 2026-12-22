module
public import CenterBlock0300
import WideChunk0300
import WideChunk0304
import WideChunk0308
import WideChunk0312
import WideChunk0316
import WideChunk0320
import WideChunk0324
import WideChunk0328
import WideChunk0332
import WideChunk0336
import WideChunk0340
import WideChunk0344
import WideChunk0348

public section
namespace FloquetWideShard.B0300
open FloquetBridge FloquetV45 FloquetReturnData.Block0300
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C0300.certificate_0300
  · exact FloquetConcreteChunk.C0300.certificate_0301
  · exact FloquetConcreteChunk.C0300.certificate_0302
  · exact FloquetConcreteChunk.C0300.certificate_0303
  · exact FloquetConcreteChunk.C0304.certificate_0304
  · exact FloquetConcreteChunk.C0304.certificate_0305
  · exact FloquetConcreteChunk.C0304.certificate_0306
  · exact FloquetConcreteChunk.C0304.certificate_0307
  · exact FloquetConcreteChunk.C0308.certificate_0308
  · exact FloquetConcreteChunk.C0308.certificate_0309
  · exact FloquetConcreteChunk.C0308.certificate_0310
  · exact FloquetConcreteChunk.C0308.certificate_0311
  · exact FloquetConcreteChunk.C0312.certificate_0312
  · exact FloquetConcreteChunk.C0312.certificate_0313
  · exact FloquetConcreteChunk.C0312.certificate_0314
  · exact FloquetConcreteChunk.C0312.certificate_0315
  · exact FloquetConcreteChunk.C0316.certificate_0316
  · exact FloquetConcreteChunk.C0316.certificate_0317
  · exact FloquetConcreteChunk.C0316.certificate_0318
  · exact FloquetConcreteChunk.C0316.certificate_0319
  · exact FloquetConcreteChunk.C0320.certificate_0320
  · exact FloquetConcreteChunk.C0320.certificate_0321
  · exact FloquetConcreteChunk.C0320.certificate_0322
  · exact FloquetConcreteChunk.C0320.certificate_0323
  · exact FloquetConcreteChunk.C0324.certificate_0324
  · exact FloquetConcreteChunk.C0324.certificate_0325
  · exact FloquetConcreteChunk.C0324.certificate_0326
  · exact FloquetConcreteChunk.C0324.certificate_0327
  · exact FloquetConcreteChunk.C0328.certificate_0328
  · exact FloquetConcreteChunk.C0328.certificate_0329
  · exact FloquetConcreteChunk.C0328.certificate_0330
  · exact FloquetConcreteChunk.C0328.certificate_0331
  · exact FloquetConcreteChunk.C0332.certificate_0332
  · exact FloquetConcreteChunk.C0332.certificate_0333
  · exact FloquetConcreteChunk.C0332.certificate_0334
  · exact FloquetConcreteChunk.C0332.certificate_0335
  · exact FloquetConcreteChunk.C0336.certificate_0336
  · exact FloquetConcreteChunk.C0336.certificate_0337
  · exact FloquetConcreteChunk.C0336.certificate_0338
  · exact FloquetConcreteChunk.C0336.certificate_0339
  · exact FloquetConcreteChunk.C0340.certificate_0340
  · exact FloquetConcreteChunk.C0340.certificate_0341
  · exact FloquetConcreteChunk.C0340.certificate_0342
  · exact FloquetConcreteChunk.C0340.certificate_0343
  · exact FloquetConcreteChunk.C0344.certificate_0344
  · exact FloquetConcreteChunk.C0344.certificate_0345
  · exact FloquetConcreteChunk.C0344.certificate_0346
  · exact FloquetConcreteChunk.C0344.certificate_0347
  · exact FloquetConcreteChunk.C0348.certificate_0348
  · exact FloquetConcreteChunk.C0348.certificate_0349

#print axioms FloquetWideShard.B0300.certs
end
end FloquetWideShard.B0300
end
