# Physics v1.5 Floquet closure

The preserved checkpoint is `7bb6f1328c5020e707f7250e0bdb5317b4d76f93`. Its complete Git ancestry is retained. The exact theorem is

```lean
FloquetConcreteLedger.verified_floquet_return :
  FloquetReturnData.sectionPeriodicReturnSimpleConclusion
    ((2400 : ℝ) * FloquetBridge.nominalTime)
```

The recorded Lean 4.35.0 kernel accepted the theorem and the four analytical ports. The recovered strict Nanoda 0.4.19 run accepted the 1,001,529-declaration export. The permitted axioms are `Classical.choice`, `Quot.sound` and `propext`. The primitive comparison matched 513 declarations, including two proof-valued differences justified by the recorded binder and proof-irrelevance checks. The Nanoda log reports one pretty-printer error while reporting no typechecker errors. The separately audited stream supplies the axiom list.

## Evidence

- [Final acceptance](assurance/FINAL_ACCEPTANCE.md), [verdict](assurance/verdict.json) and [assurance hashes](assurance/SHA256SUMS)
- [Signed node index](nodes-index.json), [checkpoint dependency bindings](assurance/evidence/dependency-bindings.json) and [original index](assurance/evidence/preserved/evidence-index.json)
- [Archive identities](archive-references.json), [historical attempt index](history-index.json) and [preserved attempts](history/)
- [Branch audit](BRANCH_AUDIT.md), [branch and CI snapshot](branch-audit.json) and [historical manifest checks](branch-manifest-audit.json)
- [Legacy manifest correction](legacy-manifest-correction.json) and [original checkpoint documents](history/v47-checkpoint-docs/)

The 2,400 signed rows remain in [V47](../floquet-formal-v47/evidence/rows/). The four port sources and final source are in [verdict75](../floquet-local-closure67/verdict75/). The node index binds each of the 898 accepted source, receipt and log records to its original compiled-object hashes. The 48 shards and 12 groups cover all rows. The node sources that were absent from the checkpoint are included as Lean text. Historical attempt sources, logs and receipts are retained separately.

## Scope and boundaries

The proposition supplies a local ODE solution segment that closes at a section point, a certified fixed-correction derivative matrix, its Floquet spectral and generalized-eigenvector conditions, and the projected derivative of the defined section map with norm at most 1/10. The actual duration is the nominal total plus the signed crossing correction. The formal field uses `wall = 1/(2*tanh(1))` and the coefficient 20. See the exact expanded definition in the final acceptance report.

The theorem does not assert minimal positive return time, a globally defined first-return map, global basin or nonlinear orbital asymptotic stability. Identification with an external physical model remains separate. Source-to-binary reproducibility for the checker and exporter was not established. The recorded toolchain, primitive references, exporter, checker and authenticity of historical execution remain trust assumptions. The source and compiled-to-export relationships rely on the pinned build and export records.

[Claude's PR #10](https://github.com/reggaesharkk/physics-v1-dynamical-sector/pull/10) concerns the fold-to-Hopf classification at widths `E_y = E_z = 0.43` and gains near `5.2924`. Its parameter region, interval certificates and claims are distinct from this coefficient-20 formal return theorem. Neither result transfers to the other configuration without a separate identification proof.

## Reproducible evidence checks

Use Python 3.12 and `cryptography==46.0.3` from the repository root.

```sh
python -m pip install --only-binary=:all: cryptography==46.0.3
python -B research/floquet-consolidated/test_controls.py
python -B research/floquet-consolidated/verify_consolidated.py
```

The verifier checks file hashes, Ed25519 signatures, row coverage, source and log bindings, dependency digests, the compiled-object index and the recorded GCE acceptance. The V47 additions are also bound to a captured Git commit and its 38 required tree objects in [the Git provenance snapshot](remote-v47-git-objects.json). This check can run after the old V47 branch is removed. The original checkpoint must be an ancestor of the checked-out head. CI additionally checks the exact event head. These checks do not rerun a kernel or inspect the absent compiled objects and full export. The historical archive checks and the earlier strict kernel run are described in the final acceptance report.

The original replay drivers and strict configuration are preserved in `assurance/evidence/gce/`. Full independent replay requires the separately preserved compiled objects, pinned tool binaries and complete export or its original compiled inputs. The archived scripts may require their original local paths. Do not run the costly replay in ordinary CI. No signing key is included.

The [top-level manifest](SHA256SUMS) covers this directory and excludes itself. After intentional, reviewed edits, regenerate it with `python -B research/floquet-consolidated/build_manifest.py --write`. The original V47 manifest had four stale source hashes. A new manifest corrects those entries and the updated README, while the original remains in the checkpoint and in the historical documents directory.
