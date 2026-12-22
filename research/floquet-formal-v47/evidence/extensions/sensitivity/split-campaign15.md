# Split real-step certificates

The integer row is compiled as `RowNNNN`. The real-step module imports that
exact object and retains the original `StepCertificate` declaration and proofs.
`split_source14.py` derives it from the earlier real-step source. Both kernel
logs and both object hashes are bound into a signed receipt.

The runner uses separate attempts, an operating-system lock, bounded workers,
timeouts, memory limits and atomic publication of accepted rows. Failed
attempts retain their signed status and logs. Resume verifies signatures,
sources, exact generated statements, object hashes and the permitted axioms.
The private signing key is required only for new verdicts. Keep it and the
checkpoint private.

Version 15 can verify historical signed source receipts from a different
operating system. The recorded historical executable and dependency hashes
remain bound to those receipts. New checks use the current pinned Lean build
and its authenticated dependency cache. `--legacy-sources-only` permits
source-only historical receipts and does not materialize their objects.

Use `--action verify` for a complete requested range. Use `--action run` with
`--wait-for-roots` when an independent integer campaign is advancing. Without
that flag a missing root is an error. The `--legacy-rows` and
`--prior-split-rows` directories must have disjoint indices. Supply each prior
dependency manifest using `--prior-dependencies`.

The source-only verifier can be run after checking out the pinned research
commit.

```sh
python -B evidence/extensions/sensitivity/verify_split_sources15.py --research .
```

Run `verify_delta16.py` to check the associated integer and shard evidence.
An optional `--checkpoint` argument on either verifier also checks the private
input binding. Neither verifier repeats the arithmetic or kernel computation.

The full return-map theorem still needs all concrete step certificates, affine
joins and terminal identities. The e=20 configuration is separate from the
epsilon=0.43, e=5.292434 bistability configuration.
