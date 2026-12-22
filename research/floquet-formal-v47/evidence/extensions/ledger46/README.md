# Concrete ledger evidence

This package records the 48 center modules and the concrete ledger kernel verdict.
It preserves the existing e=20 scope. The ledger theorem `concrete_if_steps` still
requires the 2,400 genuine real StepCertificates. No global stability theorem is
claimed by this package.

The source for each center is reconstructed from the existing affine shard by
`generate_center_block22.py`, then ported using `generate_sealed37.py`.
The original and ported receipts are signed. Center logs are base64-encoded
unaltered UTF-8 bytes. The ledger source, log and receipt are included.
The manifest binds the files and the audit script. Private signing material and
Lean binary artifacts are excluded.

From a checkout of the research directory, run

    python evidence/extensions/sensitivity/audit_ledger46.py --research . --evidence evidence/extensions/ledger46

The audit checks signatures, source regeneration, dependencies, exact root
verdicts and allowed axioms. It does not replay the completed arithmetic.
The pinned replay runner is `run_sealed40.py` from sealed44. Use its
`--mode ledger` after building the 48 centers with `--mode centers`.
Lean 4.35.0 and the pinned Mathlib commit are recorded in the signed receipts.
