module
public import CenterBlock0400
import WideChunk0400
import WideChunk0404
import WideChunk0408
import WideChunk0412
import WideChunk0416
import WideChunk0420
import WideChunk0424
import WideChunk0428
import WideChunk0432
import WideChunk0436
import WideChunk0440
import WideChunk0444
import WideChunk0448

public section
namespace FloquetWideShard.B0400
open FloquetBridge FloquetV45 FloquetReturnData.Block0400
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C0400.certificate_0400
  · exact FloquetConcreteChunk.C0400.certificate_0401
  · exact FloquetConcreteChunk.C0400.certificate_0402
  · exact FloquetConcreteChunk.C0400.certificate_0403
  · exact FloquetConcreteChunk.C0404.certificate_0404
  · exact FloquetConcreteChunk.C0404.certificate_0405
  · exact FloquetConcreteChunk.C0404.certificate_0406
  · exact FloquetConcreteChunk.C0404.certificate_0407
  · exact FloquetConcreteChunk.C0408.certificate_0408
  · exact FloquetConcreteChunk.C0408.certificate_0409
  · exact FloquetConcreteChunk.C0408.certificate_0410
  · exact FloquetConcreteChunk.C0408.certificate_0411
  · exact FloquetConcreteChunk.C0412.certificate_0412
  · exact FloquetConcreteChunk.C0412.certificate_0413
  · exact FloquetConcreteChunk.C0412.certificate_0414
  · exact FloquetConcreteChunk.C0412.certificate_0415
  · exact FloquetConcreteChunk.C0416.certificate_0416
  · exact FloquetConcreteChunk.C0416.certificate_0417
  · exact FloquetConcreteChunk.C0416.certificate_0418
  · exact FloquetConcreteChunk.C0416.certificate_0419
  · exact FloquetConcreteChunk.C0420.certificate_0420
  · exact FloquetConcreteChunk.C0420.certificate_0421
  · exact FloquetConcreteChunk.C0420.certificate_0422
  · exact FloquetConcreteChunk.C0420.certificate_0423
  · exact FloquetConcreteChunk.C0424.certificate_0424
  · exact FloquetConcreteChunk.C0424.certificate_0425
  · exact FloquetConcreteChunk.C0424.certificate_0426
  · exact FloquetConcreteChunk.C0424.certificate_0427
  · exact FloquetConcreteChunk.C0428.certificate_0428
  · exact FloquetConcreteChunk.C0428.certificate_0429
  · exact FloquetConcreteChunk.C0428.certificate_0430
  · exact FloquetConcreteChunk.C0428.certificate_0431
  · exact FloquetConcreteChunk.C0432.certificate_0432
  · exact FloquetConcreteChunk.C0432.certificate_0433
  · exact FloquetConcreteChunk.C0432.certificate_0434
  · exact FloquetConcreteChunk.C0432.certificate_0435
  · exact FloquetConcreteChunk.C0436.certificate_0436
  · exact FloquetConcreteChunk.C0436.certificate_0437
  · exact FloquetConcreteChunk.C0436.certificate_0438
  · exact FloquetConcreteChunk.C0436.certificate_0439
  · exact FloquetConcreteChunk.C0440.certificate_0440
  · exact FloquetConcreteChunk.C0440.certificate_0441
  · exact FloquetConcreteChunk.C0440.certificate_0442
  · exact FloquetConcreteChunk.C0440.certificate_0443
  · exact FloquetConcreteChunk.C0444.certificate_0444
  · exact FloquetConcreteChunk.C0444.certificate_0445
  · exact FloquetConcreteChunk.C0444.certificate_0446
  · exact FloquetConcreteChunk.C0444.certificate_0447
  · exact FloquetConcreteChunk.C0448.certificate_0448
  · exact FloquetConcreteChunk.C0448.certificate_0449

#print axioms FloquetWideShard.B0400.certs
end
end FloquetWideShard.B0400
end
