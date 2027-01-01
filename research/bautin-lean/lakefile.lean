import Lake
open Lake DSL

package bautinLean

@[default_target]
lean_lib BautinLean where
  roots := #[
    `BautinLean.PolyInterval,
    `BautinLean.DoubledChart,
    `BautinLean.PropositionG,
    `BautinLean.GateBounds,
    `BautinLean.FlowUpgrade,
    `BautinLean.Axioms
  ]
