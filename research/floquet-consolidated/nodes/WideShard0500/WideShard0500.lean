module
public import CenterBlock0500
import WideChunk0500
import WideChunk0504
import WideChunk0508
import WideChunk0512
import WideChunk0516
import WideChunk0520
import WideChunk0524
import WideChunk0528
import WideChunk0532
import WideChunk0536
import WideChunk0540
import WideChunk0544
import WideChunk0548

public section
namespace FloquetWideShard.B0500
open FloquetBridge FloquetV45 FloquetReturnData.Block0500
noncomputable section
set_option maxHeartbeats 20000000

def certs : ∀ i < 50, StepCertificate (steps i).X (frames i).C
    (steps i).E (steps i).U nominalTime := by
  intro i hi
  interval_cases i
  · exact FloquetConcreteChunk.C0500.certificate_0500
  · exact FloquetConcreteChunk.C0500.certificate_0501
  · exact FloquetConcreteChunk.C0500.certificate_0502
  · exact FloquetConcreteChunk.C0500.certificate_0503
  · exact FloquetConcreteChunk.C0504.certificate_0504
  · exact FloquetConcreteChunk.C0504.certificate_0505
  · exact FloquetConcreteChunk.C0504.certificate_0506
  · exact FloquetConcreteChunk.C0504.certificate_0507
  · exact FloquetConcreteChunk.C0508.certificate_0508
  · exact FloquetConcreteChunk.C0508.certificate_0509
  · exact FloquetConcreteChunk.C0508.certificate_0510
  · exact FloquetConcreteChunk.C0508.certificate_0511
  · exact FloquetConcreteChunk.C0512.certificate_0512
  · exact FloquetConcreteChunk.C0512.certificate_0513
  · exact FloquetConcreteChunk.C0512.certificate_0514
  · exact FloquetConcreteChunk.C0512.certificate_0515
  · exact FloquetConcreteChunk.C0516.certificate_0516
  · exact FloquetConcreteChunk.C0516.certificate_0517
  · exact FloquetConcreteChunk.C0516.certificate_0518
  · exact FloquetConcreteChunk.C0516.certificate_0519
  · exact FloquetConcreteChunk.C0520.certificate_0520
  · exact FloquetConcreteChunk.C0520.certificate_0521
  · exact FloquetConcreteChunk.C0520.certificate_0522
  · exact FloquetConcreteChunk.C0520.certificate_0523
  · exact FloquetConcreteChunk.C0524.certificate_0524
  · exact FloquetConcreteChunk.C0524.certificate_0525
  · exact FloquetConcreteChunk.C0524.certificate_0526
  · exact FloquetConcreteChunk.C0524.certificate_0527
  · exact FloquetConcreteChunk.C0528.certificate_0528
  · exact FloquetConcreteChunk.C0528.certificate_0529
  · exact FloquetConcreteChunk.C0528.certificate_0530
  · exact FloquetConcreteChunk.C0528.certificate_0531
  · exact FloquetConcreteChunk.C0532.certificate_0532
  · exact FloquetConcreteChunk.C0532.certificate_0533
  · exact FloquetConcreteChunk.C0532.certificate_0534
  · exact FloquetConcreteChunk.C0532.certificate_0535
  · exact FloquetConcreteChunk.C0536.certificate_0536
  · exact FloquetConcreteChunk.C0536.certificate_0537
  · exact FloquetConcreteChunk.C0536.certificate_0538
  · exact FloquetConcreteChunk.C0536.certificate_0539
  · exact FloquetConcreteChunk.C0540.certificate_0540
  · exact FloquetConcreteChunk.C0540.certificate_0541
  · exact FloquetConcreteChunk.C0540.certificate_0542
  · exact FloquetConcreteChunk.C0540.certificate_0543
  · exact FloquetConcreteChunk.C0544.certificate_0544
  · exact FloquetConcreteChunk.C0544.certificate_0545
  · exact FloquetConcreteChunk.C0544.certificate_0546
  · exact FloquetConcreteChunk.C0544.certificate_0547
  · exact FloquetConcreteChunk.C0548.certificate_0548
  · exact FloquetConcreteChunk.C0548.certificate_0549

#print axioms FloquetWideShard.B0500.certs
end
end FloquetWideShard.B0500
end
