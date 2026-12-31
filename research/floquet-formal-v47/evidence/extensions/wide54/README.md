# Incremental wide certificates

This snapshot adds 22 distinct real-step certificates in 6 kernel-accepted chunks.
Together with the previous 240 steps, 262 of 2,400 are accepted.
The new chunks used 1076.22 seconds summed across kernel runs, with a maximum
observed working set of 2146291712 bytes.

The signed receipts bind the exact generated Lean source, original row data,
toolchain, generator, dependencies and theorem statements. The combined sources
are reproducible from the existing public row sources and pinned generators.
No compiled binaries or private signing keys are included.

From the research directory, run

    python evidence/extensions/sensitivity/audit_wide54.py --research . --evidence evidence/extensions/wide54

The audit verifies signatures, reconstructs each source and checks all printed
axioms without repeating the integer replay or invoking Lean. The full stability
theorem still requires every remaining step and the final kernel check.
