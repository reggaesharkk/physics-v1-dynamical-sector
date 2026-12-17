# Section return and Floquet spectrum

The accepted sources establish a differentiable actual section return at an
interior fixed point. Its derivative is the projection of the same fixed-time
monodromy whose nonneutral eigenvalues have modulus below one. The section
derivative has operator norm at most 1/10 in the product maximum norm. The
neutral multiplier has no nontrivial Jordan chain.

The theorem requires endpoint maps with the original certified derivative,
enclosure and tangent-transport properties. Those properties are supplied by
the real StepCertificates and affine ledger. The complete concrete root still
requires all 2,400 steps and a final kernel check. This package concerns e=20.

The signed receipts bind the source, toolchain, Mathlib, dependencies and
runner. Failed attempts and their diagnostics are retained. Absolute paths in
published diagnostics are reduced to filenames, with both hashes recorded.

From the research directory, run

    python evidence/extensions/sensitivity/audit_return55.py --research . --evidence evidence/extensions/analytic55

Rebuild the sealed core, then compile return54.lean as ReturnFloquet54 and
return55.lean as ReturnInterior55 with the pinned Lean and Mathlib. The
SignedReturnJoint53b module is supplied by the earlier analytic package.
