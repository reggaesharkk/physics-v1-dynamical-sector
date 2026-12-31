# Floquet closure status

The accepted final theorem and recorded strict Nanoda replay are documented in
[the consolidated research report](../floquet-consolidated/README.md) and
[FINAL_ACCEPTANCE.md](../floquet-consolidated/assurance/FINAL_ACCEPTANCE.md).
The historical V47 snapshot below predates the completed closure. Its earlier
open obligations and replay commands are retained for provenance.

---

# Floquet V47 research evidence

This package advances the e=20 Floquet campaign from commit `b998a059d11d453e6a57ea795a77ae4b3ab7410c`. The private checkpoint is identified by SHA-256 in `provenance.json` and is absent from this package. The epsilon=0.43, e=5.292434 bistability system and Geometry of Bounded Agency are separate campaigns.

## Scope

The V47 integer roots preserve the 47 original V45 conjuncts for each row. `FloquetCore.lean` shares the arithmetic definitions and wall proof. Each generated row is checked by the Lean kernel with `decide +kernel`. The original V45 failures remain part of the historical record. Accepted integer roots establish the stated finite arithmetic equalities.

The analytical files prove real interval-operation soundness, the concrete wall enclosure, correspondence for the integer field conditional on tanh enclosure soundness, convolution soundness, the vector-field derivative, normalized Taylor and variational recurrences, a scalar Taylor remainder bound, real exponential and tanh estimates, linear variation uniqueness, and algebraic transverse spectral reductions. The V37 matrix bands imply the displayed spectral bounds. Identification of the actual e=20 flow and return derivative with those bands remains open. The conditional monodromy reduction exposes that obligation explicitly. No actual periodic orbit or unconditional Floquet stability theorem is claimed.

## Dependencies

Use Lean 4.35.0 at `eb6cafb7290e8bd5f2937522d8d804f58f02bafc`. The analytic project pins Mathlib at `56a005855ea17e0b0958f73ec801ae140b0a1679`. The project lock is `lake-manifest.json` and the upstream lock is `mathlib-dependencies.json`. Python 3.12 or newer and `requirements.txt` are needed for the runner. Preserve the Git blob bytes when checking out this directory.

Install the Python dependency and build the analytic project from this directory.

```sh
python -m pip install -r requirements.txt
lake exe cache get
lake build
```

The arithmetic runner uses Lean and Std only. Supply your private checkpoint locally. The runner checks its complete SHA-256 and the nested V37, V44 and V45 generator hashes before generation. Set `CHECKPOINT` and `OUT` to private local locations.

```sh
python -X utf8 campaign.py run --checkpoint "$CHECKPOINT" --out "$OUT" --key-file "$PRIVATE_KEY" --workers 3 --batch-size 8 --timeout 240 --memory-mib 1600
python -X utf8 campaign.py verify --checkpoint "$CHECKPOINT" --out "$OUT"
python -X utf8 collect_evidence.py --checkpoint "$CHECKPOINT" --out "$OUT" --summary snapshot.json
```

Use `--start` and `--stop` for half-open ranges. Each accepted row contains its Lean source, kernel log and signed receipt. Failed attempts are retained under `failures`. The public key is in `policy.json`. The matching private key stays private. Alternatively provide its base64 representation through the `FLOQUET_V47_SIGNING_KEY` environment variable. The runner refuses a key that does not match the policy. Do not publish the key or checkpoint.

After an interrupted run, use one writer for each output directory. Preserve incomplete rows and resume with the same command.

```sh
python -X utf8 prepare_resume.py --out "$OUT"
```

`prepare_resume.py` moves incomplete directories into `interrupted` and leaves completed receipts for verification. A forged or changed completed receipt stops the runner. A changed toolchain binary, generator, chunker, source, input or statement prevents normal resumption. Different platform binaries therefore require separate output directories.

For an independent kernel replay of selected signed sources, use a new audit directory. This also verifies the original receipts and accepts a local Lean binary from another platform at the same pinned Lean revision.

```sh
python -X utf8 recheck.py --checkpoint "$CHECKPOINT" --out "$OUT" --audit-out "$NEW_AUDIT_DIR" --start 0 --stop 1
```

The signature authenticates the original runner’s verdict. Independent replay checks the source with a separately executed local kernel. Replay reports are unsigned and bind the original receipt and local toolchain.

## Tests

Set `FLOQUET_CHECKPOINT` and `FLOQUET_RECEIPT_DIR` to private locations containing the checkpoint and a campaign output with row 0000.

```sh
python -X utf8 -OO -m unittest discover -s . -p test_receipts.py -v
```

The tests cover signature forgery, altered source and logs, wrong indices, missing and duplicate files, weakened statements, changed checkpoints, failure receipts and interrupted-row preservation. The timeout and memory-failure receipt paths are tested with simulated kernel failures.

## Publication boundary

Only reviewed mathematical sources, scripts, dependency metadata, selected kernel evidence and reproducibility instructions belong here. Raw private archives, signing keys, credentials, personal paths and unrelated downloads are excluded. The Colab notebook is pinned to an immutable code commit. It requires the checkpoint in private Drive and the signing key in Colab Secrets for new runs.
