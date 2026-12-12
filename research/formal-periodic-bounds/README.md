# Formal foundations for periodic-orbit bounds

Author: Prince Upadhyay

This research package contains eleven locally kernel-checked
Lean theorems supporting the periodic-orbit analysis of
Appendix A v1.5.

## Verified scope

- Five pointwise algebraic identities and inequalities.
- Two continuous-time integral inequalities.
- Four primitive, differential-balance and composed ODE results.

The proofs were checked on native ARM64 Ubuntu under WSL2,
using Lean 4.35.0 with trust level zero and an existing Mathlib
environment.

The exact Mathlib revision and observed theorem axiom
inventories are recorded separately.

Only propext, Classical.choice and Quot.sound were reported.

## Claim boundaries

The processing ODE, regularity, positivity, lower-bound
and periodic endpoint hypotheses are explicit.

The complete three-dimensional vector-field correspondence,
tanh-specific orbit minima, Liouville-Floquet determinant
formula and global attractor classification remain separate
formalization obligations.

These results do not establish empirical physical validity
or mathematical priority.

## Reproduction

The standalone Lake configuration pins the Lean toolchain
and Mathlib revision.

From this directory, in a suitable fresh environment:

    lake build

A clean standalone Lake build has not yet been independently
executed. Existing repository CI does not yet cover this
new proof package.
