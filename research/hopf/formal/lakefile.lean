import Lake
open Lake DSL

package S2Formal

@[default_target]
lean_lib S2Formal where
  roots := #[`SlabCoverage, `S2Ledger]
