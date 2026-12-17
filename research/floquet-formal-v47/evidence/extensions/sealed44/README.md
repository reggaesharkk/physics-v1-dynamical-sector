# Floquet V47 sealed verification

This package extends the accepted-root inventory at commit `e7da460ffb0fc78678c2b59e65ee70ade80ff2fb`. It concerns the e=20 Floquet configuration. The epsilon=0.43, e=5.292434 bistability configuration remains separate.

## Kernel results

The two-row module `Chunk0176` passed for `FloquetConcreteChunk.C0176.certificate_0176` and `FloquetConcreteChunk.C0176.certificate_0177`. Its shared run took 105.641 seconds and peaked at 1,728,933,888 bytes of working set. Its 18 printed roots use only `propext`, `Classical.choice`, and `Quot.sound`. The signed receipt and log contain every verdict.

The previous inventory contained 184 distinct real-step roots. These two bring the inventory to 186 of 2,400. The 2,214 remaining indices are recorded in `coverage44.json`. The 177 earlier theorem-root checks through V43 and the V44 integer results retain their original scopes. No arithmetic replay was used to create this inventory.

`FloquetRealShard.B0176.certs` passed as a two-row shard and in a consumer that lacked the private chunk import path. `FloquetBridge.returnOnSection_hasFDerivAt` passed for the canonical return map. Its explicit hypotheses include joint C¹ regularity, the local enclosure, and agreement with the signed flow. The theorem derives the return derivative from these hypotheses. A proof of the required joint regularity for the fully assembled numerical flow remains open.

The unconditional global Floquet theorem has not been accepted. The 50-row shard assembly, full ledger, and final theorem still require the remaining real-step certificates and kernel checks. The generated final statement is the existing `sectionPeriodicSimpleConclusion`, with no numerical soundness assumption added.

## Verification

Use a clean checkout containing this package and the pinned Lean and Mathlib revisions. Install the direct Python dependencies in `requirements-sealed44.txt`. From the sensitivity directory, run the following command with the research checkout path.

```text
python audit_sealed44.py --research <research-directory>
```

This audit checks signatures, source regeneration, exact root names for the new results, dependency bindings, coverage, and logged verdicts. It does not rerun Lean. Published receipts are execution attestations. Independent kernel replay is available using a new private signing key.

The batch runner uses a private output directory and a key outside that directory and the checkout. First build the original center cache with `run_center_blocks22.py` using `--local-signer` and the same key. Then run `run_sealed_batches41.py` with `--research`, `--mathlib`, `--commit`, `--out`, `--key-file`, `--original-centers`, and `--workers 2`. The default phase runs the core, centers, eight resumable batches of chunks, ledger, eight batches of shards, and final theorem. Use `--phase verify` for verification of saved final objects. The worker count and pinned inputs are part of the signed batch plan. Resource failures produce signed per-object receipts. Retain the private key across resets.

`run_return_map44.py` independently replays the return-map theorem after verifying the core. Supply the same research, Mathlib, commit, object directory, and key, plus `--source ReturnMapBridge42.lean` and a separate `--out` directory.

The source-only package omits platform-specific `.olean` files and private keys. The optional legacy import path is for the original locally signed port. A fresh replay does not need that path or the policy signing key. Previous failed port attempts and their signed receipts are retained under `failures`. Their logs have local paths removed. The manifest binds each published log to the original log hash.
