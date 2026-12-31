# Formal verification history

This file preserves failed attempts and the corresponding repairs. GitHub Actions run links are the authoritative logs.

| Revision or run | Result | Finding and repair |
|---|---|---|
| [49083516115](https://github.com/reggaesharkk/physics-v1-dynamical-sector/actions/runs/49083516115) | FAIL | Initial cache-command formatting was invalid; repaired in the workflow. |
| [49083633644](https://github.com/reggaesharkk/physics-v1-dynamical-sector/actions/runs/49083633644) | FAIL | Tanh derivative elaboration did not close; repaired through explicit gate unfolding and the accepted `60c8778` proof. |
| [49083774255](https://github.com/reggaesharkk/physics-v1-dynamical-sector/actions/runs/49083774255) | PASS | Accepted 26-root formal checkpoint; standard axiom inventory only. |
| [49085261343](https://github.com/reggaesharkk/physics-v1-dynamical-sector/actions/runs/49085261343) | FAIL | Formal package README changed without refreshing its source checksum. Repaired at `2b8cd8b`; see [passing run 49085567268](https://github.com/reggaesharkk/physics-v1-dynamical-sector/actions/runs/49085567268). |
| [49086041653](https://github.com/reggaesharkk/physics-v1-dynamical-sector/actions/runs/49086041653) | FAIL | First direct divergence proof attempt had unresolved derivative proofs. The log was used to correct the component derivatives and tactic structure. |
| [49086334848](https://github.com/reggaesharkk/physics-v1-dynamical-sector/actions/runs/49086334848) | FAIL | `funext` was applied to remaining scalar equalities after `convert`; Lean correctly rejected that tactic use. The proof now applies extensionality only when a function equality remains and normalizes scalar goals directly. |
| [bd07f26](https://github.com/reggaesharkk/physics-v1-dynamical-sector/commit/bd07f26c2079f73c94e5eb1a15415be8e58b365e) | PASS | Exact source hash updated; all 30 roots built, passed `leanchecker`, and passed the axiom audit in [run 49087893847](https://github.com/reggaesharkk/physics-v1-dynamical-sector/actions/runs/49087893847). Appendix workflow passed at [run 49087893853](https://github.com/reggaesharkk/physics-v1-dynamical-sector/actions/runs/49087893853). |

## Local resource note

In the local scratch environment, a single `leanchecker` process loading all five modules was terminated with exit code 137. Each module passed `leanchecker` in an individual process, and the exact GitHub Actions workflow later passed its combined five-module `leanchecker` step. The local termination was a resource limitation, not a theorem or axiom failure.
