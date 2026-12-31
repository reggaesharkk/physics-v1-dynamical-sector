# Chronology (2026-12-14, container time UTC)

| step | event |
|---|---|
| 1 | Inspection of all branches and pull requests 1–6; baseline fixed at `d6d672f` ([PROVENANCE.md](PROVENANCE.md)). Replay of `validate.py`: 4 PASS, exit 0, 10 s. |
| 2 | Independent integrator `rigorous_return.py`; first Krawczyk attempts limited to radius ~1e-9 by wrapping; QR–Lohner and correlation fix give 1e-8 boxes ([FAILED.md](FAILED.md) 1). |
| 3 | `references.py`: both cycles certified in 1e-8 × 1e-10 eigenframe parallelograms. |
| 4 | Tall-box localisation fails; comparison-curve lemma formulated; slope offsets tuned per bound ([FAILED.md](FAILED.md) 3–5). |
| 5 | `cone.py` production run: 3140/3140 pieces PASS, 10 min 23 s wall on 4 processes ([logs/cone_time.log](logs/cone_time.log)). |
| 6 | Exclusion driver; rescaled near-p chart fails; Lyapunov ball r = 3e-8 replaces it ([FAILED.md](FAILED.md) 6). First-order return-window derivative bound introduced ([FAILED.md](FAILED.md) 7); references re-certified with it. |
| 7 | First commit `19e9d15` pushed to `research/global-dynamics-closure`. |
| 8 | Inner exclusion run started (7110 initial cells); restarted twice from its checkpoint: margin-based splitting, then Taylor order 12 (identical enclosures, 3.8× faster) ([logs/exclusion_run_part1.log](logs/exclusion_run_part1.log)). |
| 9 | Outer zone A−: comparison curves limited by loss of competitive structure at x = 0 ([FAILED.md](FAILED.md) 9); run with τ* = 2.56 to t = 0.07. |
| 10 | Ledger verification, Lean export and kernel check, negative tests, figures, acceptance decisions (see [REPORT.md](REPORT.md)). |

## Stage II (2026-12-14, container time UTC)

| step | event |
|---|---|
| 11 | Baseline `8ec360d` (PR 7 head, CI run 49332022321 green); branch `research/exact-global-cycle-count` created. |
| 12 | Lemma K′ (iterated extremal-point box): y ≥ 3.034966121 on the attractor, removing [1.84, 3.035) analytically. |
| 13 | Cell-escape approach fails at the exit-face ridge ([FAILED.md](FAILED.md) 11). Order fences (Lemma F) and ribbon tests formulated. |
| 14 | NEON-01 archive received (SHA-256 verified). Hostile review of both provers; defects D1–D3; complete replays of the exclusion prover (original and repaired: identical) and the continuation prover (identical digest). |
| 15 | Exterior run: 343 strips, 31 bisected once, 374 leaves, EXTERIOR_PASS; checkpointed and resumed. Complete independent replay: 374/374. |
| 16 | Combined exact ledger of the lower ray; Theorems E and G; Lean kernel check of the 9305-cell combined ledger; negative controls (28 + 11); acceptance decisions; CI workflow `exact-cycle-count`. |
