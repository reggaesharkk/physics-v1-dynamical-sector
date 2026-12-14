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
