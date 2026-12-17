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
