# V47 verification snapshot

Captured 2026-12-16T11:09:55.014290+00:00.

The kernel accepted 117 of 2,400 V47 roots. The exact indices, signed
receipt hashes, toolchain identity and missing indices are in `evidence/snapshot.json`.
Each root is `FloquetV45.RowNNNN.pilot_k_pass` and retains the 47 original conjuncts.
All four original pilot indices 0, 799, 1599 and 2399 are included.

The local run used three workers, batches of eight, a 240-second timeout and a
1,600 MiB per-process limit. The accepted receipts record a median of
44.828 seconds, a maximum of 49.969
seconds and a maximum sampled working set of 819322880 bytes.
The sum of recorded per-row elapsed times is 5230.236 seconds.
Row 0 also passed an independent kernel replay. Real timeout and memory probes
are recorded under `evidence/limit-probes` with a disposable test public key.
Ten adversarial unit tests passed.

The analytic files and `evidence/analytic-verdicts.json` record the accepted
real-analysis lemmas and their axiom dependencies. The concrete wall coefficient
is enclosed by the V45 integer interval. The general integer tanh enclosure,
the complete Taylor and flow enclosure correspondence across all steps, the
actual periodic orbit and identification of its return derivative remain open.
The spectral result is a conditional reduction using the V37 bands. An
unconditional Floquet stability theorem has not been established.

The 177 roots through V43, eight accepted V44 shards covering 2,400 integer
rows, and four V45 recursion failures remain in the historical baseline.
The epsilon=0.43 bistability and Geometry of Bounded Agency campaigns remain
separate from this e=20 work.
