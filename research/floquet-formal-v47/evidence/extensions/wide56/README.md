# Incremental wide certificates and assembled shards

This snapshot adds 66 distinct real-step certificates in 17 kernel-accepted chunks.
Together with the previous 262 steps, 328 of 2,400 are accepted.
It also contains 1 accepted 50-step shard assemblies.
The included kernel runs used 3581.168 seconds in total, with a maximum
observed working set of 2170888192 bytes.

The signed receipts bind the exact generated Lean source, original row data,
toolchain, generator, dependencies and theorem statements. The combined sources
are reproducible from the existing public row sources and pinned generators.
No compiled binaries or private signing keys are included.

From the research directory, run

    python evidence/extensions/sensitivity/audit_wide56.py --research . --evidence evidence/extensions/wide56

The audit reconstructs each source and checks printed axioms without repeating
the integer replay or invoking Lean. Full stability still requires all remaining
steps, shard assemblies and the final kernel check.
