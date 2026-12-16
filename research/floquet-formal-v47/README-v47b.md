# Floquet V47 analytical update

This update continues the published V47 campaign on the research branch. It preserves the earlier signed row receipts, the private checkpoint binding and the original four pilot roots. The e=20 field is separate from the epsilon=0.43, e=5.292434 bistability system.

## Verified results

- `IntervalExponential`, `IntervalDivision` and `IntervalHyperbolic` prove soundness of the integer exponential and tanh evaluators on the stated bounded input range.
- `FieldEnclosure.wall_field_sound` encloses the real e=20 field using the concrete wall coefficient and explicit input range bounds.
- `JetDynamics` proves the normalized coefficient identities for the field and auxiliary tanh jets.
- `SmoothFlow.solution_coeff_step` derives the real coefficient recurrence for solutions of the field equations. `SmoothFlow.flow_contDiff` establishes finite-order smoothness from the differential equations.
- `HornerBridge` relates the integer vector Horner evaluator to its real counterpart for enclosed coefficients and a valid coordinate.
- `IntervalCorrespondence` now requires the two local tanh enclosures explicitly. `FieldEnclosure` supplies them from the bounded evaluator theorem. The earlier global tanh premise was too strong to use for the capped evaluator.

The remaining obligations include concrete tube validity, derivative remainder bounds, matrix evaluator correspondence, accumulation across the integration steps, periodic orbit and return-map identification, and the unconditional Floquet stability theorem. The spectral reduction still uses the V37 bands. No accepted integer root or historical result has been redefined.

## Reproduce

Install the pinned toolchain and dependencies described in `README.md`, then run `lake build` from this directory. The aggregate module is `FloquetAnalysis`. Individual kernel verdicts and source hashes are recorded in `evidence/analytic-v47b-verdicts.json`. The source proofs use only the standard Lean axioms reported there.

`SHA256SUMS-v47b` covers the current published directory, excluding itself. The earlier `SHA256SUMS` applies to commit `0391da15e0d0740124338bff758c282ca7d86404`. Original versions of the four updated files are preserved under `evidence/history/v47a-source/` for offline verification of that manifest. The original signed receipt files and earlier snapshots remain unchanged.

Run `python -X utf8 -OO verify_package.py` to verify both manifests.

The original notebook remains pinned to commit `0391da15e0d0740124338bff758c282ca7d86404`. Use `FloquetV47b.ipynb` for the updated campaign. Its source commit is pinned in the notebook and its SHA-256 is published alongside it. The analytical update does not change the bound generator, source template, toolchain or receipt policy. New Colab runs require the private checkpoint and the matching signing key in Colab Secrets. The key and checkpoint are never included in this package.

For local runs and verification, invoke `checked_campaign.py` with the same arguments as `campaign.py`. It rejects noncanonical, duplicate and out-of-range row names before invoking the receipt verifier. Run mode preserves incomplete rows before resuming. Use a single writer per output directory.

```sh
python -X utf8 -OO -m unittest test_resume_layout.py -v
python -X utf8 checked_campaign.py run --checkpoint "$CHECKPOINT" --out "$OUT" --key-file "$PRIVATE_KEY" --workers 3 --batch-size 8 --timeout 240 --memory-mib 1600
python -X utf8 checked_campaign.py verify --checkpoint "$CHECKPOINT" --out "$OUT"
```
