# Chronology (width-box phase)

Times are UTC (container clock). The entries up to the first date heading
are from 2026-12-22; later entries carry the date of their heading (date
headings added on 2026-12-25 from the commit timestamps).

* Baseline: `research/fold-hopf-global-classification` at `8396f69`
  (2026-12-19, push run 50530191114 and PR run 50530235362 green). Branch
  `research/three-parameter-bifurcation-classification` created from it.
* Width-parameterised copies of `rigorous_return.py`, `rr4.py`, `c2flow.py`,
  `c2blow.py`, `c2eps.py`, `kbox.py` in this directory; κ = e·tanh(1/E_z) as
  the gain coordinate; E_z adjoined as a constant state in the chart and
  ε-jet integrators. The E_z column of `rr4.chart_series` was checked against
  central finite differences (chart5: 0.0272608354, 0.1230335861,
  0.0684766150, equal to the printed digits). At the point box P0
  (E_y = E_z = 43/100) `c2eps` reproduces the earlier residual exactly
  (R0 = −0.000283246296 ± 6.68·10⁻¹³).
* 15:44–15:48 zone P− cone over the full κ slab on B1: 60 of 596 pieces
  NOSIGN (`FAILED.md` W1). 15:48–15:54 four κ sub-slabs, 596/596 PASS each.
* Absorbing box over B1 at κ = K_TOP (`kbox.push` added: bracket ends moved
  outward until certified over the width balls); y_l = 379101569/125000000.
* 16:04 checkpoint `ad4befa`.
* Exterior ribbons and stage-1 sections with E_z untracked fail on B1
  (`FAILED.md` W2); E_z adjoined as a state there (`wext.py`).
* Chart run on B1 started (126 cells, 3 workers); exterior run started
  (1 worker).
* 16:22 exterior with E_y untracked: first four strips OPEN (`FAILED.md` W3).
  Direct-difference gate tried and abandoned; E_y adjoined as a sixth state
  in the physical chart. The E_y column agrees with central finite
  differences (−2.76199900·10⁻⁸, 7.3657453·10⁻⁷, −1.78731992·10⁻⁶ against
  −2.76112·10⁻⁸, 7.36594·10⁻⁷, −1.78737·10⁻⁶ with step 10⁻⁵). Bottom strip of
  B1 then EXCLUDED (36 ribbon parts, 209 s). Exterior rerun from scratch;
  the failed records are kept.
* 17:03 checkpoint `72a4d9e`.
* Physical C² cells near Y_STAR do not resolve on B1 (`FAILED.md` W4);
  the chart is extended by 1/100 in δ (D_EXT) and the physical ledger ends
  at Y_STAR_W. Top extension cell: OUTSIDE, K_κ = 5.19236 ± 6.5·10⁻⁶.
* `hopf_surface.py`: κ_H ∈ [135/26, 135/26 + 3.6·10⁻¹⁴] over B1.
* Rounding audit: `h2_cell_bounds` and `hz_box` (12 digits) and the Floquet
  `tr_lower`, `det_upper` (10 digits) are decimals of interval endpoints
  rounded to nearest; the width assembly widens them outward by 10⁻⁸
  relative (`wassemble.dec_bounds`; a first choice of 10⁻¹⁰ did not cover
  the 10-digit strings and was corrected before any assembly run). The same fields are compared unwidened
  in `../hopf/assemble_s2.py` (Hopf-cell curvature); there the margin is
  0.06 against a rounding error below 10⁻¹², so no S2 conclusion changes
  (recorded in `AUDIT.md`).
* 17:30 checkpoint `e7b6f03`.
* 17:35–18:01 B1 exterior complete: 379 strips, all EXCLUDED
  (`W_EXTERIOR_PASS`).
* Correction (22:05): the times of the entries below were first written
  from memory and were up to 70 minutes late from 18:00 on. They are now
  taken from commit times and from the modification times of the logs
  and ledgers each entry names (UTC, container clock).
* 17:59 B1 chart pass 1 complete (extension to D_TOP + 1/100 finished
  18:18; 149 leaves). Checkpoint `91a1f4b` (18:19).
* 18:20 Preliminary exact pass over chart pass 1: centre slopes and two
  OUTSIDE gain balls printed without their inaccurate midpoint digits lose
  the information needed for an exact re-check (`FAILED.md` W6). Recording
  fixed (`more=True`, containment checked on 20 000 random balls); chart
  rerun from the initial grid (pass 2). Pass-1 records kept, not used.
  The assembly now also checks that the slope recomputed from the centre and
  cell jets meets the recorded endpoint bounds of the same computation.
* (finished 18:56) B1 physical cells to Y_STAR − 1/100: 28 children on
  [7.9337, 7.9372] stay OPEN at stage 2 (`FAILED.md` W7). Chart extended to
  D_TOP + 2/100; physical ledger ends at Y_STAR − 2/100 = 7.927858875128:
  230 cells, all EXCLUDED (records reused, same grid).
* 18:57–19:01 P0 self-tests: the width chart at E_y = E_z = 43/100 reproduces the
  S2 chain ledger on [10⁻⁵, 2·10⁻⁵] (DEC; e = κ/t agrees to 16 digits) and
  on [0.046, 0.0465] (INC); `selftest/`. Checkpoint `e723620` (19:01).
* 19:02 B2 (E_z ∈ [0.4299, 0.4301]): Hopf surface certified
  (κ_H ∈ [135/26, 135/26 + 10⁻¹³], e_H ∈ [5.29233286, 5.29255161]); cone
  parts 19:02–19:22. Checkpoint `1325bcf` (19:27).
* 19:05–19:07 Floating-point fold survey over the Proposition W box
  (`survey/fold_survey.py`, no proof weight): κ_F independent of E_y to
  about 10⁻¹⁴; κ_H − κ_F ≈ 14.09 (E_B − E_z)² with E_B ≈ 0.4311067 (the
  Bautin width of `../hopf/NORMAL_FORM.md`), δ_F² ≈ 1.12 (E_B − E_z).
* (before 19:27) Lemma U restated with a nonempty CONVEX block (an adjacent DEC/INC
  pair is impossible); assembly pattern `HD*C+I+`, Lean automaton
  1+ 2+ 3+ (0|4)*.
* 18:22–20:26 B1 chart pass 2 (7450 s wall, 3 workers) and 20:29–20:35 extension to
  D_TOP + 2/100 (20 cells: 5 OUTSIDE, 15 EXCLUDED). Labels identical to
  pass 1. Checkpoint `1da60fb` (20:38).
* (finished 20:47) B2 exterior: 399 strips, all EXCLUDED (5089 CPU-s).
* 20:38–20:58 B1 joins (153, all in one step, 1198 s wall) and Floquet
  bounds (41 cells, tr ≥ 0.6973, det ≤ 0.2870).
* 21:04–21:10 B1 derived bounds, exact assembly W_ASSEMBLY_PASS: κ_F ∈ [5.192290103558,
  5.192290739010], κ_H − κ_F ∈ [1.6953·10⁻⁵, 1.7589·10⁻⁵],
  dκ_F/dE_z ∈ [0.029761, 0.032572]. The assembly now also requires every
  pair of consecutive unique chart cells to be joined (a negative control
  corrupting a join beyond the run was first accepted, because only run
  joins were required; both kinds are now rejected). Negative controls:
  43 corruptions rejected, 2 probes. Lean: Lean 4.35.0 binary from the
  GitHub release (the elan download host is not reachable from this
  environment); `WLedger` builds, axioms ⊆ {propext, Quot.sound}. The slab
  test of `gen_ledger_w.py` assumed a common denominator of K_LO and K_TOP
  (false for B1 after reduction) and was fixed to use their lcm.
* (finished 21:34) E_y-sensitivity at E_z = 43/100 (`ey_fold.py`): 7 fold-block
  cells, then 10 neighbouring cells whose B1 bounds were binding:
  κ_F ∈ [5.1922904259974, 5.1922904281063] for all E_y ∈ [2/5, 23/50];
  contains the Theorem S fold f·tanh(100/43).
* 20:55–21:13 B2 physical cells: 238 leaves, all EXCLUDED (1114 s).
* 21:37 checkpoint `d7c0b57`. Local checks before the B1 push: sampled
  chart replay (2 of 169 cells, 21:41) and one EY43 record replay, all
  fields identical. B2 chart started (216 cells, 4 workers).
* 21:43 commit `4fd4bd4`; draft PR #12 opened. 21:51 First B2 chart pass: the 16
  cells on (0, 7.27·10⁻⁴] stayed OPEN (concave, slope without sign over the
  wider E_z interval; FAILED W8). CONCAVE label added (chart, assembly,
  Lean export, Lemma U restated); B1 assembly reproduces byte for byte; two
  negative controls added (45 lines: 43 corruptions, 2 probes; the 4fd4bd4
  documents said 43 corruptions where the log had 41). B2 chart restarted.
* 21:58 CI on `4fd4bd4`: assembly job failed in the cone replay, a
  comparison bug (FAILED W9); fixed in `verify_w.py`, sampled cone replay
  then identical. Commit `8fb72a7` (21:59); the runs on `4fd4bd4` were
  cancelled.
* 21:55–00:24 B2 chart, second pass with the CONCAVE label (8950 s wall,
  4 workers): 221 leaves, all labelled (5 cells OPEN in the first round,
  resolved by one halving). Checkpoints `ad98a3e`, `89cc9c9`, `f9275d8`,
  `893cfcf`.
### 23 December 2026 (UTC)

* 00:24–00:51 B2 joins (213, one step each, 1623 s wall) and trace and
  determinant bounds (98 cells, tr ≥ 0.7139, det ≤ 0.2742); both finished
  shortly before a container restart; records committed afterwards.
* 00:52–01:00 B2 exact assembly W_ASSEMBLY_PASS (word H K¹⁶ D⁷⁰ C⁶¹ I³⁶;
  κ_F ∈ [5.1922871204, 5.1922934097], κ_H − κ_F ∈ [1.428·10⁻⁵,
  2.057·10⁻⁵]); derived bounds in e; `WLedgerB2.lean` builds, axioms ⊆
  {propext, Quot.sound}. Negative controls on B2: the fold-scale probe
  failed because its fixed gain slab lay inside the B2 fold range
  (`FAILED.md` W10); probe made box-relative, then 43 corruptions rejected
  and both probes pass on B1 and on B2. Seeded sampled replays of every B2
  ledger kind: identical.
* 01:00–01:15 Theorem W2 (WIDTHS.md §7a), REPORT §6, README, figure with
  both boxes, ACCEPTANCE.json for B1 and B2, workflow over both boxes
  (negative controls per box), WIDTHS §9 obstruction rewritten with the
  self-similar cost estimate.
* 01:11 commit `830c4cc` (Theorem W2) pushed; CI runs 51215761310 (push) and
  51215768877 (pull request) started; PR description updated.
* 01:12–01:16 Box B3 = [2/5, 23/50] × [4301/10⁴, 4303/10⁴] (κ-slab
  [5.192292, 5.1923104], fold block [270/10⁴, 360/10⁴]): Hopf surface,
  zone P− cone on four κ sub-slabs (4 × 596 pieces, all PASS, about 68 s
  each on 4 workers). A container restart at about 01:17 stopped the
  exterior run before its first record; restarted (`run_box.sh` added: the
  stage sequence of one box, resumable).
* 01:18–02:05 B3 exterior: 343 strips, 60 not resolved at first pass
  (y in [4.1, 6.0], the same band as for B2), split once; 418 strips, all
  EXCLUDED (2839 s wall). 02:06–02:13 B3 physical cells: 251, all EXCLUDED
  (447 s).
* 02:13 B3 chart started (216 initial cells, 4 workers).
* CI on `830c4cc`: push run 51215761310 and pull-request run 51215768877,
  27 jobs each, all success (finished by 03:11); PR description updated.
* 03:15 `wunion.py`: exact composition of adjacent width boxes (common E_y
  range, E_z ranges sharing one face); rejects overlapping or separated boxes
  (checked on B1, B2: overlap).
* 02:13–05:10 B3 chart: 216 initial cells, 13 OPEN records halved, 229
  leaves (10677 s wall); 05:11 Floquet bounds (101 cells, 23 s); 05:11–05:35
  joins (215, all one step, 1444 s). A background checkpoint loop committed
  the partial results every 15–20 minutes (`[skip ci]` commits).
* 05:35–05:40 B3 exact assembly (W_ASSEMBLY_PASS), derived bounds, margins
  (`margins_w.py`, also for B1 and B2), negative controls (43 rejected,
  2 probes), Lean export `WLedgerB3.lean` (build and axiom audit pass).
  First union run rejected the common-slab formulation (FAILED W11);
  `wunion.py` restated per box with a face-consistency check; W_UNION_PASS;
  11 union corruptions rejected.
* 05:40–05:50 Theorem W3, Corollary W-U (WIDTHS §7b, §7c), REPORT §6a, §6b,
  README, figure with three boxes, ACCEPTANCE.json for B1, B2, B3 and the
  union, workflow over three boxes plus the union step. Audit A10: several
  margins quoted in the documents had been rounded inward in the last
  digit; corrected to outward rounding from `margins.json`.
* 05:46 commit `a612bf2` (Theorem W3, Corollary W-U) pushed; CI runs
  51259989783 (push) and 51259997813 (pull request) started; PR description
  updated.
* 05:52 Box B4 = [2/5, 23/50] × [4303/10⁴, 21523/50000] (relative width 0.2
  in E_B − E_z; κ-slab [5.192296, 5.1923104], the bottom justified by the
  face bound of Corollary W-U and the B3 slope bound; fold block
  [240/10⁴, 330/10⁴]; 210 initial chart cells) started with `run_box.sh`.
* 07:29 push run 51259989783 on `a612bf2` passed (39 of 39 jobs);
  08:19 pull-request run 51259997813 passed (39 of 39 jobs).
* 07:22 B4 exterior and 07:33 B4 physical cells finished (exit 0); the B4
  chart started at 07:33.
* 07:59 Configuration of boxes B5 = [2/5, 23/50] × [859/2000, 4299/10⁴]
  and B6 = [2/5, 23/50] × [1073/2500, 859/2000] below B2. A floating-point
  check of the small-cycle branch (no proof weight) shows that at
  E_z = 429/1000 the branch gain exceeds K_TOP only at δ ≈ 0.072, beyond the
  chart top D_EXT ≈ 0.0721; at E_z = 4292/10⁴ it does so at δ ≈ 0.068. The
  lower box therefore stops at 4292/10⁴. B5 and B6 are queued after B4.
* 08:47 Per-box chart extension `CHART_EXT` in `wslab.py` (2/100 for every
  box except B7, 27/1000); B1–B6 values of D_TOP, D_EXT, Y_STAR_W checked
  unchanged. B7 = [2/5, 23/50] × [429/1000, 1073/2500] configured and queued
  after B6.
* 10:28 B4 chart finished: 228 leaves (210 initial cells, 18 OPEN records
  halved), no OPEN leaf, 11.58 CPU-h (10481 s wall). 10:28 B4 Floquet
  (95 entries), 10:57 B4 joins (205, W_JOINS_PASS); B4 pipeline done.
* 10:58 B5 pipeline started (Hopf surface, nine cone parts, ...).
* 11:01 B4 exact assembly W_ASSEMBLY_PASS: κ_F ∈ [5.192298483803,
  5.192301801454], κ_H − κ_F ≥ 5.8908·10⁻⁶; derived bounds and margins.
  11:06 B4 negative controls (43 rejected, 2 probes OK); `wunion.py B2 B3 B4`
  W_UNION_PASS (face enclosure at 4303/10⁴: [5.192298483803,
  5.192298524904]); 18 union corruptions rejected; `WLedgerB4.lean` built,
  axioms ⊆ {propext, Quot.sound}.
* 11:08–11:20 Theorem W4 and Corollary W-U3 (WIDTHS §7d, §7e), REPORT §6c,
  §6d, README, figure with four boxes, ACCEPTANCE.json for B1–B4 and both
  unions, workflow over four boxes and both unions.
* 11:24 commit `c38c449` (Theorem W4, Corollary W-U3); CI runs 51320179056
  (push) and 51320187807 (pull request) started. The push run passed all 51
  jobs (13:42).
* 11:55 B5 exterior (476 strips, all EXCLUDED, 2.57 CPU-h) and 12:18 B5
  physical cells (405 leaves, all EXCLUDED) finished.
* 12:46 B5 chart cells with δ ≤ 0.0088 found OPEN with "no cone ledger":
  every B5 cone part had 74–76 NOSIGN pieces, but `wcone.py` had exited 0
  (FAILED W12). B5–B7 stopped at about 12:48. Cone on κ sub-slabs × E_z
  sub-boxes (`CONE_EZ`), `wcone.py` exit code, `cone_check` stage in
  `run_box.sh`; B1–B4 unchanged.
* 12:52–13:15 B5 cone rerun on 9 κ sub-slabs × 2 E_z sub-boxes: 18 parts,
  all PASS; W_CONE_PARTS_PASS.
* 13:15–14:19 B5 chart rerun; the cells in δ ∈ [0.031, 0.0336] stayed OPEN
  because of the E_z range (FAILED W13); stopped. Boxes B8–B12 (E_z ranges
  2·10⁻⁴, 10⁻⁴ for B12) configured below B2; B6, B7 (never run) removed.
* 14:23 B8–B12 started in sequence with `run_box.sh` (B8 cone: 7 parts,
  W_CONE_PARTS_PASS at 14:31).
* 14:39 pull-request run 51320187807 on `c38c449` passed (51 of 51 jobs).
* 15:30 B8 exterior (419 strips, all EXCLUDED, 3.45 CPU-h); 15:41 B8
  physical cells (285 leaves, all EXCLUDED).
* 15:41–19:00 B8 chart (233 leaves, 13.2 CPU-h, 4 workers); 19:01 Floquet
  bounds; 19:29 joins (231, W_JOINS_PASS). B9 started at 19:29.
* 19:36–19:43 `post_box.sh` for B8: W_ASSEMBLY_PASS, W_DERIVED_PASS, 43
  corruptions rejected and 2 probes OK, Lean (`WLedgerB8`, axioms ⊆
  {propext, Quot.sound}), 7 sampled replays accepted. `wunion.py B8 B2 B3 B4`:
  W_UNION_PASS; 24 union corruptions rejected.
* Theorem W8 and Corollary W-U4 written up (WIDTHS.md §7f, §7g; REPORT.md
  §6e, §6f); workflow matrix extended to B8.
* 19:43–20:45 B9 exterior: 2877 strips OPEN in y ∈ [3.0805, 3.0824] (lower
  fence, pad halved to 3·10⁻⁸; FAILED W14). Stopped at 20:46. Pad doubling
  after a fence failure for B9–B12 (`wconfig.FENCE_PAD_UP`); exit code 1 for
  incomplete exterior, cells and chart stages. B9 exterior restarted at
  20:50.
* 19:47 commit `38240d3` (Theorem W8, Corollary W-U4); push run 51422792673
  passed all 63 jobs (23:22), pull-request run 51422804678 likewise
  (00:13, 24 December).
* 21:37 B9 exterior (449 strips, all EXCLUDED; one fence failure, its
  children excluded with pad 2·10⁻³); 21:59 B9 physical cells; B9 chart from
  21:59.
### 24 December 2026 (UTC)

* 00:36 B9 chart (221 leaves, 10.4 CPU-h); 00:37 Floquet; 01:05 joins (220,
  W_JOINS_PASS). B10 started at 01:05.
* 01:08–01:14 `post_box.sh` for B9: W_ASSEMBLY_PASS, W_DERIVED_PASS, 43
  corruptions rejected and 2 probes OK, Lean (`WLedgerB9`), 7 sampled
  replays accepted. `wunion.py B9 B8 B2 B3 B4`: W_UNION_PASS; 30 union
  corruptions rejected. Theorem W9 and Corollary W-U5 written up; workflow
  matrix extended to B9.
* 01:05–01:57 B10 Hopf surface, cone (11 parts), exterior (480 strips, all
  EXCLUDED; W_EXTERIOR_PASS).
* 01:57–02:46 B10 physical cells: y ∈ [7.9219, 7.9242] not certifiable
  (FAILED W15); stopped at 02:46. B10 chart extended to δ ≤ 0.0791
  (CHART_EXT = 27/1000); cells and chart restarted at 02:47.
* 01:16 commit `a519f66` (Theorem W9, Corollary W-U5); push run 51480808582
  passed all 75 jobs (05:19), pull-request run 51480818476 likewise (06:01).
* 03:10 B10 physical cells on [Y_B, 7.920859] (410 leaves, all EXCLUDED);
  03:10–05:53 B10 chart to δ ≤ 0.0791 (232 leaves); 05:54 Floquet bounds.
* 06:19 B10 joins (227, W_JOINS_PASS); B11 started.
* 06:30–06:34 `post_box.sh` for B10: W_ASSEMBLY_PASS, W_DERIVED_PASS, 43
  corruptions rejected and 2 probes OK, Lean (`WLedgerB10`), 7 sampled
  replays accepted. `wunion.py B10 B9 B8 B2 B3 B4`: W_UNION_PASS; 36 union
  corruptions rejected. Theorem W10 and Corollary W-U6 written up; workflow
  matrix extended to B10; the left panel of `fig_widths.png` now uses two
  alternating tones for the boxes of the cover, labelled directly.
* 06:20–07:13 B11 hopf surface, cone (13 κ sub-slabs, 06:35), exterior
  (07:13, all strips EXCLUDED).
* 07:13–07:52 B11 physical cells with the chart top of B10 (D_EXT = 0.0791):
  y ∈ [7.9058, 7.9209] stays OPEN after four rounds of halving; stopped at
  07:52 (`FAILED.md` W16). B11 and B12 now use CHART_EXT = 58/1000
  (D_EXT = 0.1101, within the range |δ| ≤ 0.12 of the Cauchy bounds of
  c2eps); a test chart cell at δ ∈ [0.10964, 0.11014] is EXCLUDED in 59 s.
* 07:53–07:54 B11 physical cells on [Y_B, 7.889859]: 25 cells, all EXCLUDED.
  B11 chart (289 initial cells on [0, 0.1101]) started at 07:54.
* 10:38 B11 chart: 289 cells, none OPEN (CONCAVE0 1, CONCAVE 13, DEC 95,
  CONVEX 50, INC 50, OUTSIDE 19, EXCLUDED 61; 9825 s wall); Floquet bounds.
* 11:07 B11 joins (227, W_JOINS_PASS). The first B12 stage stopped at the
  box-inclusion assertion of `hopf_surface.py` (arb comparison of the end
  429/1000, `FAILED.md` W17); fixed to an exact comparison, B12 restarted at
  11:10.
* 11:10–11:13 `post_box.sh` for B11: W_ASSEMBLY_PASS, W_DERIVED_PASS, 43
  corruptions rejected and 2 probes OK, Lean (`WLedgerB11`), 7 sampled
  replays accepted. `wunion.py B11 B10 B9 B8 B2 B3 B4`: W_UNION_PASS; 42
  union corruptions rejected.
* 11:14–11:25 Decimal audit (`audit_decimals.py`): 50 quotations in
  WIDTHS.md, REPORT.md and README.md were rounded inward in the last digit
  and are now rounded outward (`FAILED.md` W18); the audit is added to CI.
  Theorem W11 and Corollary W-U7 written up; workflow extended to B11.
* 06:37 commit `5911e16` (Theorem W10, Corollary W-U6); push run 51528166081
  passed all 87 jobs (10:29), pull-request run 51528173885 likewise (11:54).
* 11:23 commit `c23acc3` (Theorem W11, Corollary W-U7, decimal audit); CI
  push run 51574762361 and pull-request run 51574769801 started.
* 11:27 box B13 = [2/5, 23/50] × [21523/50000, 21529/50000] above B4
  configured (κ-slab [5.1923, 5.1923104], relative width 0.19; floating-point
  survey κ_F(0.43046) ≈ 5.1923018, κ_F(0.43058) ≈ 5.1923038), queued after B12.
* 11:28 B12 cone (14 κ sub-slabs); 12:08 B12 exterior (530 strips, all
  EXCLUDED); 12:09 B12 physical cells on [Y_B, 7.889859] (25 cells, all
  EXCLUDED); B12 chart started.

* 14:36 B12 chart (277 cells to δ ≤ 0.1101: CONCAVE0 1, CONCAVE 6, DEC 115,
  CONVEX 24, INC 55, OUTSIDE 15, EXCLUDED 61; 9.79 CPU-h) and Floquet bounds;
  15:04 B12 joins (215, W_JOINS_PASS); B13 started (Hopf surface 15:04,
  three cone parts and check by 15:09, exterior running).
* 15:06–15:13 `post_box.sh` for B12: W_ASSEMBLY_PASS, W_DERIVED_PASS, 43
  corruptions rejected and 2 probes OK, Lean (`WLedgerB12`, axioms at most
  `propext` and `Quot.sound`), 7 sampled replays accepted.
* 15:13 `wunion.py B12 B11 B10 B9 B8 B2 B3 B4`: W_UNION_PASS, face
  4291/10⁴ in [5.192250927612, 5.192250989129]; 48 union corruptions
  rejected (Corollary W-U8: [2/5, 23/50] × [429/1000, 21523/50000]).
* 15:17 decimal audit extended to two significant digits; the B4 and B10
  OUTSIDE margins in WIDTHS.md §9 corrected to 1.5·10⁻⁷ (`FAILED.md` W18).
* 15:14–15:20 documents, CI matrix with B12, Lean B12 in the kernel-check job,
  acceptance file and figure updated.
* 15:20 commit `39b6c4b` (Theorem W12, Corollary W-U8); CI push run
  51613510906 and pull-request run 51613520787 started. The runs on the
  superseded head `c23acc3` were cancelled at 15:22 with no failed job (push
  run 51574762361: 80 of 99 jobs passed; pull-request run 51574769801: 64 of
  99 passed).
* 15:20–16:07 B13 exterior (448 strips, all EXCLUDED, 3.83 CPU-h);
  16:07–16:20 B13 physical cells on [Y_B, 7.927859] (335 cells, all
  EXCLUDED); 16:24 box B14 = [2/5, 23/50] × [21529/50000, 10767/25000]
  configured (κ-slab [5.192302, 5.1923104]) and queued after B13.
* 16:20–19:31 B13 chart (213 cells after three halving rounds near the
  Hopf point and the fold; CONCAVE0 1, CONCAVE 15, DEC 53, CONVEX 45, INC 35,
  OUTSIDE 38, EXCLUDED 26; 12.57 CPU-h); 19:31 Floquet bounds; 20:00 B13
  joins (185, W_JOINS_PASS); B14 started (Hopf surface, two cone parts and
  check by 20:04, exterior running).
* 20:07 first `post_box.sh` for B13 stopped in two negative controls that
  addressed cone parts 2 and 3 by fixed index (FAILED W19); fixed, rerun
  20:07–20:15: W_ASSEMBLY_PASS, W_DERIVED_PASS, 43 corruptions rejected and
  2 probes OK, Lean (`WLedgerB13`), 7 sampled replays accepted.
* 20:15 `wunion.py B12 B11 B10 B9 B8 B2 B3 B4 B13`: W_UNION_PASS, face
  21523/50000 in [5.192301774124, 5.192301801454]; 54 union corruptions
  rejected (Corollary W-U9: [2/5, 23/50] × [429/1000, 21529/50000]).
* 20:15–20:23 documents, CI matrix with B13, Lean B13 in the kernel-check
  job, acceptance file and figure updated.
* 20:22 commit `ea4cf14` (Theorem W13, Corollary W-U9); CI push run
  51660805754 and pull-request run 51660812034 queued. 21:22 box B15 =
  [2/5, 23/50] × [10767/25000, 10769/25000] configured (κ-slab
  [5.1923034, 5.1923104]) and queued after B14.
* 20:04–20:56 B14 exterior (all EXCLUDED); 21:07 B14 physical cells (all
  EXCLUDED); 21:07–00:15 (25 December) B14 chart (three halving rounds near the Hopf point
  and the fold) and Floquet bounds.
* 22:05 and 22:36 the CI runs on `39b6c4b` passed all 111 jobs each (push
  run 51613510906, pull-request run 51613520787).

### 25 December 2026 (UTC)

* 00:15–00:41 B14 joins (first run); 00:41 B15 pipeline started (Hopf
  surface, cone parts, then exterior).
* 00:48 the first exact assembly of B14 rejected the INC label of the chart
  cell [0.0247659, 0.025]: the cell procedure had certified it on an Arb
  slope bound (≥ 5.45·10⁻⁷) that the assembly could not re-derive from the
  outward-rounded record (−6.8·10⁻⁸). `wchart.py` now re-derives every label
  of a cell whose gains meet the slab with the assembly criterion; no label
  of B1–B13 changes (`FAILED.md` W20). 00:51–00:54 B14 chart resumed (the
  cell halved into two INC cells) and Floquet bounds recomputed; 00:54–01:43
  joins recomputed.
* 01:03 the B13 job of the CI runs on `ea4cf14` found to have failed
  (22:08 and 22:29) at the cone replay step, which required at least four
  cone parts; the step was changed to require the configured number of
  parts, and both runs were cancelled at 01:06 (79 and 38 completed jobs
  passed, no other failure).
* 01:46–01:53 B14 post-processing: exact assembly, derived bounds,
  margins, 43 negative controls and 2 probes, Lean export and kernel check,
  7 sampled replays. 01:54 ten-box union W_UNION_PASS, 60 corruptions
  rejected (Corollary W-U10: [2/5, 23/50] × [429/1000, 10767/25000]).
* 01:55–02:08 margins of the label inequalities as the assembly re-derives
  them added to every `margins.json` (`assembly_*`; the earlier fields are
  unchanged) and tabulated in WIDTHS.md §7t, with an exact check of that
  table in `audit_decimals.py`; documents, CI matrix with B14, Lean B14 in
  the kernel-check job, acceptance file (empty open interval no longer
  printed) and figure updated.
* 02:08 commit `53a1db1` (Theorem W14, Corollary W-U10); CI push run
  51707005987 and pull-request run 51707010762 started.
* 00:43–01:59 B15 exterior (472 strips, all EXCLUDED, 5.08 CPU-h, sharing
  the machine with the B14 reruns until 01:43); 01:59–02:13 B15 physical
  cells (371, all EXCLUDED); 02:13–05:06 B15 chart (210 cells after three
  halving rounds below the fold, with the label check of W20 from the start;
  no label withdrawn); 05:07 Floquet bounds; 05:07–05:26 joins (175).
* 05:44–05:50 B15 post-processing: exact assembly, derived bounds, margins,
  43 negative controls and 2 probes, Lean export and kernel check, 7 sampled
  replays. 05:50 eleven-box union W_UNION_PASS, 66 corruptions rejected
  (Corollary W-U11: [2/5, 23/50] × [429/1000, 10769/25000]). The B15
  OUTSIDE margin is 3.11·10⁻⁸ (B14: 4.47·10⁻⁷).
* 05:50–06:10 documents, CI matrix with B15, Lean B15 in the kernel-check
  job, acceptance file and figure (B15 label moved off the B14 label)
  updated.
* 05:56 commit `37af979` (Theorem W15, Corollary W-U11); CI push run
  51735582047 and pull-request run 51735586869 started. 05:57 the runs on
  `53a1db1` cancelled without a failed job (97 and 59 of 135 jobs passed).
* 05:58 box B16 = [2/5, 23/50] × [10769/25000, 21541/50000] (relative
  width 0.17, κ-slab [5.1923042, 5.1923104], fold block [0.015, 0.022])
  configured and started (commit `ef03fb5`).
* 06:20–06:35 the thinnest OUTSIDE and CONVEX margins of B13–B15 traced to
  single cells (the first OUTSIDE cell after the run; the weakest
  adaptively refined fold-block cell); the B15 text, which had read the
  OUTSIDE margin as a trend, and the scaling remarks in WIDTHS.md §9 and
  REPORT.md §10 corrected accordingly.
* 06:37 B16 exterior (481 strips, all EXCLUDED); 06:53 physical cells
  (430, all EXCLUDED); 06:53–10:10 chart (212 cells; the label check of
  `FAILED.md` W20 withdrew the label of one cell next to the Hopf cell,
  which was halved into two DEC cells); 10:11 Floquet bounds; 10:10–10:31
  joins (174, all certified). Checkpoints pushed every 20 minutes.
* 10:31–10:43 B16 assembly W_ASSEMBLY_PASS, derived bounds, margins, 43
  corruptions rejected, Lean export and kernel check, sampled replay; union
  of twelve boxes W_UNION_PASS, 72 corruptions rejected (Corollary W-U12,
  E_z ∈ [429/1000, 21541/50000], 91 % of W).
* 10:45–10:51 documents (WIDTHS §7w, §7x; REPORT §6u, §6v), workflow matrix
  with B16 and the twelve-box union, acceptance, figure; the decimal audit
  first reported six inward quotations, five of them coincidences between
  boxes and one a pattern that ignored superscript digits (`FAILED.md` W21).
* 10:52 commit `5e73b9c` (Theorem W16, Corollary W-U12); CI push run
  51773398058 and pull-request run 51773403669 started. The pull-request
  run on `37af979` cancelled (78 of 147 jobs passed, none failed); its push
  run 51735582047 left to finish (121 of 147 passed, none failed, at 10:52).
* 10:53 box B17 = [2/5, 23/50] × [21541/50000, 43087/100000] (relative
  width 0.17, κ-slab [5.1923047, 5.1923104], fold block [0.0135, 0.0205])
  configured and started (commit `816adab`).
* 12:06 push run 51735582047 on `37af979` passed all 147 jobs.
* 11:45 B17 physical cells (499, all EXCLUDED; exterior 487 strips at
  11:29); 11:45–14:52 chart (221 cells, four halving rounds; the fold-block
  cells needed width 6.25·10⁻⁵, half of what sufficed in B13–B16; no label
  withdrawn by the check of `FAILED.md` W20); 14:53 Floquet bounds;
  14:53–15:18 joins (180, all certified).
* 15:18–15:25 B17 assembly W_ASSEMBLY_PASS, derived bounds, margins, 43
  corruptions rejected, Lean export and kernel check, sampled replay; union
  of thirteen boxes W_UNION_PASS, 78 corruptions rejected (Corollary W-U13,
  E_z ∈ [429/1000, 43087/100000], 93 % of W).
* 15:25–15:30 documents (WIDTHS §7y, §7z; REPORT §6w, §6x), workflow matrix
  with B17 and the thirteen-box union, acceptance, figure; box B18 =
  [2/5, 23/50] × [43087/100000, 43091/100000] (relative width 0.17, κ-slab
  [5.1923051, 5.1923104], fold block [0.012, 0.019]) configured.
* 15:31 commit `ce62ee9` (Theorem W17, Corollary W-U13); CI push run
  51807575364 and pull-request run 51807582320 started; box B18 started.
  15:32 the pull-request run on `5e73b9c` cancelled (41 of 159 jobs
  passed, none failed); its push run 51773398058 left to finish (106 of
  159 passed, none failed, at 15:32).
* 17:09 push run 51773398058 on `5e73b9c` passed all 159 jobs.
* 16:14 B18 exterior (494 strips, all EXCLUDED); 16:34 physical cells
  (511, all EXCLUDED); 16:34–19:44 chart (231 cells, four halving rounds;
  fold-block cells of width 6.25·10⁻⁵ as in B17, DEC-side halvings out to
  δ ≈ 0.0103; no label withdrawn); 19:44 Floquet bounds; 19:44–20:04 joins
  (187, all certified).
* 20:11–20:17 B18 assembly W_ASSEMBLY_PASS, derived bounds, margins, 43
  corruptions rejected, Lean export and kernel check, sampled replay; union
  of fourteen boxes W_UNION_PASS, 84 corruptions rejected (Corollary W-U14,
  E_z ∈ [429/1000, 43091/100000], 95 % of W).
* 20:17–20:23 documents (WIDTHS §7za, §7zb; REPORT §6y, §6z), workflow matrix
  with B18 and the fourteen-box union, acceptance, figure; box B19 =
  [2/5, 23/50] × [43091/100000, 21547/50000] (relative width 0.15, κ-slab
  [5.1923053, 5.1923104], fold block [0.0105, 0.0175]) configured.
* 20:26 commit `a290c2f` (Theorem W18, Corollary W-U14); CI push run
  51843355274 and pull-request run 51843360608 started; box B19 started.
  20:27 the pull-request run on `ce62ee9` cancelled (42 of 171 jobs passed,
  none failed); its push run 51807575364 left to finish (117 of 171 passed,
  none failed, at 20:26).
* 22:37 push run 51807575364 on `ce62ee9` passed all 171 jobs.
* 20:28 B19 Hopf surface and cone parts (299 knots per side); 20:59
  exterior (497 strips, all EXCLUDED); 21:16 physical cells (542, all
  EXCLUDED); 21:16–23:58 chart (229 cells, 67 OPEN records halved; every
  fold-block cell of width 6.25·10⁻⁵; no label withdrawn); 23:58 Floquet
  bounds; 23:58–00:18 (26 Dec) joins (183, all certified).
* 26 Dec 00:24–00:30 B19 assembly W_ASSEMBLY_PASS, derived bounds, margins,
  43 corruptions rejected, Lean export and kernel check, sampled replay;
  union of fifteen boxes W_UNION_PASS, 90 corruptions rejected (Corollary
  W-U15, E_z ∈ [429/1000, 21547/50000], 97 % of W).
* 00:30–00:39 documents (WIDTHS §7zc, §7zd; REPORT §6za, §6zb), workflow
  matrix with B19 and the fifteen-box union, acceptance, figure; box B20 =
  [2/5, 23/50] × [21547/50000, 43097/100000] (relative width 0.18, κ-slab
  [5.1923055, 5.1923104], fold block [0.0090, 0.0160]) configured.
* 00:40 commit `fed6055` (Theorem W19, Corollary W-U15); CI push run
  51872240732 and pull-request run 51872246651 started; box B20 started;
  the pull-request run 51843360608 on `a290c2f` cancelled (15 of 183 jobs
  passed, none failed); its push run 51843355274 left to finish.
* 04:15 push run 51843355274 on `a290c2f` passed all 183 jobs.
* 00:43 B20 Hopf surface and cone parts (299 knots per side); 01:17
  exterior (504 strips, all EXCLUDED); 01:37 physical cells (635, all
  EXCLUDED); 01:37–04:29 chart (234 cells, 72 OPEN records halved; every
  fold-block cell of width 6.25·10⁻⁵; no label withdrawn); 04:30 Floquet
  bounds; 04:30–04:50 joins (188, all certified).
* 04:51–04:57 B20 assembly W_ASSEMBLY_PASS, derived bounds, margins, 43
  corruptions rejected, Lean export and kernel check, sampled replay; union
  of sixteen boxes W_UNION_PASS, 96 corruptions rejected (Corollary W-U16,
  E_z ∈ [429/1000, 43097/100000], 98 % of W). The B20 curvature margins are
  smaller than those of B19 (Hopf cell h″ ≤ −0.00123 against −0.00304).
* 04:57–05:05 documents (WIDTHS §7ze, §7zf; REPORT §6zc, §6zd), workflow
  matrix with B20 and the sixteen-box union, acceptance, figure. The
  remaining part (43097/100000, 431/1000] configured as two boxes, B21 =
  [43097/100000, 43099/100000] (relative width 0.15, κ-slab [5.1923056,
  5.1923104], fold block [0.0080, 0.0150]) and B22 = [43099/100000,
  431/1000] (relative width 0.09, κ-slab [5.1923057, 5.1923104], fold block
  [0.0075, 0.0140]), to run one after the other.
* 05:06 commit `7b0555c` (Theorem W20, Corollary W-U16); CI push run
  51900766465 and pull-request run 51900774516 started; boxes B21 and B22
  started (in sequence). 05:07 the pull-request run 51872246651 on `fed6055`
  cancelled before any job started (0 of 195); its push run 51872240732 left
  to finish (63 of 195 passed, none failed, at 05:07).
* 05:26 the container was restarted; the B21 exterior stage was interrupted
  after 210 of 343 strip records (all valid JSON lines) and the B21–B22
  chain restarted at 05:27, resuming from the results files (the
  interrupted log is kept as `box_B21/logs/exterior_interrupted_0526.log`);
  05:45 B21 exterior (all EXCLUDED); 06:14 physical cells (all EXCLUDED);
  06:14 chart started.
* 06:38 the B21 Hopf cell [0, 10⁻⁵] certified CONCAVE0 with
  h″ ∈ [−0.0143, −0.00037]; its upper bound has risen box by box (B18
  −0.00437, B19 −0.00304, B20 −0.00123), and an extrapolation to B22 is
  ≥ 0. A test of the B22 Hopf cell could not run before the B22 cone
  exists (record OPEN, "no cone ledger"). 06:46–06:48 a test of the half
  cell [0, 5·10⁻⁶] over B21 (`box_B21/logs/hopf_cell_halving_test.json`,
  diagnostic only) gave CONCAVE0 with h″ ∈ [−0.00929, −0.00537] and a
  Krawczyk box about fifty times narrower in the gain. `wchart.py`:
  HOPF_SPLIT = {B22}, so that the B22 grid starts with [0, 5·10⁻⁶] and
  [5·10⁻⁶, 10⁻⁵]; the grids of all other boxes are unchanged.
* 06:14–09:19 B21 chart (227 cells, 65 OPEN records halved; 26 fold-block
  cells of width 6.25·10⁻⁵ and 4 of width 3.125·10⁻⁵; the label check of
  FAILED.md W20 withdrew one INC label, both halves INC); 09:19 Floquet
  bounds; 09:19–09:42 joins (180, all certified). 09:42 B22 started.
* 09:44–09:51 B21 assembly W_ASSEMBLY_PASS, derived bounds, margins, 43
  corruptions rejected, Lean export and kernel check, sampled replay; union
  of seventeen boxes W_UNION_PASS, 102 corruptions rejected (Corollary
  W-U17, E_z ∈ [429/1000, 43099/100000], 99 % of W). 09:50 push run
  51872240732 on `fed6055` passed all 195 jobs.
* 09:51–10:00 documents (WIDTHS §7zg, §7zh; REPORT §6ze, §6zf; FAILED W20
  addendum for B21), workflow matrix with B21 and the seventeen-box union,
  acceptance, figure.
* 10:00 commit `01dedfa` (Theorem W21, Corollary W-U17); its manifest line
  for the running box B22 was hashed from the working tree (FAILED.md
  W22). 10:01 commit `ecad6d3` with the manifest of the committed contents
  (checked in a fresh checkout); CI push run 51931881723 and pull-request
  run 51931887168 started. 10:02 cancelled, in favour of `ecad6d3`: the
  push run 51900766465 on `7b0555c` (25 of 207 jobs passed, none failed),
  its pull-request run 51900774516 and both runs on `01dedfa` (51931776903,
  51931780242), before any of their jobs had started.
* B22 = [2/5, 23/50] × [43099/100000, 431/1000]: 09:42 Hopf surface;
  09:43–09:45 cone parts and check; 09:45–10:29 exterior (508 strips);
  10:29–11:01 physical cells (759); 11:01–13:49 chart (216 cells, 53 OPEN
  records halved; the Hopf cell [0, 5·10⁻⁶] was seen certified CONCAVE0,
  h″ ≤ −0.00500, at 11:13); 13:49 Floquet bounds; 13:49–14:12 joins (168, all
  certified). 13:05 the background watcher of the chart reached its time
  limit and was restarted (the chart itself was not affected).
* 14:14–14:21 B22 assembly W_ASSEMBLY_PASS, derived bounds, margins, 43
  corruptions rejected, Lean export and kernel check, sampled replay
  (7 replays accepted); union of eighteen boxes W_UNION_PASS, 108
  corruptions rejected: Corollary W-U18 over the whole Proposition W box
  [2/5, 23/50] × [429/1000, 431/1000].
* 14:21–14:35 documents (WIDTHS §7zi, §7zj, §9; REPORT §6zg, §6zh, §7, §10;
  README), workflow matrix with B22 and the eighteen-box union,
  acceptance (BOX-W-FULL accepted; WIDTHS-OUTSIDE-W added as OPEN), figure.
* 14:37 commit `a5a0ad4` (Theorem W22, Corollary W-U18; manifest checked in
  a fresh checkout); CI push run 51962307776 and pull-request run
  51962313585 started. 14:39 the pull-request run 51931887168 on `ecad6d3`
  cancelled (36 of 219 jobs passed, none failed); its push run 51931881723
  continues.
* 14:42 the CI runs on `a5a0ad4` (51962307776, 51962313585) cancelled
  before any job had started: the CI-record commits `3091666` and
  `026808a` had changed REPORT.md and CHRONOLOGY.md without regenerating
  SHA256SUMS (FAILED.md W23; the same holds for the earlier CI-record
  commits). 14:43: commit with corrected wording in WIDTHS §7zi, FAILED W23
  and the manifest of its own contents; its CI runs are recorded in the
  pull request.


### 27 December 2026 (UTC)

* 00:36 work resumed on the extension beyond W toward the Bautin width;
  the tree was clean at `99eea34`.
* 00:38–00:42 boxes B23 = [2/5, 23/50] × [431/1000, 86203/200000] and
  B24 = [2/5, 23/50] × [86203/200000, 107757/250000] configured (relative
  widths about 0.14). The B23 Hopf-surface stage stopped on its check that
  the box lies in the Proposition W box. `nf_box_ext.py` repeats the
  Proposition W computation of `../hopf/nf_box.py` on [2/5, 23/50] ×
  [431/1000, 43106/100000] (60 pieces, NF_EXT_PASS, Proposition W-ext);
  `hopf_surface.py` reads it for boxes outside W. B23 Hopf surface
  W_HOPF_SURFACE_PASS (00:42); cone parts (93 s, 87 s) and check.
* 00:39–00:45 two test cells of the B23 chart, kept in
  `box_B23/logs/diagnostic/`: the Hopf cell [0, 5·10⁻⁶] (CONCAVE0, h″ ≤
  −0.00403) and the fold cell [0.0097, 0.009765] (OPEN).
* 00:45 commit `0447e7f` (configuration, Proposition W-ext; no CI); B23
  pipeline started: 00:45–01:25 exterior (513 strips, all EXCLUDED);
  01:25–01:57 physical cells (774, all EXCLUDED); 01:57 chart.
* 02:28 the checkpoint loop was found not to have committed since 00:45
  (its `git add` named the directory of B24, which did not yet exist, and
  so added nothing); corrected, checkpoint `fb0f0a7`.
* 02:30–02:40 while reading the B23 chart log: the fold blocks of B15–B22
  (and parts of those of B4, B13, B14) never refined the initial grid
  (`FAILED.md` W24); option PRESPLIT added to `wchart.py`, leaving the grids
  of B1–B23 unchanged (checked by hashing the initial grids).
* About 03:02 the computing container restarted; 03:03 the B23 chart was
  resumed from its 88 written records (the log until then is kept as
  `box_B23/logs/chart_until_restart_0303.log`); checkpoint `113d32f`.
* 04:55 the B24 initial grid refined from the B23 leaf widths (commit
  `ca4b7c2`).
* 04:59 pull-request run 51963116159 on `99eea34` passed all 231 jobs (the
  push run 51963111190 had passed on 26 December, 23:50).
* 05:37 B23 chart done (239 cells, 76 OPEN records halved, 14.32 CPU-h);
  05:37 Floquet bounds; 05:37–06:03 joins (191, all certified).
* 06:03 B24 pipeline started (Hopf surface, cone parts; 06:06–06:55
  exterior; 06:55–07:31 physical cells; 07:31 chart).
* 06:07–06:15 B23 assembly W_ASSEMBLY_PASS, derived bounds, margins, 43
  corruptions rejected, Lean export and kernel check, sampled replay (7
  replays accepted); union of nineteen boxes W_UNION_PASS, 114 corruptions
  rejected (Corollary W-U19).
* 06:17 box B25 = [2/5, 23/50] × [107757/250000, 431041/1000000]
  configured (relative width 0.17), queued after B24.
* 07:31–10:36 B24 chart (228 initial cells, 23 OPEN records halved once,
  251 cells, 12.18 CPU-h); 10:36 Floquet bounds; 10:36–11:05 joins (202,
  all certified).
* 11:06 B25 pipeline started: Hopf surface (Proposition W-ext), cone parts
  and check (11:06–11:10); 11:10–12:07 exterior; 12:07–13:13 physical
  cells; 13:13 chart (254 initial cells).
* 11:05–11:15 B24 assembly W_ASSEMBLY_PASS, derived bounds, margins, 43
  corruptions rejected, Lean export and kernel check, sampled replay (7
  replays accepted); union of twenty boxes W_UNION_PASS, 120 corruptions
  rejected (Corollary W-U20); checkpoint `493fe54`.
* 11:16–11:24 B23 and B24 sections of WIDTHS.md and REPORT.md drafted;
  decimal audit DECIMAL_AUDIT_PASS after review entries for coinciding
  values; commit `00b8824`.
* About 14:40 the computing container restarted, with 66 records of the
  B25 chart written; 14:42 the chart resumed from them (the log until then
  is kept as `box_B25/logs/chart_until_restart_1441.log`); checkpoint
  `1c55ffc`.
* 17:37 B25 chart done (270 cells, 16 OPEN records halved, 15.40 CPU-h);
  17:37 Floquet stage: one box failed (tr ≥ −0.0091 on the chart cell
  [0.0132659, 0.0137659]) while the stage exited 0; 17:37–18:14 joins (221,
  all certified).
* 18:15 B25 assembly stopped on that Floquet bound. 18:16–18:18 Floquet
  bounds on δ-pieces of a failing chart box added to `wfloquet.py` and
  checked by `wassemble.py`, with four negative controls (`FAILED.md`
  W25); B25 Floquet rerun: the box passes on two pieces (tr ≥ 0.669);
  complete replay of the B25 Floquet ledger and a seeded replay of 8 B24
  records accepted with the new code.
* 18:19–18:25 B25 assembly W_ASSEMBLY_PASS, derived bounds, margins, 47
  corruptions rejected, Lean export and kernel check, sampled replay (7
  replays accepted); union of twenty-one boxes W_UNION_PASS, 126
  corruptions rejected (Corollary W-U21); checkpoint `114a912`.
* 18:26–18:38 documents (WIDTHS §7zp, §7zq, §9; REPORT §6zm, §6zn, §2,
  §7–§10; README; FAILED W25), decimal audit, acceptance, workflow matrix
  with B23–B25, the three new unions and the recomputation of
  `nf_ext.json`, figure; 18:38 result commit `4ca5f94` (manifest checked in
  a fresh checkout).
* 18:39 CI push run 52153787855 and pull-request run 52153794073 on
  `4ca5f94` created; both cancelled at 18:40, because the entry above gave
  18:50 as the end of the documentation step. In the push run the Lean job
  had passed (B1–B4 and B8–B25) and 20 jobs had started and were cancelled,
  none failed; no job of the pull-request run had started. The commit after
  `4ca5f94` corrects that entry and carries the manifest of its own
  contents; no certificate is changed.
