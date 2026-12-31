# Colab consolidation

`colab_split15.py` checks the pinned checkout, private checkpoint, signed source
receipts and analytic dependency bundle before running new kernel checks.
It preserves prior output, records selected and alternate signed integer
receipts, and writes new results to a private per-commit directory. Run one
runtime per output directory. The signing key remains in a Colab Secret.

The adapter verifies historical shard sources with their recorded toolchains.
New shard checks use the current pinned kernel. Historical real-step sources
and split certificates are verified and reused. Their compiled objects are not
included in the public evidence. New split objects are stored compressed in the
private output. A complete final assembly still requires the corresponding
compiled objects and all concrete joins.

Use `--action verify` to require complete coverage without new kernel checks.
Use `--check-only` to check the published sources and available historical
integer receipts. `--previous-rows` accepts an earlier private integer output
directory. Conflicting signed inputs fail closed. Published sources and the
original checkpoint are never modified.

The notebook pins an exact source commit and the Lean and Mathlib revisions.
Its kernel checks and the full Colab runtime must be run by the owner with the
private checkpoint and signing secret. The local source checks do not establish
the full 2,400-step Floquet stability conclusion.
