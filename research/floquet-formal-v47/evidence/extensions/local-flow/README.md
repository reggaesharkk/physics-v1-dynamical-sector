# Local flow extension

`LocalFlow.lean` proves local existence and uniqueness for the real e=20
field, smoothness of solutions on open sets, and their normalized coefficient
and tanh recurrences. `wall_local_flow` specializes the existence result to the concrete
wall. `flow_components` identifies the three scalar equations.

The results are local. They do not establish a periodic orbit, the concrete
validated tubes, the full return map, or Floquet stability. The e=20 field
remains separate from the epsilon=0.43 bistability system.

From the V47 project directory, install the pinned dependencies and run

```sh
lake build
lake env lean -R evidence/extensions/local-flow evidence/extensions/local-flow/LocalFlow.lean
```

The kernel verdicts and source hash are in `verdicts.json`.
