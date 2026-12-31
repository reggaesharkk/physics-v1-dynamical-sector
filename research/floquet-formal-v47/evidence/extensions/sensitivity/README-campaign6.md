# V47 return-flow snapshot

This snapshot contains 1252 accepted roots, including the four original pilots.
The new signed coverage is 25 tube shards, 24 inflated-margin shards and 25 affine shards.
The snapshot leaves 1148 root checks outstanding. Exact indices and
measurements are in `evidence/snapshots/campaign6.json`.

The affine bookkeeping preflight checked all 2,400 archived recurrences and joins.
Its digest is `94eb591378ae2fb4dbf99dff34ae6f6e0d4a869a69ff73dc8e706f311697e37f`.
The signed Lean affine shards cover the indices in this snapshot only. They bind
the source literals to the original accepted root and reject altered receipts.

`CanonicalStep0000.lean` proves the real-flow step and its derivative enclosure.
`CapFlow.lean` proves the actual short forward cap derivative and tangent transport.
`PeriodicSpectrum.lean` derives the spectral alternative for the fixed-duration map
under a closing equation and the preceding flow enclosure. The cap used there is
fixed at 1e-7, whereas the archived section return uses a signed time correction.
The complete 2,400-step instantiation, signed crossing and fixed-point proof remain
open. The e=20 system remains separate from
the epsilon=0.43, e=5.292434 bistability work.

Use `verify_return.py --commit <full published commit> --project <pinned Lake project> --research <research root>
--report <new report path>` to rebuild the analytic certificates. The script checks both
commits, rejects forbidden proof tokens and records kernel verdicts and resources.
Run the affine campaign with `--project` set to the research root, `--steps` set
to `evidence/extensions/affine`, and the original private checkpoint supplied locally.
The `run` and `verify` actions use the same signed shard format. The private
checkpoint and signing key are never included here. `resume-tests.log` records the
negative controls. The V47d notebook is pinned to the parent commit.
