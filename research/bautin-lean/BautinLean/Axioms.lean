import BautinLean.PolyInterval
import BautinLean.DoubledChart
import BautinLean.PropositionG
import BautinLean.GateBounds
import BautinLean.PropositionGii
import BautinLean.PilotCell
import BautinLean.FlowUpgrade

-- PolyInterval
#print axioms BautinLean.PolyInterval.floorD_le_of_mul_le
#print axioms BautinLean.PolyInterval.floorD_le_of_le_mul
#print axioms BautinLean.PolyInterval.le_ceilD_of_mul_le
#print axioms BautinLean.PolyInterval.mem_add
#print axioms BautinLean.PolyInterval.mem_neg
#print axioms BautinLean.PolyInterval.mem_sub
#print axioms BautinLean.PolyInterval.mul_sound
#print axioms BautinLean.PolyInterval.divN_sound
#print axioms BautinLean.PolyInterval.S192_eq_FloquetCore
#print axioms BautinLean.PolyInterval.mem_ivIntersect
#print axioms BautinLean.PolyInterval.ivIntersect_subset_left
#print axioms BautinLean.PolyInterval.ivIntersect_subset_right
#print axioms BautinLean.PolyInterval.mem_meanValueEnclose

-- DoubledChart (Lemma S algebraic core)
#print axioms BautinLean.DoubledChart.add_evalPlus
#print axioms BautinLean.DoubledChart.add_evalMinus
#print axioms BautinLean.DoubledChart.sub_evalPlus
#print axioms BautinLean.DoubledChart.sub_evalMinus
#print axioms BautinLean.DoubledChart.scale_evalPlus
#print axioms BautinLean.DoubledChart.scale_evalMinus
#print axioms BautinLean.DoubledChart.mul_evalPlus
#print axioms BautinLean.DoubledChart.mul_evalMinus
#print axioms BautinLean.DoubledChart.phase2_evalPlus
#print axioms BautinLean.DoubledChart.phase2_evalMinus
#print axioms BautinLean.DoubledChart.evalPlus_neg_rho
#print axioms BautinLean.DoubledChart.evalMinus_neg_rho

-- Proposition G (exact invariant first Lyapunov coefficient + mechanism)
#print axioms BautinLean.PropositionG.right_eigenvector
#print axioms BautinLean.PropositionG.left_eigenvector
#print axioms BautinLean.PropositionG.norm_sq_q0
#print axioms BautinLean.PropositionG.pairing_p0_q0
#print axioms BautinLean.PropositionG.det_A_eq
#print axioms BautinLean.PropositionG.det_M2iw_nonzero
#print axioms BautinLean.PropositionG.solve_u0
#print axioms BautinLean.PropositionG.solve_u1
#print axioms BautinLean.PropositionG.solve_v0
#print axioms BautinLean.PropositionG.solve_v1
#print axioms BautinLean.PropositionG.char_poly_at_iomega
#print axioms BautinLean.PropositionG.char_poly_at_real_root
#print axioms BautinLean.PropositionG.proposition_G_i
#print axioms BautinLean.PropositionG.factor_78
#print axioms BautinLean.PropositionG.l1_zero_gate_pos
#print axioms BautinLean.PropositionG.l1_curv_neg
#print axioms BautinLean.PropositionG.l1_slope_neg_on_range
#print axioms BautinLean.PropositionG.slope_margin_exact

-- GateBounds (16-digit idealized Bautin width E_B* bracket, Proposition G(v))
#print axioms BautinLean.GateBounds.bautin_star_lower_pos
#print axioms BautinLean.GateBounds.bautin_star_upper_neg
#print axioms BautinLean.GateBounds.bautin_star_width
#print axioms BautinLean.GateBounds.bautin_star_in_box_N

-- Proposition G(ii) data bounds & Theorem G2 monotonicity threshold
#print axioms BautinLean.PropositionGii.exp_800_23_lower
#print axioms BautinLean.PropositionGii.sech2_bound_Gii
#print axioms BautinLean.PropositionGii.T1_bound_Gii
#print axioms BautinLean.PropositionGii.T2_bound_Gii
#print axioms BautinLean.PropositionGii.T3_bound_Gii
#print axioms BautinLean.PropositionGii.G2_u_tanh_gt_one

-- PilotCell (recommended INC leaf from box_BA/schart_ledger.json)
#print axioms BautinLean.PilotCell.pilot_krawczyk_strict
#print axioms BautinLean.PilotCell.pilot_krawczyk_centre_strict
#print axioms BautinLean.PilotCell.pilot_Kp_margin
#print axioms BautinLean.PilotCell.pilot_KsE_and_above_hopf
#print axioms BautinLean.PilotCell.pilot_period_bracket

-- FlowUpgrade (minimal period, first-return uniqueness, asymptotic stability)
#print axioms BautinLean.FlowUpgrade.minimal_period_of_collar_and_interior
#print axioms BautinLean.FlowUpgrade.minimal_period_of_sign_split
#print axioms BautinLean.FlowUpgrade.first_return_unique_independent_of_fallback
#print axioms BautinLean.FlowUpgrade.section_map_unique_on_domain
#print axioms BautinLean.FlowUpgrade.orbit_contraction_iterate
#print axioms BautinLean.FlowUpgrade.lyapunov_stable_of_contraction
#print axioms BautinLean.FlowUpgrade.verified_return_factor_ten
#print axioms BautinLean.FlowUpgrade.asymptotic_convergence_of_contraction
