#!/bin/sh
# SHA-256 manifest of the Stage II evidence (run from this directory)
sha256sum kbox.py exterior.py verify_exterior.py combined_ledger.py negative_tests_ii.py make_acceptance_ii.py \
  figures_exterior.py tools/measure.py \
  exterior_ledger.json exterior_results.jsonl.gz combined_coverage_ledger.json ACCEPTANCE_II.json \
  formal/gen_ledger_ii.py formal/LedgerII.lean formal/AxiomsII.lean \
  logs/kbox.log logs/exterior_run.log logs/verify_exterior_all.log logs/combined_ledger.log logs/negative_tests_ii.log \
  logs/lean_build_ii.log logs/lean_axioms_ii.log \
  neon01/src/iv.hpp neon01/src/ode_iv.hpp neon01/src/kamke_excl_prover.cpp neon01/src_continuation/cont_prover.cpp \
  neon01/check_every_step.patch neon01/replay.sh neon01/replay_continuation.sh neon01/audit_neon01.py \
  neon01/check_continuation.py neon01/negative_continuation.py neon01/continuation_ledger_digest.json \
  neon01/archive_SHA256SUMS.txt neon01/kamke_exclusion_ledger.archive.json.gz \
  neon01/logs/archive_attack_b_kamke_mvt_excl.log neon01/logs/replay_fixed_session.log neon01/logs/replay_orig_session.log \
  neon01/logs/replay_continuation_session.log neon01/logs/audit_neon01.log neon01/logs/check_continuation_archive.log \
  neon01/logs/negative_continuation.log > SHA256SUMS_II
