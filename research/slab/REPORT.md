# Report: global classification on the bistability slab

## 1. Baseline and scope

* Branch `research/global-slab-classification`, created from `d406f5a`
  (`research/interval-multiplicity-audit`). Its history contains `2e667f1` and
  the Stage II head `8677313`.
* The campaigns on `research/floquet-formal-v47` and
  `research/floquet-formal-recovery-v46` were neither used nor modified.
* External NEON-02 material is not used.
* System: x' = z(1−x) − x, y' = (x(10−y) − tanh(y/E))/2,
  z' = e·tanh(z/E)·y' + 1 − z, with E = 43/100.
* Gain slab: S = [e₋, b] = [52924245/10^7, 5292434/10^6]. It contains the
  bistability interval (f, b], with f = 5.29242459657590115242906477119
  ± 2·10^-28 (`../fold.md`).

## 2. Results

| id | statement | class |
|---|---|---|
| Lemma K′-mono | the Stage II attractor box K′ (computed at b) contains the global attractor for every e ∈ (0, b] | PROVED |
| Theorem S | for every e ∈ S: unique equilibrium, a hyperbolic sink; no cycle for e < f; exactly one at e = f (non-hyperbolic, quadratic fold); exactly two for f < e ≤ b (attracting C_a and saddle C_s, both hyperbolic); fold unique on S; all cycles with gain in S lie on one C² arc | COMPUTER-ASSISTED CERTIFIED |
| Corollary 9.1 | the d406f5a bad set {G = 0 and (M = 0 or det DG ≤ 0)} is empty on all upward returns with gain in S | COMPUTER-ASSISTED CERTIFIED |
| Consequences | no isolas, disconnected families, off-component neutral returns or singular folds with gain in S; no family accumulates on the equilibrium or on the octant boundary with gain in S | COMPUTER-ASSISTED CERTIFIED |
| LEAN-SLAB | bookkeeping of the ledgers (see §5) | KERNEL-VERIFIED (exact propositions only) |
| three-parameter, qualitative | an open neighbourhood of (b, 0.43, 0.43) in (e, E_y, E_z) with exactly two cycles, no radius | PROVED, using Theorem E |
| three-parameter, quantitative | an explicit box | OPEN (strategy in SLAB.md §10) |
| gains outside S | classification for e < e₋ or e > b | OPEN |
| SharkByte | cross-check with SharkByte / SharkByte Certify | NOT EXECUTED (tool not found) |

The full statements and proofs are in [SLAB.md](SLAB.md) §§2, 7–10.

## 3. Certificates

The gain enters every validated flow either as a constant state with its own
Jacobian column, or as the ball S. Every entry below is therefore uniform in
e ∈ S.

| ledger | cells | outcome | CPU time |
|---|---|---|---|
| `exterior_slab_ledger.json`, [Y_L, Y_B] | 374 strips | all EXCLUDED | 50.8 min |
| `cells_ledger.json`, [Y_B, 79845/10^4] | 2093 cells | 378 EXCLUDED, 682 DEC, 4 CONVEX, 1029 INC | 16.3 h for the 2102 pinned attempts (15.5 h for the earlier unpinned run) |
| `blowup5_ledger.json`, 10^-8 ≤ s ≤ 5·10^-3 + 10^-14 | 101 | all EXCLUDED | — |
| `blowup_ext_ledger.json`, up to s = 155/10^4 + 10^-14 | 211 (78 cone, 133 fence c-bounds) | all EXCLUDED | 75 min for both blow-up ledgers |
| `cone_slab_results.jsonl`, zone P−, 0 ≤ s ≤ 447/50000 | 596 pieces | all PASS | 153 s |
| `lyapunov_slab.json` | 20 gain pieces, r = 3·10^-8 | all pass; s0 = 11414799/10^15; worst Gershgorin row −1.06·10^-7 | ≈ 1 min |
| `floquet_slab.json` | 1715 graph cells | tr DP ≥ 0.9524, det DP ≤ 0.04603 | 247 s wall |

* The graph block is [3181/400, 15969/2000] = [7.9525, 7.9845]. The 114 graph
  cells outside it, all with y < y_a, have whole-cell Krawczyk gain
  enclosures disjoint from S.
* `assemble_slab.py` prints SLAB_ASSEMBLY_PASS. It checks the tiling, labels,
  block structure, joins, localisation ⊂ U, K ⊂ U2, fold containment,
  trace and determinant, blow-up coverage including the right end y = Y_C,
  the Lyapunov pieces and the cone plan, all in exact rational arithmetic.

## 4. Verification

* `selftest_slab.py` (SLAB_SELFTEST_PASS):
  * rr4 agrees with the Stage II integrator on an exterior strip;
  * the C² shooting flow gives e″ = 0.10599455 ± 2.5·10^-9 at the fold,
    enclosing the independent value 0.1059945522630 of `../second_fold.py`;
  * the blow-up chart agrees with the physical chart at δ = 10^-3.
* `negative_tests_slab.py` (SLAB_NEGATIVE_PASS) rejects all 37 ledger
  corruptions. These cover gaps and overlaps, dropped cells, OPEN labels,
  label swaps, gain changes, joins, the fold box, localisation and U2 boxes,
  graph cells outside the block meeting S, Floquet bounds, blow-up status,
  tops and c-bound source, the cell-ledger top, s0, Lyapunov pieces, tiling,
  Gershgorin bounds and slopes, and cone pieces. The soundness probes on
  boxes that contain a known cycle return DEC (at y_a), INC (at y_s) and
  OPEN (blow-up cell at gain [5.2924420, 5.2924421]); none is EXCLUDED.
* `verify_slab.py` replays any ledger. Locally I ran seeded samples of the
  cells (8), blow-up extension (3), Floquet (4) and cone (3) ledgers, and the
  complete Lyapunov replay; all reproduced the recorded outcomes. The CI
  workflow `slab-classification` replays every cell (8 shards), every
  exterior strip (2 shards), and the full blow-up, cone, Floquet and Lyapunov
  ledgers.
* Independence: the self-test compares against code paths that do not share
  the new integrators. The replay jobs re-execute the same code, so they
  check reproducibility, not independent correctness.

## 4a. Floating-point reproducibility

The validated enclosures start from floating-point seeds: Lohner frames from
`numpy.linalg.qr`, and shooting centres from DOP853 and `numpy.linalg.solve`.
OpenBLAS and numpy choose their kernels at run time from the CPU. The first
ledger, at commit `eb2cb68`, was computed with AVX-512 kernels.

* The push-triggered CI run on `eb2cb68` used AVX-512 runners and passed.
* The pull-request run on the same commit got four AMD runners. On those, the
  replayed boxes differed from the recorded ones, and four cells were not
  re-certified (one DEC, three INC).

The recorded certificates stayed valid; every enclosure is rigorous whatever
its seeds. But they could be replayed bit for bit only with the original
kernels.

`fpenv.py` now pins the kernels before numpy loads: OpenBLAS Haswell kernels,
one thread, and numpy's AVX-512 dispatch disabled. Locally, the pinned
environment reproduces the AMD runner's OPEN verdict on cell
993091734391/125000000000 exactly.

`regen_cells_pinned.py` then recomputed the whole cell ledger on the same grid
(`logs/cells_ledger_unpinned_grid.json`):

* 9 cells were not certified with the pinned seeds. Each was split once, and
  all 18 halves were certified. Four halves are EXCLUDED; all of them lie to
  the left of the fold block.
* The ledger now records the environment. The Floquet ledger was regenerated
  from the new localisation boxes.
* Assembly, the negative controls, the self-test and the Lean export were all
  rerun and pass.
* The superseded unpinned results stay in `cells_results.jsonl`, and the
  unpinned ledger remains at commit `eb2cb68`.

## 5. Formal kernel check (Lean 4.35.0, core only)

`formal/SlabCoverage.lean` and `formal/SlabLedger.lean`, generated by
`formal/gen_ledger_slab.py`, prove:

* `ray_chain`: the 2467 ray cells tile [Y_L, 79845/10^4] (`rayLo_eq`,
  `rayHi_eq`);
* `ray_shape`: the tag word is a ++ m ++ z, where a is nonempty and all
  excluded, m is nonempty, nonzero and pairwise nondecreasing
  (DEC ≤ CONVEX ≤ INC), and z is excluded;
* `tag4_out`: every graph cell outside the block has an exported Krawczyk
  gain bound missing S;
* `fold_convex`: the fold ordinate interval y_f ± 2·10^-28 lies in a CONVEX
  cell;
* `blow_chain`, `blow_excluded`, `blow_meets_ray`, `s0_gt`: the blow-up
  ledger tiles [10^-8, 155/10^4 + 10^-14], is all excluded, reaches
  8 + 10^-14 − 79845/10^4, and s0 > 10^-8.

Axioms used: propext, Quot.sound, and Classical.choice (only in the
list-shape lemma). There is no sorry and no native_decide. This is
verification of the finite bookkeeping, not of the continuous dynamics.

## 6. Corrections and observations

* No existing claim is contradicted. The d406f5a statement that the bad set
  is OPEN is superseded on S by Corollary 9.1.
* The stability step needed an extra certificate: tr DP > 0 and det DP < 1.
  Without it, a negative multiplier pair, as in period doubling, is not
  excluded by the sign of det(DP − I) alone. It is now part of Theorem S (h).

## 7. Remaining obligations

1. **Gains outside S.** Theorem S is uniform on S only. Below e₋ the cycles
   are absent near the fold, but no global exclusion has been run. Above b
   the saddle cycle approaches the Hopf point e_H ≈ 5.292442194.
2. **Quantitative three-parameter box** (SLAB.md §10).
3. **Complete CI replay** of the cells and exterior ledgers on the final head
   (see the CI section of the pull request).

The strongest obstruction met here is the wrapping of the e″ enclosure in
the C² shooting flow, about 2.4·10^6 per unit box radius. It forces cell
widths of about 3·10^-4·√d near the fold and dominates the cost. Near the
equilibrium, physical coordinates hit an absolute error floor of about
5·10^-9, which the blow-up chart removes.

## 8. Reproduction

See [README.md](README.md). Every long run resumes from its results file.
