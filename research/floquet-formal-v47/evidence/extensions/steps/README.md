# Verified wall steps and local flow

The new proofs interpret the integer tube and exponential checks, establish
first-exit containment, and derive Taylor enclosures for the actual state and
variational equations. The short-interval existence proofs construct an ODE
solution from the rectangular margin and a fundamental matrix from the checked
Jacobian bound. `pilot/Bind0000.lean` applies these results to original row 0.
Its `flow_variation` theorem constructs both objects and encloses the local
fundamental matrix. The initial state must belong to the row's X box and the
elapsed time to its h interval. A derivative of the endpoint map and the
global return and periodic orbit remain open.

The e=20 wall field is separate from the epsilon=0.43, e=5.292434 system.

From the V47 project root, with the pinned Lean and mathlib installed, run

    python -X utf8 -OO evidence/extensions/steps/verify_steps.py --pilot-dir evidence/extensions/steps/pilot --pilot-row evidence/rows/0000/Row0000.lean

The verifier rebuilds the base and compiles the proof modules and pilot. It
checks the Lean and mathlib commits, rejects unapproved axioms, and can write a
new report with `--report`. The separate recorded resource runs used a 2400 MiB
Lean allocation limit. The earlier 1600 MiB analytical build failed and is
recorded in attempts.json. The original row campaign retains its own limits.

`generate_step_shards.py` creates additional integer checks from signed rows.
`generate_step_bindings.py` creates Lean applications that import each original
row and its matching supplemental shard. The pilot shard covers indices 0–24.
Compile the original row modules before compiling their bindings. The source
and receipt hashes in `pilot/input-bindings.json` bind the shard to its inputs.
No complete set of these additional bindings has yet been accepted.
