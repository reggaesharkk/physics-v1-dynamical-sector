# Astra ledger replay

The public audit and checker are pinned to
[`d406f5a74dcc16a62fc2d102fd6d6c32de7e295b`](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/d406f5a74dcc16a62fc2d102fd6d6c32de7e295b/research/multiplicity/README.md).
The checker was run with Python optimization levels `-O` and `-OO` against
the local NEON-02 ledger with SHA-256
`59779fe338fa70166cede1652ee47d9df8f2d4202256b75b7eceac108942294f`.
Both runs exited 0 and printed the following.

```text
reverse join 4980
5000 tubes; 4999 joins; 1641 decreasing / 400 convex / 2959 increasing; ends above b
inner [4979]
outer [13]
fold [1840, 1841]
PASS: ledger implications only
```

This checks implications of the supplied interval bounds. It does not
reintegrate the ODE, prove the bounds in Lean, or exclude off-graph cycles.
The audit concerns the width 0.43 bistability configuration and supplies
no certificate for the e=20 configuration.
