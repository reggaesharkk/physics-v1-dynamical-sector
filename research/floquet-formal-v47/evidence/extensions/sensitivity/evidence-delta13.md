# V47 signed evidence delta

The delta synchronizes the 603 previously unpublished integer root receipts,
35 additional tube, inflated and affine shards, and 50 real-step source
receipts selected from the audited local campaign and the two additional compact
pilots. The exact indices and receipt hashes are in `campaign13-index.json`.
The prior evidence and failed attempts remain unchanged.

Only Lean sources, mathematical inputs, signed receipts and kernel logs are
included. Platform-specific `.olean` objects, private keys and the original
checkpoint remain private. A signed receipt binds each object's hash even when
the object is not included in the public source package.

From the package root, verify signatures, source and generator hashes, statement
hashes, log verdicts and the snapshot coverage with

```text
python -X utf8 evidence/extensions/sensitivity/verify_delta13.py
```

Add `--checkpoint CHECKPOINT` to check the integer source bindings against the
authenticated private archive as well. This verification does not replay the
integration or invoke Lean. Kernel checks can be rerun with the existing V47
campaign scripts and the pinned Lean and Mathlib versions.
