# Chronology (research/hopf)

All times UTC. Commits marked [skip ci] are checkpoints; only the final head
is tested by the workflow.

* 2026-12-17, baseline. Branch `research/fold-hopf-global-classification`
  created from `f8585ad` (Theorem S; CI runs 49927284429, 49927294408).
* 12:57 `4cbde22`. Normal form at E = 43/100 by an independent recursion with
  a bordered homological solve and gain-dual jets; audit against the archived
  l1 and e_H. Finding: the historical l2 = −1.01 and crossing rate 0.0743672
  are Bautin-width values, not E = 0.43 values; the quoted 0.18 % agreement of
  the leading fold prediction is a cancellation of the two width errors (true
  leading error 0.43 %). Proposition H (chart jets at the Hopf point).
  Failed approach F1 (C² Lohner from derivative output) recorded.
* 13:45 `d5b9746`. ε-jet second-order shooting (`c2eps.py`): second
  derivatives as values of first-order jets. Configuration of the slab
  machinery for S2 = [b, e_top] (`s2config.py`, Lemma K″-mono). Zone P− cone
  over S2: 596 pieces, all PASS. Chart-cell certifier `chain.py`. Failed
  approaches F2 (Krawczyk without iteration) and F3 (fixed period guess,
  δ-ball chart) recorded.
* 13:53 `4d035bb`. Window recording and initial-box checks in `chain.py`;
  replay, Floquet, assembly and negative-control scripts.
* 14:14 `494e66c`. Exterior over S2: 343 strips, 31 split once, 374 leaves
  all EXCLUDED (wall 2138 s on 2 workers, 1.19 CPU-h). Chart run 3 stopped at
  14 cells: the centre slope enclosure was too wide on
  [2881/2500000, 8643/5000000] (F4). Point centre solve and a √δ cell rule
  introduced; chart run 4 and the physical-cell run started.
* 14:14–15:45. Chart run 4 (point centre solve, √δ widths): 28 cells
  certified up to δ = 42659/10⁷ (CONCAVE0 Hopf cell, then DEC). Physical
  cells: first pass 366 cells; OUTSIDE refinement (F5) and widened stage-2
  switch (F7) added, superseded OPEN records moved to logs. Chart cells
  beyond δ ≈ 0.004 failed (F6): width cap 5·10⁻⁴ and first-return retiming
  added; chart run 5 resumes from the 28 certified cells.
* Proposition W (Hopf surface over a width box) and Lemma W added; normal form
  takes the two gate widths separately (values at E_y = E_z unchanged).
* 2026-12-17 15:47–17:00. Physical cells, restarted with the OUTSIDE label and
  the 10⁻⁴ switch: all leaves below y ≈ 7.94786 resolved; between the
  attracting crossing at b and y = 7975/1000 the 1.25·10⁻⁴ pass stayed OPEN
  (218 leaves; F8). Run stopped at 17:00; records kept.
* 16:58–17:05. Diagnosis of F8 (`mv_diag.py`, `logs/f8_reduced.log`): box
  wrapping of DP by a factor of about one hundred; reduced displacement test
  not competitive. Decision: continue the blow-up chart through the fold
  (`chain_ext.py`, labels INC and OUTSIDE, gain enclosures recomputed exactly
  in the assembly) and assemble the physical ledger on [Y_B, Y_STAR] only.
  Assembly, Floquet (run-B chart boxes), replay, negative controls, figure
  and Lean export rewritten for this structure.
* 17:10. Chart cell [157659/10⁷, 162659/10⁷] failed by stagnation of the
  Krawczyk iteration (F9); ε-inflation added after a failed iteration; the
  chart run and the extension run restarted at 17:11 (2 workers each). First
  extension cell [25/1000 + 10⁻¹³, 255/10⁴ + 10⁻¹³]: OUTSIDE, 550 s.
* 2026-12-17 19:00–19:40. Chart run to δ = 25/1000 + 10⁻¹³ finished: 67 cells
  (CONCAVE0, 66 DEC), wall 6479 s. Upper-half extension worker started; its two
  top cells failed with 'delta range' (F10); wider gate bounds added, worker
  restarted. Run B (INC) cells certified from the top down to δ = 0.047.
* 2026-12-19 19:00. The container had been restarted and the extension runs
  had stopped with 51 of 55 cells recorded (42 OUTSIDE, 9 INC, none open).
  Result files merged; the remaining 4 cells run on 4 workers (238 s): 2 OUTSIDE,
  2 INC. Chart extension: 44 OUTSIDE, 11 INC. Floquet bounds on the 11 run-B
  boxes and the 27 physical graph cells: tr ≥ 0.7564, det ≤ 0.2351.
* First assembly on the real ledgers: the structure checks pass (run A
  [0, 177659/10⁷], 52 cells, end gain < b; run B [0.046, 0.0515], 11 cells,
  start gain < b, end gain > e_top). The re-checks of K(U) ⊂ int U, U0 ⊇ windows
  and of the joins against outward-rounded decimal strings failed on 24 cells:
  the stored strings cannot decide inclusions into recorded boxes. In-cell
  inclusions are left to the procedures and the complete replays; joins are
  certified separately (`joins_s2.py`, exact rational boxes, one Krawczyk step
  at each common end).
* Joins: 121 common cell ends certified in one Krawczyk step each (17 min wall).
  Assembly S2_ASSEMBLY_PASS; Lean S2 ledger kernel-checked (axioms propext,
  Quot.sound); negative controls: 33 corruptions rejected, soundness probe ok
  (S2_NEGATIVE_PASS, 186 s). Evidence manifest `SHA256SUMS` written.
