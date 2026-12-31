module
public import CenterBlock0350
import WideChunk0350
import WideChunk0352
import WideChunk0356
import WideChunk0360
import WideChunk0364
import WideChunk0368
import WideChunk0372
import WideChunk0376
import WideChunk0380
import WideChunk0384
import WideChunk0388
import WideChunk0392
import WideChunk0396

public section
namespace FloquetWideShard.B0350
open FloquetBridge FloquetV45 FloquetReturnData.Block0350
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C0350.certificate_0350
  · exact FloquetConcreteChunk.C0350.certificate_0351
  · exact FloquetConcreteChunk.C0352.certificate_0352
  · exact FloquetConcreteChunk.C0352.certificate_0353
  · exact FloquetConcreteChunk.C0352.certificate_0354
  · exact FloquetConcreteChunk.C0352.certificate_0355
  · exact FloquetConcreteChunk.C0356.certificate_0356
  · exact FloquetConcreteChunk.C0356.certificate_0357
  · exact FloquetConcreteChunk.C0356.certificate_0358
  · exact FloquetConcreteChunk.C0356.certificate_0359
  · exact FloquetConcreteChunk.C0360.certificate_0360
  · exact FloquetConcreteChunk.C0360.certificate_0361
  · exact FloquetConcreteChunk.C0360.certificate_0362
  · exact FloquetConcreteChunk.C0360.certificate_0363
  · exact FloquetConcreteChunk.C0364.certificate_0364
  · exact FloquetConcreteChunk.C0364.certificate_0365
  · exact FloquetConcreteChunk.C0364.certificate_0366
  · exact FloquetConcreteChunk.C0364.certificate_0367
  · exact FloquetConcreteChunk.C0368.certificate_0368
  · exact FloquetConcreteChunk.C0368.certificate_0369
  · exact FloquetConcreteChunk.C0368.certificate_0370
  · exact FloquetConcreteChunk.C0368.certificate_0371
  · exact FloquetConcreteChunk.C0372.certificate_0372
  · exact FloquetConcreteChunk.C0372.certificate_0373
  · exact FloquetConcreteChunk.C0372.certificate_0374
  · exact FloquetConcreteChunk.C0372.certificate_0375
  · exact FloquetConcreteChunk.C0376.certificate_0376
  · exact FloquetConcreteChunk.C0376.certificate_0377
  · exact FloquetConcreteChunk.C0376.certificate_0378
  · exact FloquetConcreteChunk.C0376.certificate_0379
  · exact FloquetConcreteChunk.C0380.certificate_0380
  · exact FloquetConcreteChunk.C0380.certificate_0381
  · exact FloquetConcreteChunk.C0380.certificate_0382
  · exact FloquetConcreteChunk.C0380.certificate_0383
  · exact FloquetConcreteChunk.C0384.certificate_0384
  · exact FloquetConcreteChunk.C0384.certificate_0385
  · exact FloquetConcreteChunk.C0384.certificate_0386
  · exact FloquetConcreteChunk.C0384.certificate_0387
  · exact FloquetConcreteChunk.C0388.certificate_0388
  · exact FloquetConcreteChunk.C0388.certificate_0389
  · exact FloquetConcreteChunk.C0388.certificate_0390
  · exact FloquetConcreteChunk.C0388.certificate_0391
  · exact FloquetConcreteChunk.C0392.certificate_0392
  · exact FloquetConcreteChunk.C0392.certificate_0393
  · exact FloquetConcreteChunk.C0392.certificate_0394
  · exact FloquetConcreteChunk.C0392.certificate_0395
  · exact FloquetConcreteChunk.C0396.certificate_0396
  · exact FloquetConcreteChunk.C0396.certificate_0397
  · exact FloquetConcreteChunk.C0396.certificate_0398
  · exact FloquetConcreteChunk.C0396.certificate_0399

#print axioms FloquetWideShard.B0350.certs
end
end FloquetWideShard.B0350
end
