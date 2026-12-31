# Checked jet and variation correspondence

These extensions interpret the V45 integer jet and matrix updates for a
real local solution of the e=20 field. They use the separately published
local-flow extension and the V47b base modules.

* MatrixBridge and MatrixSemantics relate integer matrix operations to
  normalized coefficients of a solution of the linear variational equation.
* JacobianBridge and JacobianCoefficients identify the real field Jacobian,
  its directional derivative, its coefficient formula and the corresponding
  integer interval evaluator.
* JetSemantics proves initialization, one checked jet update, and induction
  over every checked prefix of an actual local solution.
* VariationCertified proves initialization and induction for checked matrix
  updates along that solution, given a real solution of the variational
  equation with identity initial data.
* TangentTransport proves that the variational equation transports the
  autonomous velocity along the flow. The proof uses a compact-interval
  operator bound and Gronwall uniqueness.
* LocalVariations constructs a local fundamental matrix along an actual
  solution, using a clock coordinate and local ODE existence.

The statements do not establish the concrete integration tubes, truncation
errors, existence of a periodic orbit, the return derivative, or an
unconditional Floquet stability theorem. The e=20 field is distinct from
the epsilon=0.43, e=5.292434 bistability system.

From a complete V47b project checkout, with the pinned Lean and mathlib
dependencies installed, run

    python -X utf8 -OO evidence/extensions/variation/verify_variation.py

The script builds the base and recompiles the local-flow and variation
modules in a temporary directory. It checks the exact Lean and mathlib
commits and rejects unexpected axioms. The recorded kernel verdicts and source
hashes are in verdicts.json and verdicts-extra.json. The latter records an
incremental run of the two additional modules. Elapsed times are observations
from the recorded runs. The script accepts --report with a new file path for
a fresh report.
