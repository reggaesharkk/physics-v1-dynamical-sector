# V47 section domain and sharded Floquet proof

The e=20 wall configuration is separate from the epsilon=0.43, e=5.292434
bistability configuration. These files concern only the former.

`SectionDomain` constructs a convex transverse disk and proves that the archived
offset intervals cover it. The normal interval has zero width. Ambient spatial
derivatives are supplied by the certified step flows, so the argument does not
require the disk to be an ambient neighborhood.

`SectionFloquet` derives the periodic trajectory and fixed-time monodromy from
the exact step certificates and integer affine checks. `SectionAttraction`
establishes the return-iterate error bound with factor 1/10. `ShardedAssembly`
and `ShardedFloquet` assemble 48 blocks of 50 steps using bounded indexing.
The theorem retains the actual per-step certificates, affine equalities,
boundary joins, center relations, and terminal equalities as inputs. It does
not assert that all 2,400 concrete inputs have been checked.

`ArchiveSectionStart` binds the initial offsets, matrix, center and residual to
the first accepted affine shard. `ArchivedSectionEnd` checks the terminal
endpoint, center and matrix against the authenticated V37 terminal literals.
The latter also gives a binding lemma for the terminal frame. The generator
`generate_section_end11.py` reads only the terminal row from the authenticated
private checkpoint and does not replay the integration.

`domain-verdict11.json` records the seven new module verdicts, source and log
hashes, timings and sampled working sets. Its origin is a build against retained
local dependencies. Only the listed standard axioms occur. The independent
source verifier rebuilds the entire dependency graph with a pinned commit.
The separate `reproduction-campaign8.json` records the earlier fresh 92-module
rebuild and its 348 checked roots.

From a checkout at the published commit, with Lean 4.35.0 and the pinned
Mathlib revision installed, run the following command from the package root.
Replace `COMMIT` with the full published commit and `MATHLIB` with the local
Mathlib project directory.

```text
python -X utf8 evidence/extensions/sensitivity/verify_domain11.py --project MATHLIB --commit COMMIT --report domain-rebuild.json
```

Use `--plan-only` to check the pinned source plan without compiling. To compare
the generated terminal source with the private archive, run

```text
python -X utf8 evidence/extensions/sensitivity/generate_section_end11.py --checkpoint CHECKPOINT --source evidence/extensions/sensitivity/ArchivedSectionEnd.lean --check
```

`campaign11-snapshot.json` records the signed local receipts observed during
the audit. The real-object counts cover distinct indices and the compact
objects were decompressed and hashed. A snapshot does not replace a complete
shard or full-orbit proof. The original checkpoint and signing key remain
private.
