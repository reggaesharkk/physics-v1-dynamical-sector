# Certified section-return differentiation

The final source proves differentiability of the actual crossing time and the
section return for a differentiable endpoint map whose endpoints remain in the
certified end box locally. It derives joint cap differentiability from the
spatial certificate and the ODE. Transversality follows from the certified
positive section speed. No joint C¹ or numerical soundness premise is added.

The theorem is local. It does not itself establish the complete e=20 periodic
orbit or Floquet stability. The 2,400 real-step certificates and final root
remain separate obligations. The epsilon=0.43 system is outside this package.

Signed receipts record the original kernel verdicts. Failed attempts retain
their sources and diagnostics. Absolute diagnostic paths were reduced to
filenames. The manifest binds original and published log hashes.

From the research directory, run

    python evidence/extensions/sensitivity/audit_analysis53.py --research . --evidence evidence/extensions/analytic53

Rebuild the sealed core as described in sealed44. Run the bound
`run_return53b.py` with the original private signing key, source, sealed object
directory, pinned Lean and Mathlib. A fresh independent kernel check can instead
compile `return53b.lean` against the verified core. Its expected axioms are
Classical.choice, Quot.sound and propext.
