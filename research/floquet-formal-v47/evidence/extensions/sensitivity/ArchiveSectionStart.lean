import ArchivedSectionEnd
import Affine0000

/-! Bind the section domain to the first accepted affine shard. -/
namespace FloquetReturnData
open FloquetBridge FloquetV45
noncomputable section
set_option maxHeartbeats 20000000

def archiveInitialCenter : State :=
  ((((atV FloquetAffineRows.C_0000 0).1:ℝ)/(S:ℝ)),
   (((atV FloquetAffineRows.C_0000 1).1:ℝ)/(S:ℝ)),
   (((atV FloquetAffineRows.C_0000 2).1:ℝ)/(S:ℝ)))

theorem archive_initial_offsets : sectionOffsets = FloquetAffineRows.B := by
  have h : sectionRadius = FloquetAffineRows.radius := by decide
  simp only [sectionOffsets, FloquetAffineRows.B, h]

theorem archive_initial_matrix : FloquetAffineRows.W_0000 = eye := by decide +kernel

theorem archive_initial_center : VecRel FloquetAffineRows.C_0000 (stateList archiveInitialCenter) := by
  norm_num [VecRel, stateList, archiveInitialCenter, FloquetAffineRows.C_0000, atV, Contains, S]

theorem archive_initial_offset : VecRel FloquetAffineRows.D_0000 (stateList (initialPoint-archiveInitialCenter)) := by
  norm_num [VecRel, stateList, archiveInitialCenter, FloquetAffineRows.C_0000,
    FloquetAffineRows.D_0000, initialPoint, atV, Contains, S]

theorem archive_initial_inside : archiveInitialCenter ∈ stateBox FloquetAffineRows.X_0000 := by
  apply stateRel_mem_box
  norm_num [StateRel, archiveInitialCenter, FloquetAffineRows.C_0000,
    FloquetAffineRows.X_0000, atV, Contains, S]

#print axioms archive_initial_offsets
#print axioms archive_initial_matrix
#print axioms archive_initial_center
#print axioms archive_initial_offset
#print axioms archive_initial_inside
end
end FloquetReturnData
