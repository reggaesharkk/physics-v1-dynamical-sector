# Generated real-step certificates

The runner authenticates each frozen integer row, generates the exact split
real-flow proof, and checks it with Lean before binding five consecutive
`StepCertificate` declarations to their affine frames. No checkpoint or new
numerical replay is needed. Each checked object and batch has a signed receipt
bound to the toolchain, source, statement, inputs, dependencies and limits.
The output directory must remain private. A failed attempt is retained.

Use a clean full-history checkout, Lean 4.35.0, the pinned Mathlib checkout and
a completed center build. See `center22.md` for the center build. For separate
workers, the center build is shared read-only and each worker has its own output.
The commands below use `R` for the research directory, `C` for the full Git
commit, `M` for Mathlib, `B` for the center output and `O` for a private output.

```text
python -B R/evidence/extensions/sensitivity/run_generated_parallel30.py --research R --commit C --mathlib M --center-build B --out O --start 0 --stop 2400 --workers 2 --key-file PRIVATE_KEY
python -B R/evidence/extensions/sensitivity/run_generated_parallel30.py --research R --commit C --mathlib M --center-build B --out O --start 0 --stop 2400 --workers 2 --verify-only
```

The key must match the repository policy public key. For independent runs use
`--local-signer --key-file PRIVATE_KEY` when building and `--local-signer` when
verifying. The local key must be outside the checkout and output. Local receipts
authenticate only to that local key. The launcher fixes the partition on first
use. Resume with identical arguments after a reset. A full-history checkout is
needed to authenticate receipt origins. Each `worker-XX` can also be checked
independently with `verify_generated30.py` using its exact range.

The earlier `run_real_batches27.py` had a Python name-shadowing error on its
verification-only path after a fresh build. Its successful Lean verdicts remain
recorded. The new runner fixes the scope error and checks resume receipts before
reusing them. Fixed limits default to 900 seconds and 2400 MiB per Lean process.

These certificates do not by themselves establish the full theorem. Every step
must be accepted and assembled with the concrete ledger. The e=20 Floquet
configuration remains separate from the epsilon=0.43 bistability system.
