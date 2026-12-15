# Acceptance report — Stage II: exact global cycle count

## 1–3. Branch, pull request, commit

* Branch: `research/exact-global-cycle-count`, created from `8ec360d0864bc8af22efebfe4f6146c4da507a4b` (head of `research/global-dynamics-closure`, draft PR 7; exact-head CI run 49332022321 passed). PR 5 and PR 7 are not modified.
* Pull request: draft [PR 8](https://github.com/reggaesharkk/physics-v1-dynamical-sector/pull/8), base `research/global-dynamics-closure`.
* Evidence commit: `ef5485c` (all computations, ledgers, logs and CI). Later commits change documentation only; the pull request records the CI run of the final head.
* Input archive: `PHYSICS_NEON_01_GLOBAL_DYNAMICS_ATTACK.zip`, SHA-256 `24bf577fb7c88d889c2c6ad84359b515e75d101e2da7ee04f6cc7a6b76ae5d23`, verified on receipt.

## 4. New mathematical results

| id | result | class |
|---|---|---|
| LEM-K′ | Iterated extremal-point bounds: 𝒜 ⊂ [0.143574107, 0.940047203] × [3.034966121, 8.936223632] × [0.167643353, 15.67978851] | PROVED (bounds COMPUTER-ASSISTED CERTIFIED) |
| LEM-F | Order fences: a certified backward exit of a single point excludes the attractor from an order quadrant of the section | PROVED |
| THM-D | No periodic orbit meets R at y ∈ [3.034966121, Y_B] | COMPUTER-ASSISTED CERTIFIED |
| THM-E | Exactly two nonconstant periodic orbits in the closed nonnegative octant (C_s, C_a); exactly one equilibrium in ℝ³, a hyperbolic sink | COMPUTER-ASSISTED CERTIFIED |
| THM-G | Global attractor = closed disk bounded by C_a; ω-limit sets {p}, C_s, C_a; basins of p and C_a open; W^s(C_s) their common boundary in the open octant | COMPUTER-ASSISTED CERTIFIED (THM-E plus classical theorems) |
| NEON-X | NEON-01 exclusion on [7, 7.951] ∪ [7.962, 7.974] ∪ [7.989, 7.993] valid after repair D1 | COMPUTER-ASSISTED CERTIFIED (independent cross-check) |
| NEON-C | One Krawczyk-certified branch of periodic orbits joins C_a to C_s through the fold in e | COMPUTER-ASSISTED CERTIFIED (stability labels excluded, D3) |
| LEAN-II | The combined ledger (9305 cells) covers [Y_L, 8] with admissible tags | KERNEL-VERIFIED (bookkeeping only) |

## 5. Obligations closed

The following are all closed at E = 43/100, e = 5292434/10⁶:
* the exact global cycle count;
* the unique stable equilibrium;
* the classification of ω-limit sets and of the global attractor;
* basin separation by W^s(C_s);
* reconciliation with the NEON-01 archive.

Stage I's Corollary C, previously conditional on hypothesis (H), is now unconditional (Theorems E and G).

## 6. Obligations remaining open

* **The degenerate (fold) parameter.** Only the existence of the fold branch is certified (NEON-C). The global classification at the fold gain is not attempted.
* **Gains other than e\*.** Every global statement is at the single gain e\*. The continuation branch gives cycles for e in its range, but exclusion at other gains is not done.
* **Floquet labels along the NEON-01 branch (D3).** These are not certified. At e\* stability is certified independently (Theorem A, references.py).
* **Formal verification of the continuous dynamics.** NOT EXECUTED: Lemma K′, Lemma F, the validated integrator and the return-map tests are outside the kernel.
* **The disk note (F3) itself** remains under review in the repository. Theorem G does not use it.

## 7. Theorem statements

Full statements and proofs are in [EXTERIOR.md](EXTERIOR.md).

**Theorem E.** Let E = 43/100 and e = 5292434/10⁶. In the closed nonnegative octant the system x′ = z(1−x) − x, y′ = H = (x(10−y) − tanh(y/E))/2, z′ = e·tanh(z/E)·H + 1 − z has exactly two nonconstant periodic orbits, the saddle cycle C_s and the attracting cycle C_a. Their crossings with R = {x = 1/2, y < p_y, z > 1} are certified in 10⁻⁸ boxes about y_s ≈ 7.98253351 and y_a ≈ 7.95373387. The system has exactly one equilibrium in ℝ³, p = (1/2, p_y, 1) with 8 ≤ p_y ≤ 8 + 10⁻¹⁴, and it is a hyperbolic sink.

**Theorem G.** At the same parameters:
1. The global attractor 𝒜 is the closed disk bounded by C_a. It consists of p, C_s, C_a, and the two branches of W^u(C_s): one flowing to p, the other flowing to C_a.
2. Every forward orbit in the closed octant has ω-limit {p}, C_s or C_a.
3. B(p) and B(C_a) are open and disjoint. In the open octant their complement is W^s(C_s), which is their common boundary.
4. Only {p} and C_a attract open sets.

## 8. Computational certificates

Environment:
* 4-CPU Linux container, Python 3.13.18;
* python-flint 0.9.0 (FLINT 3.6.0), Arb at 160 bits for integration and 200 bits for Lemma K′;
* numpy 2.5.3, scipy 1.18.1, mpmath 1.4.1, matplotlib 3.11.2;
* g++ 13.3.0 with `-std=c++17 -O2 -frounding-math -fno-fast-math -ffp-contract=off -fopenmp`;
* Lean 4.35.0.

Wall time, CPU time and peak memory are from [tools/measure.py](tools/measure.py).

| computation | command | result | wall / CPU / peak RSS | log |
|---|---|---|---|---|
| Lemma K′ | `python kbox.py` | KBOX_PASS, 40 iterations | 0.16 s / 0.14 s / 27 MB | [logs/kbox.log](logs/kbox.log) |
| exterior exclusion | `python exterior.py` (PROCS=4, checkpointed; the final invocation resumed from the checkpoint) | EXTERIOR_PASS: 343 strips + 31 bisected = 374 leaves, 0 unresolved | 1061.6 s / 3714 s / 87.5 MB (final invocation) | [logs/exterior_run.log](logs/exterior_run.log), [exterior_results.jsonl.gz](exterior_results.jsonl.gz) (all attempts, including the 31 failed strips) |
| exterior complete replay | `python verify_exterior.py --all --procs 4` | 374/374 recomputed, EXTERIOR_ACCEPTED | 396.2 s / 1321 s / 88.6 MB | [logs/verify_exterior_all.log](logs/verify_exterior_all.log) |
| combined ledger | `python combined_ledger.py` | COMBINED_LEDGER_PASS, 10 rows, 9304 cells | 0.14 s | [logs/combined_ledger.log](logs/combined_ledger.log) |
| negative controls | `python negative_tests_ii.py` | 28 controls, NEGATIVE_TESTS_II_PASS | 37.5 s / 109 MB | [logs/negative_tests_ii.log](logs/negative_tests_ii.log) |
| NEON-01 exclusion, archived source | `neon01/replay.sh` | 6229 leaves, 0 failures, identical to the archive | 89.3 s / 13.9 MB | [neon01/logs/replay_orig_session.log](neon01/logs/replay_orig_session.log) |
| NEON-01 exclusion, repaired (D1) | `neon01/replay.sh` | 6229 leaves, 0 failures, identical | 86.5 s / 256 s / 13.6 MB | [neon01/logs/replay_fixed_session.log](neon01/logs/replay_fixed_session.log) |
| NEON-01 continuation | `neon01/replay_continuation.sh` | 11361 segments, 0 overlap failures, digest identical | 122.0 s / 465 s / 13.6 MB | [neon01/logs/replay_continuation_session.log](neon01/logs/replay_continuation_session.log) |
| continuation exact check | `python neon01/check_continuation.py LEDGER` | CONTINUATION_LEDGER_ACCEPTED | 1.1 s | [neon01/logs/check_continuation_archive.log](neon01/logs/check_continuation_archive.log) |
| continuation negative controls | `python neon01/negative_continuation.py LEDGER` | 11 controls, NEGATIVE_CONTINUATION_PASS | 12.0 s | [neon01/logs/negative_continuation.log](neon01/logs/negative_continuation.log) |

**Margins.**
* Exterior strips: widths 2.5·10⁻⁴ to 5·10⁻²; ribbon heights 1.7·10⁻⁴ to 7.27.
* 594 C0 boxes, minimum gap between the return hull and the strip 2.2·10⁻⁷.
* 107 L boxes, minimum distance of the enclosure from 0: 1.97·10⁻⁴.
* Fence exits by τ ≤ 3.42; step 1/50 for 742 of the 748 fences, 1/100 or 1/200 for the other 6.
* Continuation: min det B 5.11·10⁻⁵, max L 0.529, max K/ρ 0.843.
* The identification of C_a and C_s with the branch ends uses at most 0.6 % of the uniqueness radius.

**Failed attempts** (recorded in [FAILED.md](FAILED.md) 11–14): cell escape across the exit-face ridge, fixed step counts for tall ribbons, step escalation on return-window failures, and fixed ridge padding.

## 9. Formal kernel verification

Lean 4.35.0, core only. `formal/LedgerII.lean` is generated by `gen_ledger_ii.py`. The kernel checked:
* `ledgerII_chain`;
* `ledgerII_cover` (every point of [Y_L, 8] lies in a cell with tag 0, 1 or 2);
* `lowerEndII_eq` and `upperEndII_eq` (the endpoints are exactly 3034966121/10⁹ and 8);
* `ledgerII_length` (9305 cells).

Axioms: `propext` and `Quot.sound` only. There is no `sorry`, no `native_decide` and no user axiom ([logs/lean_axioms_ii.log](logs/lean_axioms_ii.log)). The build takes 10 s. Scope: finite bookkeeping only.

## 10. CI

The workflow [exact-cycle-count](../../.github/workflows/exact-cycle-count.yml) has four jobs:
* `stage-ii`:
  * manifests;
  * Lemma K′;
  * the NEON-01 exact audit;
  * the exterior ledger, with **exact structure plus a seeded sample of 40 leaves**;
  * the combined ledger;
  * the negative controls.
* `lean-ii`: regenerate, build and audit axioms.
* `exterior-complete-replay`: **complete replay** of all 374 leaves, in four shards.
* `neon01-replay`: **complete replay** of both NEON-01 provers, with exact checks and negative controls.

The Stage I workflow `global-closure` is unchanged.

Runs on the evidence commit `ef5485c`, all **success**:

| run | workflow | event |
|---|---|---|
| 49349731944 | exact-cycle-count, 7 jobs | push |
| 49349821610 | exact-cycle-count | pull_request |
| 49349731604 | global-closure | push |
| 49349821586 | global-closure | pull_request |

Durations in run 49349731944: `stage-ii` 1 min 40 s, `lean-ii` 34 s, complete exterior replay 1 min 35 s to 3 min 39 s per shard, `neon01-replay` 4 min 54 s.

The runner compiled the NEON-01 sources with **g++ 15.2.0**, a third compiler version. It reproduced the exclusion ledger leaf by leaf and the continuation digest `7e358370…b815` exactly. A green run does not by itself establish mathematical correctness. The arguments are in [EXTERIOR.md](EXTERIOR.md) and the audits.

## 11. Reproduction

```bash
python -m pip install python-flint==0.9.0 numpy scipy mpmath matplotlib
cd research/global-closure
python kbox.py
PROCS=4 python exterior.py                   # resumable from exterior_results.jsonl
python verify_exterior.py --all --procs 4    # complete replay (--recheck N: seeded sample)
python combined_ledger.py
python negative_tests_ii.py
OUT=/tmp/replay neon01/replay.sh
OUT=/tmp/replay neon01/replay_continuation.sh
(cd formal && python gen_ledger_ii.py && lake build && lake env lean AxiomsII.lean)
python make_acceptance_ii.py && ./make_manifest_ii.sh
```

## 12. Corrections to existing claims

None to repository claims. For the NEON-01 archive:
* D1 (unchecked final steps) is a rigour gap, repaired. The repaired replay is identical, so its exclusion claim stands.
* D3 (unverified Floquet fallback) means its stability labels along the branch are not certified.
* Its exclusion lower endpoint 1.84 is superseded by Y_L = 3.034966121.

## 13. Strongest remaining obstruction

At the target gain, nothing remains open for the cycle count. The next obstruction is uniformity in the gain. Each exclusion here is a computation at one exact e. A classification on an interval of gains, and especially at the fold gain, where C_a and C_s merge into a non-hyperbolic cycle, needs exclusion tests that hold uniformly in e. Near the fold the mean-value test L degenerates, because P − id has a double zero there. A parametric version of the fence-and-ribbon method with e as an interval, together with a normal-form argument at the fold, is the natural next step.
