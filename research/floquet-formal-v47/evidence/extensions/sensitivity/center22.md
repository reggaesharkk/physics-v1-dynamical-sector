# Exact centers for the affine ledger

`PointCenters.lean` proves that the dyadic lower endpoints selected from a
three-coordinate integer center lie in their real center box and in the
corresponding real step tube when `CenterCheck` holds. `CenterBlock0000.lean`
uses the signed affine input for rows 0000–0049 and proves its frame checks,
center checks, real center correspondence, tube membership and dimension.
The five block roots and the generic root were accepted by Lean 4.35.0.
Their logs, source hashes and resource measurements are included.

The block generator preserves the original affine declarations and gives each
block its own namespace. It checks the signed input and exact statement hash
before producing the source. The runner authenticates the original input,
pins its dependency closure and records the compiler, generator, source,
dependency objects and resource limits in signed receipts. It rejects changed
receipts and checks the kernel axiom output on resume. A fresh run needs a
signing key matching `policy.json`. The private key is never distributed.
With no `--base-objects`, all project dependencies are built from source.
Optional base objects must match the published dependency manifest exactly.
Mathlib must already be built at the pinned commit, with Lean and Lake on PATH.

From a clean checkout, let `R` be the absolute path to
`research/floquet-formal-v47`, `M` the pinned Mathlib checkout and `C` the full
checkout commit. Use a separate writable output directory `O` and private
signing-key file `K`. Use `--local-signer` for an independent local replay. It
creates `K` when absent and labels the receipts as locally signed. These receipts
carry no authority under the repository policy. Keep `K` outside the checkout and
output directory. The range below covers the 44 currently published affine
shards. Later shards require their own signed inputs.

```text
python -B R/evidence/extensions/sensitivity/verify_center_pilot22.py --research R
python -B R/evidence/extensions/sensitivity/run_center_blocks22.py --research R --commit C --mathlib M --out O --key-file K --local-signer --start 0 --stop 44
python -B R/evidence/extensions/sensitivity/run_center_blocks22.py --research R --commit C --mathlib M --out O --local-signer --start 0 --stop 44 --verify-only
```

The pilot JSON files record local kernel runs and are bound to their source and
log in `center22-provenance.json`. The first block does not establish the
remaining 47 blocks, real ODE step certificates, endpoint joins, or the numeric
Floquet stability theorem. Keep the e=20 configuration separate from the
epsilon=0.43, e=5.292434 bistability configuration.
