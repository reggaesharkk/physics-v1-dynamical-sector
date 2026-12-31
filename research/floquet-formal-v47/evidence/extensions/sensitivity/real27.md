# Concrete real-flow bindings

`ConcreteCenter0000` binds the first affine frame to the real step, initial
center, initial matrix and offset. `BindReal0134` binds row 0134 to its affine
frame. `RealBind0130` checks five consecutive bindings in one kernel run.
The source, log and measurement reports accompany each pilot.

`generate_real_batch27.py` emits five exact `StepCertificate` declarations for
each aligned batch. `run_real_batches27.py` authenticates the original root,
real-step source and signed center block, checks their exact statements, and
compiles the bindings under bounded time and memory. It records signed failures
and resumable successes. `--rebuild-inputs` rebuilds signed source-only inputs
with the local Lean toolchain and caches the resulting checked objects. This is
useful when the original objects are unavailable or were built on another host.

Let `R` be the clean pinned research checkout, `C` its full commit, `M` the pinned
Mathlib checkout, `B` a completed center-build directory, and `O` a separate
output directory. Pass each disjoint signed real-source `rows` directory using a
separate `--real-roots` argument. `--start` and `--stop` must be multiples of five.

```text
python -B R/evidence/extensions/sensitivity/verify_center_sources27.py --research R
python -B R/evidence/extensions/sensitivity/verify_real_pilot27.py --research R
python -B R/evidence/extensions/sensitivity/run_real_batches27.py --research R --commit C --mathlib M --center-build B --real-roots REAL_ROWS --out O --start 130 --stop 135 --rebuild-inputs --local-signer --key-file PRIVATE_KEY
python -B R/evidence/extensions/sensitivity/run_real_batches27.py --research R --commit C --mathlib M --center-build B --real-roots REAL_ROWS --out O --start 130 --stop 135 --rebuild-inputs --local-signer --verify-only
```

The local signer creates its key outside the checkout and output directory. Its
receipts are local evidence and do not authenticate under the repository policy
key. A center build made with a local signer is recognized separately. Production
receipts require the policy signing key. Each parallel worker must use a distinct
output directory and a disjoint range.

`run_center_batches23.py` partitions center blocks across up to four workers
after a seed build has completed. The launcher verifies each copied signed object
before reuse. Keep the seed and worker outputs private. Its `--verify-only` mode
checks the saved worker receipts. See `center22.md` for the seed commands.

These bindings cover only rows with accepted real-flow inputs. They do not prove
the full return-map theorem. Remaining real steps, all center joins, terminal
identities and a concrete application of `sharded_floquet_simple` are required.
