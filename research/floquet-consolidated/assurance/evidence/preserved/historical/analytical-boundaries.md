# Analytical scope and remaining boundaries

## Exact theorem

The accepted declaration is
`FloquetConcreteLedger.verified_floquet_return`.

    FloquetReturnData.sectionPeriodicReturnSimpleConclusion
      ((2400:ℝ)*FloquetBridge.nominalTime)

The exact definition is preserved in `conclusion-definition.lean.txt`.
The nominal time is `(9302297677999547:ℝ)/10^15/2400` per step, so the
nominal total is 9.302297677999547. The actual return duration is the nominal
total plus the signed crossing correction `t`. The theorem requires that
duration to be positive and places `t` in `(-capD, capD)`.

The conclusion existentially supplies a map `P`, a section coordinate `u`
and a real matrix `M`. Set `x = sectionEmbed u` and
`t = crossingTime (P x)`. It gives a solution segment for every
`z ∈ sectionDomain`, with initial state `z`, endpoint `signedCap (P z) t`,
and the real ODE derivative on the closed time interval. At `x` the endpoint
is `x` itself. The fixed-duration endpoint has derivative `stateMatrix M`
at `x`, with the certified matrix enclosure. The nonzero vector field is
fixed by that derivative.

Every complex eigenvalue with a nonzero eigenvector is 1 or has modulus below
1. The additional generalized-eigenvector condition excludes a nontrivial
Jordan chain at 1 and forces its eigenspace to be spanned by the nonzero
flow direction. The section return map has the stated projected derivative,
whose operator norm is at most 1/10. These statements establish the local
Floquet spectral conditions and a contracting derivative at the fixed point.

## ODE and interval bridge

The formal state is `(g,h,i)` and the vector field is `stateField wall`.

    g' = i*(1-g)-g
    h' = g*(2-h)-wall*tanh(h)
    i' = 20*tanh(i)*(g*(2-h)-wall*tanh(h))+1-i
    wall = 1/(2*tanh(1))

This is the e=20 field. The separate epsilon=0.43, e=5.292434 bistability
configuration is outside the theorem.

The interval lemmas in `IntervalHyperbolic`, `FlowBridge` and related modules
connect integer interval operations and transcendental bounds to real values.
`TaylorBridge` and `FlowTaylor` establish coefficient identities and Taylor
error bounds. The flow and variation modules build real solutions and
derivatives for each certified step. `StepCertificate` records the step
flow, center enclosure and derivative enclosure, and the validated step
modules supply these certificates. The affine propagation and composition
lemmas connect the concrete row checks to the real-flow and derivative
chain. The signed crossing and section modules supply the correction,
fixed point, spectral conclusion and section derivative.

The concrete theorem discharges the step and numerical checks using the
12 groups of 48 shards covering 2,400 rows. Its statement has no free
numerical soundness hypothesis. Abstract intermediate lemmas do have
hypotheses, which are supplied along the concrete proof chain.

## Analytical ports

- `SignedReturnJoint72` proves the joint signed-flow differentiability and
  crossing-time derivative results, including the projected return derivative.
- `ReturnFloquet72` proves the certified projected matrix norm and the
  return-derivative norm result.
- `ReturnInterior72` proves the centered crossing residual, the fixed
  derivative, the interior fixed point and the simple Floquet return result.
- `ReturnLedger72` connects validated steps and sharded ledgers to the
  section-periodic return conclusion.

The original analytical sources and the ported sources are preserved together
under `assurance/git-checkpoint` and in the signed object directories. All four
ports were accepted with Lean exit 0. The read-only audit records the exact
transitive axioms of each of the fifteen port roots.

## Boundaries

The final statement constructs a particular local flow and return branch.
It does not assert a globally defined Poincaré map, a first positive return
among all possible section crossings, a global basin of attraction, or
stability for other parameters. The `signedCap` and `crossingTime` definitions
have fallback values outside their certified domains. The theorem makes no
flow claim for those fallback values.

The closed solution segment supplies the periodic endpoint and the local
spectral certificate. A separately named theorem constructing the periodic
extension on all real times, or a general nonlinear orbital asymptotic
stability theorem, is outside the exact statement reported here. The external
physical model identification is represented by the displayed formal
vector field. No separate equivalence to an external implementation or to
the bistability system is claimed.

Lean's kernel acceptance relies on the listed axioms, the pinned toolchain
and mathlib. The historical receipt signatures authenticate recorded runs
and their artifacts. Independent Nanoda replay is prepared and remains
unexecuted. No independent checker verdict is claimed.
