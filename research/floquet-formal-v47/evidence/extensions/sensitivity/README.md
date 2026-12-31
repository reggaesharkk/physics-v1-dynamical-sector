# V47 analytic and affine snapshot

This snapshot contains 1102 accepted roots, including the four original pilots.
The new signed coverage is 21 tube shards, 20 inflated-margin shards and 21 affine shards.
The snapshot leaves 1298 root checks outstanding. Exact indices and
measurements are in `evidence/snapshots/campaign5.json`.

The affine bookkeeping preflight checked all 2,400 archived recurrences and joins.
Its digest is `94eb591378ae2fb4dbf99dff34ae6f6e0d4a869a69ff73dc8e706f311697e37f`.
The signed Lean affine shards cover the indices in this snapshot only. They bind
the source literals to the original accepted root and reject altered receipts.

`sensitivity/CanonicalStep0000.lean` proves a real wall-flow step with a common
endpoint map, the center enclosure and the derivative enclosure for every initial
point in the certified box. `FlowChain.lean` proves composition of step derivatives
and interval matrices. These general theorems do not yet instantiate the complete
2,400-step return and Floquet certificate. The e=20 system remains separate from
the epsilon=0.43, e=5.292434 bistability work.

Use `verify_sensitivity.py --project <pinned Lake project> --research <research root>
--report <new report path>` to rebuild the analytic pilot. The script checks both
commits, rejects forbidden proof tokens and records kernel verdicts and resources.
Run the affine campaign with `--project` set to the research root, `--steps` set
to `evidence/extensions/affine`, and the original private checkpoint supplied locally.
The `run` and `verify` actions use the same signed shard format. The private
checkpoint and signing key are never included here. `resume-tests.log` records the
negative controls. The intermediate V47c notebook is pinned to the parent commit.
