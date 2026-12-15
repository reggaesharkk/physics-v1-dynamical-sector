# Independent audit of the baseline certificates

Scope: the claims at the parent commit `d6d672f` that this stage depends on. "Independent" below means a separate implementation (integrator, section-map derivative, Krawczyk frame, Lyapunov construction) written for this stage. It shares the Arb library and the mathematical reduction (F1)–(F3) with the baseline. It is therefore **not** independent of Arb's correctness or of those pen-and-paper arguments, which were re-read but not re-derived from scratch.

## 1. Governing equations and parameters

* [validate.py](../validate.py) defines the field in the normalization recorded in [THEORY.md](THEORY.md) §0, with E = 43/100 and gain 5292434/10⁶. [rigorous_return.py](rigorous_return.py) re-implements the field in the rescaled chart around p, using the identity (10 − p_y)/2 = tanh(p_y/E) at the exact equilibrium. [lyapunov_ball.py](lyapunov_ball.py) has a third, direct Jacobian. All three agree: the reference certificates below reproduce the baseline orbits, and the Jacobian eigenvalues at p, −3.2499988 and −6.095·10⁻⁷ ± 0.392232 i, are consistent with e_* < e_c (Hopf) and with the Hopf frequency used elsewhere.
* [verify_ledger.py](verify_ledger.py) rejects any change of E, of the gain or of the piece length in the validated code (negative tests).

## 2. Cycle certificates (validate.py ↔ references.py)

| quantity | baseline [validate.log](../validate.log) | independent [logs/references.log](logs/references.log) |
|---|---|---|
| saddle period | 16.023373545604 ± 7.2e-13 | 16.0233735 ± 5.4e-8 |
| saddle weak multiplier | 1.0000165 ± 2.3e-8 | 1.00002 ± 6.2e-6 (> 1) |
| attracting period | 16.046853228080 ± 6.5e-13 | 16.0468532 ± 4.0e-8 |
| attracting weak multiplier | 0.99989330 ± 7.6e-9 | 0.99989 ± 5.5e-6 (< 1) |

The independent certificate uses uniqueness boxes 10⁶ times larger in the weak direction (10⁻⁸ against 10⁻¹⁴), which is what the exclusion step needs. Primitive periodicity: by (F2) each cycle has exactly one upward crossing of x = 1/2, so a fixed point of the first upward return is a primitive cycle. Stability classification: the weak multiplier sign is certified in both implementations, and the strong multiplier bound (Liouville) is in the baseline.

## 3. Equilibrium neighbourhood

The baseline [sink_ball.py](../sink_ball.py) certifies a weighted quadratic Lyapunov function on a physical ball of radius 4·10⁻⁸ and confines points within 2·10⁻¹⁰. The independent [lyapunov_ball.py](lyapunov_ball.py) uses a Euclidean ball in the real Jordan basis and Gershgorin rows. It passes at r = 3·10⁻⁸ and fails at 4·10⁻⁸ ([log](logs/lyapunov_ball.log)), consistent with the baseline radius and with the contraction rate 6.1·10⁻⁷. The exclusion uses only the independent certificate.

## 4. Reduction arguments

The pen-and-paper steps of [section-count.md](../section-count.md) used here were rechecked line by line:
* At x = 1/2, x' = (z − 1)/2.
* At a minimum of x, x'' = z'(1 − x) ≥ 0 gives z' ≥ 0, hence H > 0 when z > 1.
* The winding-number count of crossings.

The comparison lemma (THEORY §2) additionally needs the domain {0 < x < 1, 0 < y < 10, z > 0} to be convex (it is a box), so that Kamke's comparison applies to segments between backward orbits. It also needs ∂H/∂y < 0, which holds for x > 0; this is why the outer comparison curves fail at x = 0 ([FAILED.md](FAILED.md) item 9). No error was found.

## 5. Local-to-global inference

* Baseline [section-count.md](../section-count.md) correctly states that the cycle count was open. The strip exclusions in [exclusions.md](../exclusions.md) cover three strips only.
* [global-dynamics.md](../global-dynamics.md) correctly states that competitive Poincaré–Bendixson gives no cycle count.
* No baseline document claims "exactly two cycles"; a repository-wide search found no such statement. **No correction of an existing claim is required.**
* This stage's Theorem A and Corollary A1 (inside C_a) are unconditional. The global count is stated only conditionally (Corollary C).

## 6. Continuous-continuation status (recovered, not extended)

* Certified gain windows at width 43/100: within 4·10⁻¹⁶ of 5.292434 ([wider.md](../wider.md)), within 4·10⁻¹⁶ of 5.292430 ([exclusions.md](../exclusions.md), [interior.log](../interior.log)), and the fold enclosure near 5.29242459657 ([fold.md](../fold.md)).
* The bridge between them is numerical only ([section_scan.log](../section_scan.log): sampled minors and slopes). Its certified measure is below 10⁻¹⁵ out of a gain range of about 1.8·10⁻⁵.
* This stage did not close the bridge (see the README of this directory, obligation C1).

## 7. CI coverage

Before this stage, [two-cycle.yml](../../.github/workflows/two-cycle.yml) ran bautin, tensor_check, validate, fold_check and second_fold. The certificates cited by [exclusions.md](../exclusions.md) and [wider.md](../wider.md) — wider, expanded, strip, sink_ball, interior — and [independent_ball.py](../independent_ball.py) were not executed by any workflow. The new workflow [global-closure.yml](../../.github/workflows/global-closure.yml) adds them (job `existing-certificates`). It also runs:
* the new reference, Lyapunov, ledger and outer-ledger checks, with random revalidation of cells and comparison pieces;
* the Lean build with an axiom audit;
* the negative tests ([negative_tests.py](negative_tests.py)).

## Stage II additions

* **NEON-01 archive.** Hostile review and complete replay: [neon01/README.md](neon01/README.md) and [neon01/CONTINUATION_AUDIT.md](neon01/CONTINUATION_AUDIT.md). Findings:
  * D1, a rigour gap: the last two integration steps were not checked for crossings. Repaired, and the replay is bit-identical.
  * D2: endpoints are formed in floating point. Exact contiguity was verified.
  * D3: an unverified Floquet square-root fallback. It affects stability labels only.
  * The equations, parameters, section and crossing conventions agree with (F1) and (F2). The exit thresholds 0.122, 8.97, 27.47, 0.965, 1.84 and 0.139 lie outside both the one-step box K and the iterated box K′ (checked in ball arithmetic).
* **Lower endpoint 1.84 of the archive.** This is v(u(m)) ≈ 1.849 for the one-step bound m = 1/(1 + e/(2E)) of [global-dynamics.md](../global-dynamics.md). The first iterate of Lemma K′ reproduces it. The iterated bound Y_L = 3.034966121 is sharper and makes [1.84, 3.035) empty for the attractor.
* **Theorem E without (F3).** Stage I derived the classification (Corollary C) from the attractor-disk note, which the repository lists for review. The Stage II proof of Theorem G uses only (F1), (F2), Theorem E and the classical theorems cited in [EXTERIOR.md](EXTERIOR.md) §5. Once Theorem E holds, the disk statement follows as item 1.
* **Soundness probes.** Fences and a ribbon box whose excluded sets would contain the certified point C_a ∩ R are recomputed in the negative controls. All of them fail to certify, as they must ([negative_tests_ii.py](negative_tests_ii.py)).
* **No corrections to existing claims are required.**
