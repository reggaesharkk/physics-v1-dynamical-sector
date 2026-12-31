# Complete real-step shard

This package records 50 kernel-accepted real StepCertificates for indices 200
through 249 and the accepted public shard. It adds these to the 186 previously
published roots. The remaining 2,164 real steps and the global Floquet theorem
are unproved by this package.

The exact generated sources are reproducible from the public row files using
the pinned sealed generator. The signed receipts bind the inputs, generated
source, dependencies, toolchain and resource limits. Logs are unaltered UTF-8
bytes, base64-encoded for the chunk collection. Lean binaries and private keys
are excluded.

From the research directory, run

    python evidence/extensions/sensitivity/audit_shard47.py --research . --evidence evidence/extensions/shard47

The audit regenerates source and checks signatures, exact roots, dependencies,
coverage and allowed axioms without rerunning integer arithmetic. The sealed44
README describes the kernel replay. The shard can be rebuilt with
`run_sealed40.py --mode chunks --start 200 --stop 250`, followed by
`--mode shards --start 4 --stop 5` using the same pinned run and key.
