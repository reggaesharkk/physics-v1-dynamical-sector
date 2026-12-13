import Lake
open Lake DSL

package physicsPeriodicProofs

require mathlib from git
  "https://github.com/leanprover-community/mathlib4.git" @ "56a005855ea17e0b0958f73ec801ae140b0a1679"

lean_lib PeriodicBounds
lean_lib PeriodicIntegral

@[default_target]
lean_lib PeriodicBalance

lean_lib Floquet

lean_lib Divergence
