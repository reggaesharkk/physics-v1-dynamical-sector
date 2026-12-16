# Chronology (slab classification)

All times UTC, 2026-12-16 (container clock).

* `cc4281c`: slab programme; Lemma K′-mono; gain-augmented validated return
  map (rr4); slab exterior driver.
* `4fbd226`: exterior exclusion uniform over S (374 strips,
  SLAB_EXTERIOR_PASS); C² validated shooting flow; slab cell classifier.
* Zone P− cone over S (596 pieces); Lyapunov ball over 20 gain pieces;
  blow-up chart with tracked scale (blowup5, 101 cells, BLOWUP5_PASS).
* `7d51882`: checkpoint with assembly, negative controls, replay tool,
  trace/determinant certificate and a partial cell run.
* Cell run, in order:
  * width factor reduced from 5·10^-4 to 3·10^-4 above y = 7.959784030551;
  * centre run reduced to 400 steps;
  * second curvature box U2 ⊃ K added (181 first attempts superseded);
  * stage-1 uncontracted boxes passed to stage 2 (312 first attempts
    superseded);
  * cell ledger top moved to 7.9845, and [7.9845, 7.995] covered by
    blowup_ext (211 cells, BLOWUP_EXT_PASS);
  * a mistaken invocation produced one stray record, moved to a log.
* Floquet pass (1710 cells, FLOQUET_SLAB_PASS). Assembly block rule revised:
  graph cells outside the fold block must have gain enclosures outside S.
  Result: SLAB_ASSEMBLY_PASS.
* Lean export of the ledger bookkeeping; negative controls
  (37 corruptions, 3 probes); report.
* `eb2cb68`: final unpinned ledger. The push-triggered CI run passed on
  AVX-512 runners. The pull-request run on the same commit failed four cell
  shards on AMD runners: the floating-point seeds depend on the BLAS kernel.
* `c727d3b` onward: kernels pinned (`fpenv.py`). Pinned regeneration of the
  cell ledger, about 16.3 CPU-hours, checkpointed in `cells_pinned_results.jsonl`.
  9 cells split; 2093 leaves. Floquet regenerated (1715 cells). Assembly,
  negative controls, self-test and Lean export rerun.
