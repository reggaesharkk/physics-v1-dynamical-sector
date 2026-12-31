import Lake
open Lake DSL

package floquetV47

require mathlib from git "https://github.com/leanprover-community/mathlib4.git" @
  "56a005855ea17e0b0958f73ec801ae140b0a1679"

@[default_target]
lean_lib FloquetAnalysis where
  roots := #[`FloquetAnalysis, `FloquetCore, `FlowBridge, `TaylorBridge,
    `Transcendental, `FlowTaylor, `ReturnBounds, `Spectral, `Monodromy,
    `ReturnStability, `VariationUniqueness, `IntervalCorrespondence,
    `WallCertificate, `IntervalExponential, `IntervalDivision, `IntervalHyperbolic,
    `FieldEnclosure, `JetDynamics, `SmoothFlow, `HornerBridge]
