import Lake
open Lake DSL

package GlobalClosure

@[default_target]
lean_lib GlobalClosure where
  roots := #[`Coverage, `Ledger, `LedgerII]
