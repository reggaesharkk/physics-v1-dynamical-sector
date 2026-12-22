# Bounded certificate composition

The accepted `FloquetCertGroup.G0200.certs` binds four exact 50-step shards,
covering indices 200–399. The remaining groups and unconditional final theorem
require their own kernel checks. The first group attempt failed because the
data-valued StepCertificate was declared as a theorem. Its source, signed
failure receipt and sanitized diagnostic are retained.

The verifier checks exact generated statements, signatures, hashes, roots,
toolchain and coverage. Six adversarial tests passed. The campaign runner
supports resumable execution with the private signing key and bounded workers.
No compiled artifacts or private keys are published.

From the research directory, run

    python evidence/extensions/sensitivity/audit_runner57.py --research . --evidence evidence/extensions/compose57

The V58 notebook pins these tools and the historical base separately.
