module
public import CenterBlock0450
import WideChunk0450
import WideChunk0452
import WideChunk0456
import WideChunk0460
import WideChunk0464
import WideChunk0468
import WideChunk0472
import WideChunk0476
import WideChunk0480
import WideChunk0484
import WideChunk0488
import WideChunk0492
import WideChunk0496

public section
namespace FloquetWideShard.B0450
open FloquetBridge FloquetV45 FloquetReturnData.Block0450
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C0450.certificate_0450
  · exact FloquetConcreteChunk.C0450.certificate_0451
  · exact FloquetConcreteChunk.C0452.certificate_0452
  · exact FloquetConcreteChunk.C0452.certificate_0453
  · exact FloquetConcreteChunk.C0452.certificate_0454
  · exact FloquetConcreteChunk.C0452.certificate_0455
  · exact FloquetConcreteChunk.C0456.certificate_0456
  · exact FloquetConcreteChunk.C0456.certificate_0457
  · exact FloquetConcreteChunk.C0456.certificate_0458
  · exact FloquetConcreteChunk.C0456.certificate_0459
  · exact FloquetConcreteChunk.C0460.certificate_0460
  · exact FloquetConcreteChunk.C0460.certificate_0461
  · exact FloquetConcreteChunk.C0460.certificate_0462
  · exact FloquetConcreteChunk.C0460.certificate_0463
  · exact FloquetConcreteChunk.C0464.certificate_0464
  · exact FloquetConcreteChunk.C0464.certificate_0465
  · exact FloquetConcreteChunk.C0464.certificate_0466
  · exact FloquetConcreteChunk.C0464.certificate_0467
  · exact FloquetConcreteChunk.C0468.certificate_0468
  · exact FloquetConcreteChunk.C0468.certificate_0469
  · exact FloquetConcreteChunk.C0468.certificate_0470
  · exact FloquetConcreteChunk.C0468.certificate_0471
  · exact FloquetConcreteChunk.C0472.certificate_0472
  · exact FloquetConcreteChunk.C0472.certificate_0473
  · exact FloquetConcreteChunk.C0472.certificate_0474
  · exact FloquetConcreteChunk.C0472.certificate_0475
  · exact FloquetConcreteChunk.C0476.certificate_0476
  · exact FloquetConcreteChunk.C0476.certificate_0477
  · exact FloquetConcreteChunk.C0476.certificate_0478
  · exact FloquetConcreteChunk.C0476.certificate_0479
  · exact FloquetConcreteChunk.C0480.certificate_0480
  · exact FloquetConcreteChunk.C0480.certificate_0481
  · exact FloquetConcreteChunk.C0480.certificate_0482
  · exact FloquetConcreteChunk.C0480.certificate_0483
  · exact FloquetConcreteChunk.C0484.certificate_0484
  · exact FloquetConcreteChunk.C0484.certificate_0485
  · exact FloquetConcreteChunk.C0484.certificate_0486
  · exact FloquetConcreteChunk.C0484.certificate_0487
  · exact FloquetConcreteChunk.C0488.certificate_0488
  · exact FloquetConcreteChunk.C0488.certificate_0489
  · exact FloquetConcreteChunk.C0488.certificate_0490
  · exact FloquetConcreteChunk.C0488.certificate_0491
  · exact FloquetConcreteChunk.C0492.certificate_0492
  · exact FloquetConcreteChunk.C0492.certificate_0493
  · exact FloquetConcreteChunk.C0492.certificate_0494
  · exact FloquetConcreteChunk.C0492.certificate_0495
  · exact FloquetConcreteChunk.C0496.certificate_0496
  · exact FloquetConcreteChunk.C0496.certificate_0497
  · exact FloquetConcreteChunk.C0496.certificate_0498
  · exact FloquetConcreteChunk.C0496.certificate_0499

#print axioms FloquetWideShard.B0450.certs
end
end FloquetWideShard.B0450
end
