# Concrete prefix and compact Lean objects

`FloquetPrefixPilot.prefix_two` combines the signed real certificates for rows 0
and 1 with the first signed affine shard. It constructs a two-step ODE trajectory,
its Fréchet derivative and transport of the autonomous tangent. Its initial
state is the exact integer center of row 0. It does not establish the full
2,400-step periodic orbit.

`prefix-verdict10.json` records the accepted roots and measured kernel run.
The direct input object hashes describe the local build. `verify_prefix10.py`
checks the published source and signed inputs, then rebuilds the complete graph
in a fresh directory. Run it with `--commit <full-commit> --research
<research-root> --project <pinned-lake-project> --report <new-report>`.
Use `--plan-only` to verify the source plan without compiling.

`neutral_campaign_compact.py` stores each new Lean object with lossless zlib
compression. The signed receipt binds the compressed and uncompressed hashes,
size, source, statement, input, dependencies and toolchain. Resumption checks
the signature and both representations. `--action materialize --materialize-dir
<local-dir>` restores verified objects for Lean imports. Earlier uncompressed
objects remain unchanged. A separate output directory can hold the remaining
indices. `watch_compact_steps.py` supports an explicit start index.

`test_compact_olean.py` tests bounded decoding and overwrite rejection.
`test_compact_resume.py` exercises a signed row, materialization and corrupt
receipts on disposable copies. `verify_samples10.py` verifies the published
compact sample without the private checkpoint. Add `--objects <rows-dir>` to
check the locally retained compressed object.

`audit_snapshot10.py` verifies local receipts and objects and emits a path-free
snapshot. The snapshot is partial and does not replace the complete source
evidence or the remaining kernel checks. The e=20 configuration remains separate
from the epsilon=0.43, e=5.292434 bistability system and Geometry of Bounded Agency.
