# Floquet formal verification recovery V46

The original checkpoint remains private. Its SHA-256 and the historical
source hashes are recorded in `provenance.json`. Historical PASS sources are
preserved byte for byte when they pass the publication scan. Four sources
containing forbidden proof placeholders or sensitive patterns were quarantined.
Their hashes remain in the provenance ledger.

## Verdicts

Lean 4.35.0 accepted `FloquetV45.pilot_0_pass`,
`FloquetV45.pilot_799_pass`, `FloquetV45.pilot_1599_pass` and
`FloquetV45.pilot_2399_pass`. Each exited 0 with only propext,
Classical.choice and Quot.sound. The 47 original conjuncts per pilot
are unchanged. The integer absolute value was expressed as max(x,-x),
and data lists were split into small declarations. Kernel reduction was
used with maxRecDepth 1000 and maxHeartbeats 20000000. The new sources
import Std, so the pinned historical Mathlib is not needed for these pilots.
The deliberate negative control proves rejection of a corrupted initial
coefficient and rejects the false acceptance theorem with exit 1.

The 177 historical root checks through V43 are a historical tally including
replays. V44 recorded eight accepted shards for 2,400 ledger rows. The original
V45 recorded zero accepted pilots. Historical sources are not freshly
kernel-replayed here. See the original checkpoint for full historical logs
and decisions.

The independent Python replay verified 2,400/2,400 rows in 48 resumable
50-row receipts, all adjacent links, and the stored return arithmetic.
This checks integer arithmetic and correspondence to the saved certificate.
It does not establish Lean acceptance for all rows or soundness for real ODEs.
The return and contraction implications remain conditional on analytic
enclosure soundness.

The pinned Astra checker was replayed successfully under Python -O and -OO. See [ASTRA_REPLAY.md](ASTRA_REPLAY.md).

## Reproduce

Open `Floquet_V46_Colab.ipynb` in Colab for the guided workflow. The notebook is unexecuted.

Install Lean 4.35.0. Run each file under `pilots/Pilot*.lean` with
`lean FILE`. Check exit 0 and the printed axioms. The receipts and logs
are in `pilots/`. `pilots/Negative.lean` must exit 1 for the explicitly
false theorem and print clean axioms for reject_bad.

For the full independent replay, extract the private checkpoint's
`FLOQUET_EXACT_V37.zip` into `work/history/` at the package root.
Run `python scripts/check_all.py --out work/replay --workers 3`.
The program checks the chain and return arithmetic before processing rows.
Receipts are bound to the checker and input hashes and can be resumed.

To generate and kernel-check further rows, run
`python scripts/generate_shards.py --checkpoint PRIVATE.zip --start 0 --stop 2400 --lean lean --out work/lean_shards`.
The generator validates the private checkpoint hash, uses its pinned V45
generator, splits literals, and checks each root. Receipts bind the source,
log, generator and chunker hashes. Limit ranges to available resources.
Generation-only mode is available. The generator was checked against the
accepted pilot 0 source. Full kernel replay of 2,400 rows has not been run.

## Mathematical scope and remaining work

The e=20 configuration uses the V37 state and variational certificate.
The epsilon=0.43, e=5.292434 bistability evidence uses a separate configuration.
Claude's Stage II concerns the fixed gain b=5.292434. NEON-01 and
NEON-02 provide exclusion and continuation evidence with their own widths,
coordinates, parameters and assumptions. Astra's interval-multiplicity
audit at commit d406f5a74dcc16a62fc2d102fd6d6c32de7e295b
checks implications on the connected NEON-02 graph. It leaves off-graph
cycles unresolved. None of these certificates establishes the e=20 return
or transfers its Floquet labels.

Outstanding tasks include formal soundness of outward rounding and
transcendental enclosures, Taylor jet and variational recurrences,
Picard tube and Gronwall bounds, flow and return-time correspondence,
Krawczyk existence and uniqueness, and Floquet stability. The e=20
stored return derivative norm is small conditional on these bounds.
No full real-flow or Floquet theorem is claimed.

Public reference
[Astra audit](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/d406f5a74dcc16a62fc2d102fd6d6c32de7e295b/research/multiplicity/README.md)
and [NEON-01 audit](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/d406f5a74dcc16a62fc2d102fd6d6c32de7e295b/research/global-closure/neon01/CONTINUATION_AUDIT.md).
The Geometry of Bounded Agency campaign is excluded.
