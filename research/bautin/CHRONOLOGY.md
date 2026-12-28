# Chronology (UTC)

Times are taken from commit timestamps, file modification times and run
logs of this directory.

**27 December 2026**

* 18:45 — parent `7f1460ecd69367816411b9e28aff9c8f07852b71` (Theorems W1–W25,
  Corollary W-U21; push run 52154615511 and pull-request run 52154622043,
  267/267 jobs each).

**28 December 2026**

* 10:43 — start of the Bautin phase; branch `research/bautin-unfolding-closure`
  from the parent.
* 11:18 — CAPD library built at the pinned commit
  99f53fd7a6fb9087c9f83f7e1ce15c2fbcc138bb.
* 11:36–11:38 — zone P− cone parts over the Bautin box (first records; see
  13:46).
* 11:38 — `bautin_locate.py`: the closed-form l1 over the E_y ball has one
  transversal zero in N, l2 < 0, regularity (commit `30ebb3a0`); exterior
  strips started.
* 11:44 — s-chart integrator `capd/schart.cpp` compiled.
* ~11:50 — first s-chart test cell: unique zero but useless enclosures
  (`FAILED.md` B2); mean-value form adopted.
* ~12:00 — δ-chart test cell [0, 1/2000] OPEN on a tangency; chain grid
  (`FAILED.md` B3).
* 12:28 — s-chart cell run started (one process, resumable).
* 12:29 — commit `8f634085`: symmetric s-chart, δ-chart driver, cone over
  the box.
* ~12:30–13:20 — δ-chart edge-cell tests near the link (`FAILED.md` B4, B6,
  B7).
* 13:03 — commit `ddbe263f`: point jets at the Bautin bracket, assembly and
  Floquet drivers, exact replay of s-cells.
* 13:19 — exterior strips done (W_EXTERIOR_PASS, 613 strips); physical ray
  cells started.
* 13:30 — clean rebuild of CAPD and the s-chart integrator from
  `capd/build.sh`: the binary is bit-identical (SHA-256 7b384663…ed18).
* 13:35 — commit `9fb04b8e`: E-joins, replays, assembly checks
  (`FAILED.md` B13–B16), hostile controls, Lean generator, union, workflow.
* 13:46 — the cone parts were found to have been computed with the
  registry of the full slab (`FAILED.md` B17); `run_widths.py` corrected,
  both parts recomputed (part 0 done 13:52).
