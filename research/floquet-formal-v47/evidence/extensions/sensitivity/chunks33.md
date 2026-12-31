# Combined real-step chunks

`generate_chunk33.py` places two signed integer rows, their real-flow proofs
and their exact affine bindings in a single Lean module. The two-row pilot
passed under the fixed 2400 MiB limit. A five-row prototype exceeded that
limit. The original five-row runner remains available as a separate proof
representation.

Use a clean full-history checkout `R` at commit `C`, Mathlib `M`, and a completed
center build `B`. Output `O` and the signing key stay private.

```text
python -B R/evidence/extensions/sensitivity/run_chunk_parallel33.py --research R --commit C --mathlib M --center-build B --out O --start 0 --stop 2400 --workers 2 --key-file PRIVATE_KEY
python -B R/evidence/extensions/sensitivity/run_chunk_parallel33.py --research R --commit C --mathlib M --center-build B --out O --start 0 --stop 2400 --workers 2 --verify-only
```

For independent local signing, add `--local-signer` on both commands and keep
the key outside the checkout and output. A local signature authenticates to
the local key only. Set the worker count to the memory available. Use identical
arguments when resuming a run. Each worker writes a separate locked directory.
`verify_chunks33.py` independently checks one worker with its exact range.

Each chunk contains the original integer proofs, the real ODE and variation
proofs, and exact `StepCertificate` bindings. Receipts bind source, statement,
generator, toolchain, input signatures, center and support objects, and limits.
Timeouts and memory failures leave signed attempt receipts. Inspect a failed
attempt before retrying with a different representation. The conditional ledger
assembly still requires all 2,400 steps. The e=20 and epsilon=0.43 systems remain
separate.
