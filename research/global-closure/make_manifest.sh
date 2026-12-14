#!/bin/sh
# SHA-256 manifest of the evidence of this stage (run from this directory)
sha256sum rigorous_return.py references.py cone.py cone_outer.py exclusion.py exclusion_outer.py lyapunov_ball.py \
  verify_ledger.py verify_outer.py negative_tests.py trace_model.json trace_model_outer.json \
  cone_results.jsonl cone_outer_results.jsonl exclusion_ledger.json exclusion_outer_ledger.json \
  exclusion_results.jsonl.gz exclusion_outer_results.jsonl.gz formal/Coverage.lean formal/Ledger.lean formal/gen_ledger.py \
  logs/references.log logs/lyapunov_ball.log logs/cone_run.log logs/exclusion_run_final.log logs/exclusion_outer_run.log > SHA256SUMS
