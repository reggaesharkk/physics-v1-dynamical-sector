# Concrete return theorem lifting

The three new kernel-accepted roots connect the real-step certificates and
the concrete affine ledger to the same actual periodic ODE trajectory,
the section derivative bound, and the transverse Floquet spectrum. The
concrete theorem requires the 2,400 exact StepCertificates. Its final
unconditional instantiation remains a separate kernel check.

The theorem concerns e=20. The epsilon=0.43 bistability campaign is separate.
The checked concrete ledger, its exact ported source, and the earlier failed
module-path attempt are preserved. Absolute diagnostic paths are reduced to
filenames, with original and published hashes recorded for failures.

From the research directory, run

    python evidence/extensions/sensitivity/audit_ledger56.py --research . --evidence evidence/extensions/analytic56

Rebuild using the pinned Lean 4.35.0 and Mathlib commit. The runner verifies
the prior signed core, center blocks and analytic proofs before compiling
ReturnLedger56. No private key or compiled binary is published.
