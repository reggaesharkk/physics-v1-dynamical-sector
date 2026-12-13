# Formal foundations for Physics v1.5 periodic-orbit bounds

Author: Prince Upadhyay

## Accepted Lean scope

The pinned formal CI build checked 26 named theorem roots in Lean 4.35.0 with trust level zero and the Mathlib revision recorded in `MATHLIB_REVISION`. The roots are:

- Original balance package (11): `mean_split`, `surplus_nonneg`, `surplus_strict`, `feedback_identity`, `feedback_bound`, `integrated_surplus`, `integrated_feedback`, `primitive_derivative`, `balance_increment`, `periodic_balance`, `ode_surplus_feedback`.
- Extended package (15): `gate_derivative`, `gate_slope_pos`, `gate_increasing`, `gate_pos`, `gate_slope_decreasing`, `gate_concave`, `gate_le_linear`, `processing_minimum`, `gamma_minimum`, `periodic_minimum_exists`, `floquet_bound`, `no_unit_pair`, `reverse_perron_split`, `small_gain_exclusion`, `tanh_cycle`.

Every root has the audited axiom inventory `[propext, Classical.choice, Quot.sound]`; there are no unexpected axioms or `sorryAx`. See `AXIOMS.txt`, the pinned `SHA256SUMS`, and the [successful formal CI run](https://github.com/reggaesharkk/physics-v1-dynamical-sector/actions/runs/49083774255).

## What these proofs establish

The files prove exact identities and inequalities for the gate, periodic integrals, extrema under explicit assumptions, the processing equation, a conditional scalar Floquet estimate, and small-gain algebra. `tanh_cycle` composes the third ODE component with the mean-surplus and feedback inequalities, while its hypotheses keep the required positivity, entropy derivative floor, periodic endpoints and nonconstant-processing witness explicit.

## What is not formally verified

These roots do not yet constitute an end-to-end kernel proof for the full three-dimensional dynamical system. The package does not derive the entropy derivative floor or nonconstant witness from the full ODE, formalize the full variational equation, derive the full divergence identity and bound from all three equations, prove Liouville's formula for this flow, or establish positive inverse monodromy and its Perron spectrum. Competitive-system classification, the cited stable-cycle existence theorem, global boundedness/persistence and the full Floquet conclusions remain analytical arguments or applications of published theorems; they are not claims made by this Lean package.

The mathematical scope and current open obligations are summarized in [`../orbit-stability.md`](../orbit-stability.md). The overall evidence classifications are in the [root README](../../README.md).

## Reproduction

The exact pinned CI recipe is in [`.github/workflows/formal-periodic-bounds.yml`](../../.github/workflows/formal-periodic-bounds.yml). The successful run above checks source hashes, resolves the pinned toolchain/dependency, builds all four Lean modules, runs `leanchecker`, and audits all 26 theorem roots. The Appendix A suite is a separate workflow and a separate evidence layer.

The original 11-root package and its earlier failed/repair history remain in the Git timeline. This note supersedes the earlier description that called the package eleven theorems and said no CI covered it.
