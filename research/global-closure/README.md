# Global closure stage: exclusion of additional periodic orbits

Target: equal gate widths E = 43/100, feedback gain e = 5292434/10⁶, the normalization of [validate.py](../validate.py). Baseline: `d6d672f` ([PROVENANCE.md](PROVENANCE.md)). Mathematics: [THEORY.md](THEORY.md). Decisions: [ACCEPTANCE.json](ACCEPTANCE.json). Full report: [REPORT.md](REPORT.md).

## Strongest established results

| id | statement | class |
|---|---|---|
| THM-A | The only periodic orbits meeting the lower section ray {x = 1/2, y < p_y, z > 1} at y ∈ [y_a*, p_y) are the attracting cycle C_a and the saddle cycle C_s. Every other periodic orbit encloses C_a. | COMPUTER-ASSISTED CERTIFIED |
| COR-A1 | On the closed disk of the global attractor bounded by C_a, every orbit converges to p, C_s or C_a. The inner annulus flows from C_s to p and the outer annulus from C_s to C_a. | COMPUTER-ASSISTED CERTIFIED (THM-A plus planar arguments) |
| THM-B | No periodic orbit meets the lower ray at y ∈ [y_a* − 0.07 + 10⁻⁹, y_a*). | COMPUTER-ASSISTED CERTIFIED |
| COR-C | Exactly two periodic orbits; ω-limit sets are {p}, C_s, C_a; W^s(C_s) is the common boundary of the two basins. | CONDITIONAL on no cycle below y_a* − 0.07 |
| LEAN | The exported exclusion ledger tiles [y_a, 8] in order with admissible certificate tags (finite bookkeeping only). | KERNEL-VERIFIED |
| CONT | Connected certified continuation from the fold to the target gain. | OPEN (unchanged) |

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
