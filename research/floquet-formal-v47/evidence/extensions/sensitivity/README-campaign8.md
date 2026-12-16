# V47 periodic trajectory and retained Lean objects

`PeriodicFloquet.validated_floquet_periodic` derives a periodic ODE solution,
its fixed-time derivative, a nonzero neutral direction and the strict modulus
bound for other eigenvalues. The theorem uses the e=20 configuration. It takes
checked step certificates, affine recurrences and neighborhood conditions as
inputs. The complete concrete 2,400-step instantiation remains open.

`verdicts-campaign8.json` and `kernel-logs-campaign8/` record the exact kernel
verdicts for the nine new modules. The center endpoint provenance binds the
extracted intervals to row 2399 and the private checkpoint SHA-256. The private
archive and signing key are excluded.

`neutral_campaign_olean.py` retains each compiled object with its signed receipt,
source and log. Resumption checks the signature, bound hashes, exact source
plan and toolchain. The object hashes are platform-specific. The published
samples contain source, logs and signed receipts. The objects remain local.
The dependency manifest for those samples identifies the existing local build.
Create a new dependency manifest for a new platform with
`make_dependency_manifest.py --build-report` after building the pinned sources
with `build_analytic7.py`. A new signed campaign requires the private signing
key corresponding to `policy.json`. Keep that key private.

`watch_real_steps.py` advances when signed integer rows become available.
Timeout, memory failure and other failed attempts are retained separately.
`test_olean_resume.py` tests corrupted signature, source, object and log,
missing objects and unexpected files on disposable copies.

To check the published samples, install `cryptography` and run
`python verify_samples8.py --research <research-root>`. Add `--objects <rows-dir>`
to check retained local objects when available. The sample verifier checks
signatures, source and log hashes, integer input bindings, statement hashes,
dependency identities and axiom verdicts.

Rebuild the analytical theorem with
`python verify_campaign8.py --commit <full-commit> --research <research-root> --project <pinned-lake-project> --report <new-report>`.
The verifier checks the archived logs and rebuilds the dependency graph in a
fresh directory. Lean 4.35.0 and the pinned mathlib commit are required.
`FloquetV47e.ipynb` pins the earlier recovery commit and runs the source-only
real-step campaign. It was syntax checked locally.

`campaign8.json` is a path-free snapshot of locally verified signed receipts.
The snapshot records 1,792 integer roots, 32 shards in each of the tube,
inflated and affine campaigns, and 12 retained real-step objects. It is a
snapshot, not a certificate of completion. `audit_snapshot8.py` checks local
receipts and objects before producing a new snapshot. The previously published
sources and receipts remain unchanged.

The epsilon=0.43, e=5.292434 bistability system and Geometry of Bounded Agency
campaign remain separate.
