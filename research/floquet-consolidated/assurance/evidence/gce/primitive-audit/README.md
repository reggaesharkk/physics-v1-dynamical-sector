# Floquet primitive audit v3

The existing strict Nanoda run accepted the exact export of
FloquetConcreteLedger.verified_floquet_return. This separate read-only audit
compares the primitive dependency cone with a pinned Lean reference.

The v2 audit found two private Nat helper definitions with different type
fingerprints. Changing exactly the first two outer forallE binder annotations
from default to implicit in the reference reproduces both reported type and
declaration-shell fingerprints. Binder annotations do not affect Lean's
definitional equality. Lean.Meta.isProp classified the reference types as
propositions, so proof irrelevance applies to their values. The audit accepts
only the two precomputed shells for those two names. All other declarations
must match structurally. It checks the exact existing Nanoda receipt, log,
policy, export hash, declaration count and allowed axioms.

This is an additional structural assurance check. It relies on the pinned Lean
reference, Lean proof irrelevance and the existing strict Nanoda verdict.
It does not independently establish checker soundness or the continuous ODE
correspondence. No proof or certificate is regenerated.

## Run on the existing VM

Verify the ZIP SHA-256 supplied separately. Extract into a new directory, then
run bash run_vm.sh. The runner verifies the package manifest, scans the
existing export read-only and writes a new result in the home directory.
It refuses to overwrite an existing result. It does not run Nanoda, publish
anything or stop the VM. A full scan previously took about 103 seconds and
used about 0.9 GiB peak RAM. The exact time depends on the VM.

The result is floquet-primitives-v3-result-7bb6f13.json. MATCH requires every
comparison to pass. INCOMPLETE leaves the original Nanoda ACCEPT untouched.

## Reproduce the small tests

    python3 -B test_v3.py

build_binder_shells.py reproduces the pinned binder shells from reference.ndjson.
It refuses to overwrite an existing file. The original proof classification
and Lean log are included. build_shells.py reproduces that classification
using the pinned Windows Lean executable and rewrites its output files.

## Private archive

After MATCH, bundle.py can create and verify a new private compressed archive
containing the full existing export and evidence. This reads and compresses
the 3.66 GB export and requires additional disk space. It is optional.

    python3 -B bundle.py --out "$HOME/floquet-7bb6f13-private-v3.tar.gz" \
      --audit-result "$HOME/floquet-primitives-v3-result-7bb6f13.json"

The archive and its checksum are created without overwriting existing files.
Preserve the original VM evidence. Do not stop the VM until any desired
private copies have been verified.
