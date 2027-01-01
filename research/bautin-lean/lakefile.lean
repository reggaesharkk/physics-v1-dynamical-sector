import Lake
open Lake DSL

package bautinLean

@[default_target]
lean_lib BautinLean where
  roots := #[
    `BautinLean.PolyInterval,
    `BautinLean.DoubledChart,
    `BautinLean.PropositionG,
    `BautinLean.PropositionGii,
    `BautinLean.GateBounds,
    `BautinLean.PilotCell,
    `BautinLean.FlowUpgrade,
    `BautinLean.Axioms
  ]
