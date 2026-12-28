import Lake
open Lake DSL

package BFormal

@[default_target]
lean_lib BFormal where
  roots := #[`SlabCoverage, `BLedger, `HopfIdeal]
