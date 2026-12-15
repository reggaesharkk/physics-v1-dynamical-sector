# Global closure stage: exclusion of additional periodic orbits

Target: equal gate widths E = 43/100, feedback gain e = 5292434/10⁶, the normalization of [validate.py](../validate.py). Baseline: `d6d672f` ([PROVENANCE.md](PROVENANCE.md)). Mathematics: [THEORY.md](THEORY.md). Decisions: [ACCEPTANCE.json](ACCEPTANCE.json). Full report: [REPORT.md](REPORT.md).

## Stage II: exact global cycle count

Branch `research/exact-global-cycle-count`, from `8ec360d` (the head of PR 7). Mathematics: [EXTERIOR.md](EXTERIOR.md). Report: [REPORT_II.md](REPORT_II.md). Decisions: [ACCEPTANCE_II.json](ACCEPTANCE_II.json).

| id | statement | class |
|---|---|---|
| LEM-K′ | The global attractor lies in [0.143574107, 0.940047203] × [3.034966121, 8.936223632] × [0.167643353, 15.67978851] | PROVED (bounds COMPUTER-ASSISTED CERTIFIED) |
| THM-D | No periodic orbit meets the lower ray at y ∈ [3.034966121, Y_B], Y_B = y_a − 0.07 + 10⁻⁹ | COMPUTER-ASSISTED CERTIFIED |
| THM-E | At E = 43/100, e = 5292434/10⁶ there are **exactly two** nonconstant periodic orbits in the closed nonnegative octant, C_s and C_a, and exactly one equilibrium, a hyperbolic sink | COMPUTER-ASSISTED CERTIFIED |
| THM-G | The global attractor is the disk bounded by C_a; every ω-limit set is {p}, C_s or C_a; the basins of p and C_a are open, and W^s(C_s) is their common boundary in the open octant | COMPUTER-ASSISTED CERTIFIED (THM-E plus classical theorems; does not use the disk note under review) |
| NEON-01 | The independent exclusion over [7, 7.951] ∪ [7.962, 7.974] ∪ [7.989, 7.993] is valid after a one-line repair (D1). Complete replay is bit-identical. | COMPUTER-ASSISTED CERTIFIED (cross-check) |
| CONT-II | One Krawczyk-certified branch of periodic orbits, parametrised by the crossing height, joins C_a to C_s through the fold in e | COMPUTER-ASSISTED CERTIFIED (existence, uniqueness, branch identity; stability labels excluded, D3) |

Corollary C of Stage I is therefore unconditional. The exact coverage of the whole lower ray is in [combined_coverage_ledger.json](combined_coverage_ledger.json).

![Stage II coverage](fig_exterior.png)

*Top: exact coverage of the lower ray by evidence type (certified data from the ledgers). Bottom: exterior strips on the section x = 1/2. For each strip, the attractor can only meet it inside the band between the two order fences. That band is excluded by the validated first return; the fence quadrants are excluded by Lemma F.*

```bash
cd research/global-closure
python kbox.py                               # KBOX_PASS (Lemma K')
python exterior.py                           # EXTERIOR_PASS, 374 strips (~20 min on 4 cores, checkpointed)
python verify_exterior.py --all --procs 4    # complete replay; --recheck N for a seeded sample
python combined_ledger.py                    # COMBINED_LEDGER_PASS
python negative_tests_ii.py                  # NEGATIVE_TESTS_II_PASS
neon01/replay.sh && neon01/replay_continuation.sh   # NEON-01 complete replays (needs g++)
```

# Stage I

## Strongest established results

| id | statement | class |
|---|---|---|
| THM-A | The only periodic orbits meeting the lower section ray {x = 1/2, y < p_y, z > 1} at y ∈ [y_a*, p_y) are the attracting cycle C_a and the saddle cycle C_s. Every other periodic orbit encloses C_a. | COMPUTER-ASSISTED CERTIFIED |
| COR-A1 | On the closed disk of the global attractor bounded by C_a, every orbit converges to p, C_s or C_a. The inner annulus flows from C_s to p and the outer annulus from C_s to C_a. | COMPUTER-ASSISTED CERTIFIED (THM-A plus planar arguments) |
| THM-B | No periodic orbit meets the lower ray at y ∈ [y_a* − 0.07 + 10⁻⁹, y_a*). | COMPUTER-ASSISTED CERTIFIED |
| COR-C | Exactly two periodic orbits; ω-limit sets are {p}, C_s, C_a; W^s(C_s) is the common boundary of the two basins. | CONDITIONAL in Stage I; unconditional by THM-E and THM-G (Stage II) |
| LEAN | The exported exclusion ledger tiles [y_a, 8] in order with admissible certificate tags (finite bookkeeping only). | KERNEL-VERIFIED |
| CONT | Connected certified continuation from the fold to the target gain. | OPEN in Stage I; see CONT-II (Stage II) |

![Coverage of the lower ray](fig_coverage.png)

*Top: exact rational coverage of the lower ray by certificate type; hatched = not certified. Bottom: certified enclosures of ℓ·(P(c) − c) per cell (midpoint and radius). Every plotted cell has radius below |midpoint|. Certified data from the ledgers.*

![Numerical illustration](fig_phase.png)

*Numerical illustration only (floating point): the two cycles projected to (x, y), the equilibrium and the section ray.*

## How the proof works

1. **Comparison curves** ([cone.py](cone.py), [cone_outer.py](cone_outer.py)). A backward-time competitive comparison lemma confines every attractor point on the ray to thin strips about the attractor trace, anchored at certified points of C_a, C_s and p. Strip thickness is 2εt at distance t, with ε = 10⁻³–6·10⁻³. Total: 7808 validated pieces.
2. **Cells** ([exclusion.py](exclusion.py), [exclusion_outer.py](exclusion_outer.py)). Each exact rational y-cell is covered by a parallelogram containing the strip. A mean-value test ℓ·(P(q) − q) ≠ 0, with up to two thinning rounds (fixed points lie in P(B)), excludes fixed points of the first return map. Cells that fail are split.
3. **Ends.** Krawczyk parallelograms of the cycles absorb the cells adjacent to each cycle. A Euclidean Lyapunov ball of radius 3·10⁻⁸ at p ([lyapunov_ball.py](lyapunov_ball.py)) absorbs the cells adjacent to p.
4. **Bookkeeping.** [verify_ledger.py](verify_ledger.py) and [verify_outer.py](verify_outer.py) recheck the plan, coverage and order in exact arithmetic, plus random revalidation. [formal/](formal/) re-proves the coverage in the Lean kernel.

## Reproduction

```bash
python -m pip install python-flint==0.9.0 numpy scipy mpmath matplotlib
cd research/global-closure
python references.py                         # REFERENCES_PASS (~9 s)
python lyapunov_ball.py 3e-8                 # True
python cone.py                               # 3140 pieces, ~10 min on 4 cores (checkpointed)
python exclusion.py                          # EXCLUSION_PASS; resumable from exclusion_results.jsonl
python cone_outer.py && python exclusion_outer.py   # OUTER_EXCLUSION_PASS
python verify_ledger.py --recheck 60 --recheck-cone 60
python verify_outer.py --recheck 20 --recheck-cone 20
python negative_tests.py                     # NEGATIVE_TESTS_PASS
(cd formal && python gen_ledger.py && lake build && lake env lean Axioms.lean)
python make_acceptance.py && python figures_closure.py
```

Raw outputs are in [logs/](logs/). The per-cell records of the full runs are in `exclusion_results.jsonl.gz` and `exclusion_outer_results.jsonl.gz`; decompress them to resume or replay. SHA-256 of the evidence: [SHA256SUMS](SHA256SUMS).

## Remaining obligations

* **O1 (outer region).** Periodic orbits crossing the ray below y_a* − 0.07 are not excluded. Such an orbit would enclose C_a. The comparison method stops there because backward orbits reach x = 0, where ∂H/∂y changes sign ([FAILED.md](FAILED.md) item 9). An a-priori localisation of the attractor beyond this point is needed.
* **O3 (continuation).** The certified gain windows at width 43/100 remain the three isolated windows of the baseline ([AUDIT.md](AUDIT.md) §6). A parametric certificate needs the gain derivative of the return map, which this integrator does not provide.

Not in scope: no statement here is evidence about physics or cosmology. The results concern this three-dimensional model only.
