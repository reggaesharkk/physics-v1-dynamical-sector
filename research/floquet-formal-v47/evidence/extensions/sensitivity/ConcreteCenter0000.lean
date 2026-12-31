import CenterBlock0000
import Neutral0000
import ArchiveSectionStart

/-! Bind the first checked affine frame to its actual real-flow certificate. -/
namespace FloquetConcretePilot
open FloquetBridge FloquetV45 FloquetReturnData FloquetReturnData.Block0000
noncomputable section
set_option maxHeartbeats 20000000

theorem start_center : centers 0 = archiveInitialCenter := rfl

theorem start_identity : (frames 0).W = eye := by
  change FloquetAffineBlock0000.W_0000 = eye
  exact archive_initial_matrix

theorem start_offset : VecRel (frames 0).D (stateList (initialPoint-centers 0)) := by
  rw [start_center]
  change VecRel FloquetAffineBlock0000.D_0000 (stateList (initialPoint-archiveInitialCenter))
  exact archive_initial_offset

def first_certificate : StepCertificate (steps 0).X (frames 0).C (steps 0).E (steps 0).U nominalTime := by
  change StepCertificate FloquetV45.Row0000.X FloquetV45.Row0000.center
    FloquetV45.Row0000.expectedEnd FloquetV45.Row0000.expectedU nominalTime
  exact FloquetBound.Row0000.certified_step

theorem start_inside : centers 0 ∈ stateBox (steps 0).X := inside 0 (by decide)

#print axioms start_center
#print axioms start_identity
#print axioms start_offset
#print axioms first_certificate
#print axioms start_inside
end
end FloquetConcretePilot
