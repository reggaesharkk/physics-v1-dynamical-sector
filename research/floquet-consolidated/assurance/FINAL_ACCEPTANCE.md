# Final consolidated Floquet independent assurance

## Verdict

**ACCEPT** for the exact formal declaration `FloquetConcreteLedger.verified_floquet_return` at checkpoint `7bb6f1328c5020e707f7250e0bdb5317b4d76f93`, on the strength of the preserved Lean acceptance and the recovered, strictly checked Nanoda execution. The present audit independently checked the evidence, identities, coverage, source correspondence, primitive comparison records and hashes. It reused the completed kernel runs and did not execute either kernel again.

**PARTIAL** for independently reproducible source-to-binary provenance of the checker and exporter, and for any stronger identification with a canonical first-return map or an external physical model. These are outside the exact formal conclusion. Claims of first-return minimality, global stability or results for other parameters are **REJECTED as established claims** by this evidence.

The verdict is conditional on the correctness of the pinned kernels, exporter, reference toolchain and the authenticity of the historical execution records. SHA-256 and the archived receipt signatures establish binding and integrity within the preserved evidence. They do not provide remote execution attestation.

## Exact statement

```lean
FloquetConcreteLedger.verified_floquet_return :
  FloquetReturnData.sectionPeriodicReturnSimpleConclusion
    ((2400 : ℝ) * FloquetBridge.nominalTime)
```

The exact expanded proposition is preserved in [conclusion-definition.lean.txt](evidence/preserved/historical/conclusion-definition.lean.txt). The [final source](evidence/preserved/modules/VerifiedReturn57.lean), [ledger source](evidence/preserved/modules/ReturnLedger72.lean), [printed theorem](evidence/preserved/historical/theorem-statement.txt) and [Lean axiom log](evidence/preserved/historical/audit-lean.log) are included. The source was reproduced from the checkpoint's pinned generator and the exported type's syntactic spine was inspected independently. Its head, real multiplication, numeral 2400 and nominal-time constant match. Typeclass instance interpretation remains covered by the pinned exporter and kernel.

The conclusion existentially supplies a map `P`, section coordinate `u` and real matrix `M`. Put `x = sectionEmbed u` and `t = crossingTime (P x)`. It places `u` in the specified closed section ball, proves `0 < T+t` and `-capD < t < capD`, and supplies an ODE solution segment for each `z ∈ sectionDomain` from `z` to `signedCap (P z) t` at time `T+t`. The segment has the stated derivative on the closed interval. At `x` the endpoint is `x`. The fixed-correction endpoint map has derivative `stateMatrix M` at `x`, and `M` satisfies the certified enclosure `MatRel capN (matrixList M)`.

The vector field at `x` is nonzero and fixed by `M`. Each complex eigenvalue with a nonzero eigenvector is 1 or has modulus below 1. The generalized-eigenvector condition forces the flow-direction eigenspace to be one-dimensional and rules out a nontrivial Jordan chain at 1. The defined section return map has the displayed projected derivative at `u` with operator norm at most `1/10`. The full proposition is the authority for all quantifiers and hypotheses.

The nominal total time is exactly `9302297677999547 / 10^15 = 9.302297677999547`. The solution segment's duration is `T+t`, with `capD = 10^(-7)`. The theorem has no free numerical-certificate assumption. Its formal field is `stateField wall` on `(g,h,i)` with

```text
g' = i*(1-g)-g
h' = g*(2-h)-wall*tanh(h)
i' = 20*tanh(i)*(g*(2-h)-wall*tanh(h))+1-i
wall = 1/(2*tanh(1))
```

## Obligation ledger

| Obligation | Verdict | Evidence and scope |
|---|---|---|
| Checkpoint and historical preservation | ACCEPT | Original ZIP and recovered GCE archive SHA-256 values verified. The checkpoint Git tree, pinned formal sources and historical failed attempts are preserved. |
| Concrete rows and shards | ACCEPT | All 2,400 signed row receipts, source and log hashes were checked. Rows cover 48 shards and 12 groups. The root and port kernel records are bound to the preserved sources and compiled objects. |
| Dependency binding | ACCEPT | 898 signed node records were reconstructed and checked, including 90 legacy name/olean prefix digests. The final dependency list contains 897 distinct nodes. The 4,490 compiled-object index entries match the archive manifest and 65 critical .olean files were directly rehashed. The original full-package verification and the full ZIP hash cover the remaining compiled objects. |
| Four analytical ports | ACCEPT | Source transformations and the final generated source match byte for byte against Git-bound originals. The 15 port roots and the final root have the recorded Lean acceptance and transitive axiom reports. |
| Declaration and axiom coverage | ACCEPT | The complete 3,662,651,274-byte export was hashed within the recovered archive. One exact root record was located. The recorded strict run checked 1,001,529 declarations with exit 0. The driver scanned the stream's axioms, and the permitted set is exactly `Classical.choice`, `Quot.sound` and `propext`. |
| Primitive consistency | ACCEPT | The pinned V3 comparison reports MATCH for the 513-declaration primitive dependency closure. 511 declarations matched structurally and two proof-valued differences passed the recorded proof-irrelevance and binder-annotation checks. No unresolved entries remained. |
| Strict independent kernel | ACCEPT | Recovered Nanoda 0.4.19 receipt, strict configuration and matching log report no typechecker errors. The log reports one pretty-printer error, “Unable to print axioms”. The separately checked stream axiom list and strict policy provide the axiom evidence. |
| Source-to-binary reproduction | PARTIAL | Source revision, version and binary hash are pinned. A reproducible build tying the exact Linux binaries to the inspected source was not established. |
| Stronger dynamical and external claims | PARTIAL | The exact local conclusion is established. Additional claims listed below need separate proofs or external model validation. |

## Analytical ports and ODE bridge

The [source correspondence](evidence/source-correspondence.json) binds the four accepted ports to their original sources. The [scope sources](evidence/scope-sources) preserve the definitions of the field, step certificates, signed return, section and local flow.

- `SignedReturnJoint72` supplies the signed-flow and crossing-time derivative results, including the projected return derivative. Six roots were audited.
- `ReturnFloquet72` supplies the certified projected matrix and return-derivative norm bounds. Two roots were audited.
- `ReturnInterior72` supplies the centered residual, fixed derivative, interior fixed point and simple Floquet conclusion. Four roots were audited.
- `ReturnLedger72` assembles the validated steps and sharded ledgers into the section-periodic conclusion. Three roots were audited.

The recorded chain connects integer interval computations to real enclosures, Taylor bounds, step solutions and derivatives, and their composition. The final theorem supplies a solution segment from `x` back to `x`, so a nonstationary closed ODE trajectory segment is established for the formal field. The theorem's specified section map and its derivative are established at the fixed point.

The exact proposition uses `signedCap` and `crossingTime`, which have fallback values outside their certified domains. The proposition supplies the stated solution segments for `sectionDomain` and the stated fixed endpoint at `x`. It does not assert a global flow, minimal positive return time, absence of earlier section crossings, global basin, or nonlinear orbital asymptotic stability. It also does not independently characterize arbitrary `P` as a time-`T` flow on all states or identify the displayed derivative with a separately defined canonical global monodromy operator. A canonical first-return identification would need explicit flow uniqueness, crossing exclusion and branch-identification statements in the required domains. The physical identification of this formal vector field with any external model remains an external obligation. The separate `epsilon=0.43`, `e=5.292434` configuration is outside the theorem.

## Primitive and checker evidence

The [strict acceptance receipt](evidence/gce/full-7bb6f13/ACCEPT.json), [strict configuration](evidence/gce/full-7bb6f13/1797839955948934953/strict.json), [Nanoda log](evidence/gce/full-7bb6f13/1797839955948934953/nanoda.log) and [primitive result](evidence/gce/primitive-audit/result.json) are preserved. The [audit observations](evidence/gce-observations.json) bind them to the recovered export. The checker ran with 8 threads, stdin, hard errors for unpermitted axioms, unsafe all-axiom permission disabled, and the natural-number and string extensions enabled.

The two proof-valued comparisons concern `_private.Init.Data.Nat.Basic.0.Nat.add_le_add_left.match_1_1` and `_private.Init.Data.Nat.Basic.0.Nat.le.dest.match_1_1`. The pinned Lean reference marks both types as propositions. The certified comparison accounts for two outer binder annotations and checks the corresponding type and shell hashes. Lean proof irrelevance applies to proofs of the same proposition. The recorded V3 comparison has no unresolved items. This is a structural and proof-irrelevance audit of the named primitives, subject to Lean's reference definitions and the comparison procedure.

The V3 root list has 33 candidate primitive names. `Nat.lor`, `Nat.xor` and `String.mk` do not occur in the export. The inspected Nanoda source's cached-name list includes the first two absent names. Their absence does not add an axiom or a declaration to the checked stream. The [source audit](evidence/gce/primitive-audit/nanoda-source-audit.json) pins the inspected source revision. Reproducible source-to-binary provenance and a formal soundness proof for the independent checker and exporter remain unestablished. Builtin extensions, the exporter, the primitive comparator and the reference toolchain remain in the trust boundary.

The recovered Nanoda run took 10,201.03 seconds with a peak of 5,212,368 KiB. The export took 310.05 seconds with a peak of 14,652,612 KiB. No successful computation was repeated during this audit. The recorded checker binary SHA-256 is `c240b74c152a6b5f5a3abc51045d325effff746b6db40d2fe46b84a10bd63610`. The recorded exporter SHA-256 is `51fbcd9a90f152d4a166984fe03416a007ba0e69ecd45352dbd1cc269225e5d2`. The pinned Lean revision is `eb6cafb7290e8bd5f2937522d8d804f58f02bafc` and mathlib revision is `56a005855ea17e0b0958f73ec801ae140b0a1679`.

## Evidence identity and limitations

| Artifact | SHA-256 |
|---|---|
| Original 7,434,587,231-byte ZIP | `2295296aa8eb7fcef5f254eba73d3486ed82c733c23516765c4242405802c337` |
| Recovered 822,740,553-byte GCE archive | `96c215ad5d4e2141eaefd6c736bb3486df0c1c851a8238f88cb81314f62ef88a` |
| Full export | `98da461c6a8fbdd6dd1af3323e9510f08ed1a4182efbad7bd54b2b4ef5c289cc` |
| Strict acceptance receipt | `469ffc2029a3942ba47afd747f6a531f8a180feef3d590c4b2c8cf3465031b26` |
| Nanoda log | `c7f05778a787e77dc397fa211854638fb0403cf97ce24af252eee4f9c0ba314d` |
| Final Lean source | `df91c75132d4aa752ca683b27a1301567b68a750b4d7bc7781fcafa5cceb4cf7` |
| Final compiled Lean object | `bcdc1e08e7ae3c548bacbc4128db09f62975a4a835062cf0237210b6996c5675` |

The original archive's historical package verdict recorded the independent kernel as NOT_RUN at the time of packaging. The later recovered GCE ACCEPT receipt and V3 MATCH record resolve the corresponding execution and primitive-comparison obligations. Historical failed attempts and earlier INCOMPLETE results remain preserved. The [dependency bindings](evidence/dependency-bindings.json), [preserved observations](evidence/preserved-observations.json), [runner history](evidence/runner-history-binding.json) and [export type shape](evidence/export-type-shape.json) provide the supporting detail.

The archive hash anchors the recorded run and the exact bytes. The source-to-compiled and compiled-to-export relationships rely on the pinned build and export processes and their preserved receipts. A successful checker run alone cannot independently authenticate the origin of an arbitrary export. The source, policy and dependency checks constrain that relationship, and the execution provenance remains a trust assumption.

## Reproduction of this evidence audit

The scripts use the original local archive paths recorded at their top. They perform read-only checks on those archives and write evidence only within this directory. The full-stream inspection and ZIP hashing read the large archives and may take time. None of these commands invokes Lean or Nanoda or regenerates certificates.

```powershell
python -B audit_preserved.py
python -B audit_sources.py
python -B audit_scope_sources.py
python -B audit_runner_history.py
python -B inspect_gce.py
python -B inspect_export_type.py
python -B audit_gce_receipts.py
python -B finalize.py
python -B finalize.py --verify
```

For a quick integrity check of this consolidated package, run `python -B finalize.py --verify`. [SHA256SUMS](SHA256SUMS) covers the report, verdict, scripts and included evidence. It excludes itself. The large original archives and full export remain at their original paths and are identified by the hashes above.

No publication, merge, release or DOI changes were made.
