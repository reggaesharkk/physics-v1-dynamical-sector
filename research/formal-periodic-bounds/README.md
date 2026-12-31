# Formal foundations for Physics v1.5 periodic-orbit bounds

Author: Prince Upadhyay

## Accepted Lean scope

The pinned formal CI build checks 30 named theorem roots in Lean 4.35.0 with trust level zero and the Mathlib revision recorded in `MATHLIB_REVISION`. The first 26 were accepted at the `60c8778` checkpoint; four exact component-derivative/divergence roots were added and passed the exact-head formal CI at source checkpoint `bd07f26`.

- Original balance package (11): `mean_split`, `surplus_nonneg`, `surplus_strict`, `feedback_identity`, `feedback_bound`, `integrated_surplus`, `integrated_feedback`, `primitive_derivative`, `balance_increment`, `periodic_balance`, `ode_surplus_feedback`.
- Extended package (15): `gate_derivative`, `gate_slope_pos`, `gate_increasing`, `gate_pos`, `gate_slope_decreasing`, `gate_concave`, `gate_le_linear`, `processing_minimum`, `gamma_minimum`, `periodic_minimum_exists`, `floquet_bound`, `no_unit_pair`, `reverse_perron_split`, `small_gain_exclusion`, `tanh_cycle`.
- Direct ODE derivatives (4): `physics_gamma_partial`, `physics_entropy_partial`, `physics_processing_partial`, `physics_divergence_formula`.

Every root has the audited axiom inventory `[propext, Classical.choice, Quot.sound]`; there are no unexpected axioms or `sorryAx`. See `AXIOMS.txt`, the pinned `SHA256SUMS`, and the [30-root formal CI run](https://github.com/reggaesharkk/physics-v1-dynamical-sector/actions/runs/49087893847). The separate Appendix A workflow also passed at [run 49087893853](https://github.com/reggaesharkk/physics-v1-dynamical-sector/actions/runs/49087893853).

## What the new divergence result establishes

`Divergence.lean` defines the three unchanged ODE component expressions using `k=aE` and `q=I_*`, proves the three needed partial derivatives, and proves the pointwise trace identity

```text
∂γ γ̇ + ∂H Ḣ + ∂I İ
 = -(b + k I/G)
   -(c γ + R (1 - tanh(H/epsH)^2)/epsH)
   - g + e (1 - tanh(I/epsI)^2)/epsI · Ḣ.
```

This is a kernel-checked derivative identity for the explicit component functions. It does not formalize a solution curve, its variational equation, or an integral along a periodic solution.

## What remains outside the formal package

These roots do not yet constitute an end-to-end kernel proof for the full three-dimensional dynamical system. `tanh_cycle` composes the third ODE component with mean-surplus and feedback inequalities while retaining explicit positivity, entropy-floor, periodic-endpoint and nonconstant-processing assumptions. `floquet_bound` is conditional on a scalar divergence inequality. The package still does not derive the entropy derivative floor or nonconstant witness from the full trajectory equations, formalize the full variational equation, apply Liouville's formula to this flow, integrate the divergence formula along a periodic orbit, or prove positive inverse monodromy and its Perron spectrum. Competitive-system classification, boundedness/persistence, the cited stable-cycle existence theorem, uniqueness questions and the full Floquet conclusions remain analytical arguments or applications of published results.

The detailed mathematical scope is summarized in [`../orbit-stability.md`](../orbit-stability.md). The overall evidence classifications are in the [root README](../../README.md). Failed builds and repairs are recorded in [`VERIFICATION_HISTORY.md`](VERIFICATION_HISTORY.md).

## Reproduction

The exact pinned CI recipe is in [`.github/workflows/formal-periodic-bounds.yml`](../../.github/workflows/formal-periodic-bounds.yml). The successful run checks source hashes, resolves the pinned toolchain and dependency, builds `PeriodicBounds`, `PeriodicIntegral`, `PeriodicBalance`, `Floquet` and `Divergence`, runs `leanchecker`, and audits all 30 theorem roots.
