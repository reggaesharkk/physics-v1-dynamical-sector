import Lake
open Lake DSL

package SlabFormal

@[default_target]
lean_lib SlabFormal where
  roots := #[`SlabCoverage, `SlabLedger]
