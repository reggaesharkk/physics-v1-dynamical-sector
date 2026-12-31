# Final acceptance report — global closure stage

Date: 2026-12-14. Target: E = 43/100, e = 5292434/10⁶ (normalization of [validate.py](../validate.py)).

## 1–3. Branch, pull request, commit

* Branch: `research/global-dynamics-closure`, parent `d6d672fd32aa11d2f6c3dc97193adb06de36b8ad` (head of PR 5; see [PROVENANCE.md](PROVENANCE.md)).
* Draft pull request and final commit SHA: recorded in the pull request description and in [ACCEPTANCE.json](ACCEPTANCE.json) history. A file cannot contain the SHA of the commit that contains it.

## 4. New mathematical results

| id | result | class |
|---|---|---|
| THM-A | The only periodic orbits meeting the lower ray at y ∈ [y_a*, p_y) are C_a and C_s; every other periodic orbit encloses C_a | COMPUTER-ASSISTED CERTIFIED |
| COR-A1 | Complete classification of the dynamics on the closed disk of the attractor bounded by C_a | COMPUTER-ASSISTED CERTIFIED |
| THM-B | No periodic orbit meets the lower ray at y ∈ [y_a − 0.07 + 10⁻⁹, y_a*) | COMPUTER-ASSISTED CERTIFIED |
| COR-C | Exactly two cycles; ω-limits {p}, C_s, C_a; W^s(C_s) is the common basin boundary | CONDITIONAL (no cycle below y_a − 0.07) |
| R1 | Independent Krawczyk certificates of both cycles in 10⁻⁸ × 10⁻¹⁰ eigenframe parallelograms; weak multipliers 1.00002 ± 6.2e-6 (>1), 0.99989 ± 5.5e-6 (<1) | COMPUTER-ASSISTED CERTIFIED |
| R3 | Euclidean Lyapunov ball of radius 3·10⁻⁸ (adapted coordinates) at p, containing no periodic orbit | COMPUTER-ASSISTED CERTIFIED |
| L1 | Comparison-curve lemma for points of the global attractor on a section (backward competitive comparison) | PROVED |
| L3 | First-order enclosure of DΦ over a return-time window, DΦ_T + τ J(tube)(I + pad U) DΦ_T | PROVED |

Novelty: the comparison lemma is an application of Kamke comparison for the backward cooperative flow (Hirsch–Smith). It is stated here for its use in localising the attractor trace; no general novelty is claimed. The mean-value exclusion and Krawczyk steps are standard (Krawczyk 1969, Lohner 1987).

## 5. Obligations closed

* Inner exclusion (inside the attracting cycle) — closed by THM-A.
* Exclusion band [y_a − 0.07, y_a) outside the attracting cycle — closed by THM-B.
* CI coverage of the baseline certificates wider, expanded, strip, sink_ball, interior and independent_ball — added (workflow `global-closure`, job `existing-certificates`).
* Negative tests for corrupted bounds, parameters, signs, coverage, ordering, sources, manifest and Lean ledger — 22 corruptions rejected, baseline accepted ([log](logs/negative_tests.log)).

## 6. Obligations remaining open

* **O1:** periodic orbits crossing the lower ray below y_a − 0.07 (they would enclose C_a).
* **O3:** connected certified continuation between the fold and the target gain. The certified measure is unchanged from the baseline: three isolated windows of width below 10⁻¹⁵ out of about 1.8·10⁻⁵.
* **O4:** global basin classification, which is conditional on O1.

## 7. Theorem statements

See [THEORY.md](THEORY.md) §§2–8 for exact statements and proofs (Lemma 1, Corollary 2, Lemmas 3–4, §4 cycle cells, §5 Lyapunov ball, Theorem A, Corollary A1, Theorem B, Corollary C).

## 8. Computational certificates

| run | size | result | wall time | log |
|---|---|---|---|---|
| references.py | 2 cycles × 2 boxes | REFERENCES_PASS | 8.6 s | [logs/references.log](logs/references.log) |
| cone.py | 3140 pieces | 3140 PASS | 10 min 23 s (4 proc.) | [logs/cone_run.log](logs/cone_run.log) |
| lyapunov_ball.py | r = 3e-8 | True (r = 4e-8: False) | < 1 s | [logs/lyapunov_ball.log](logs/lyapunov_ball.log) |
| exclusion.py | 7392 cells | EXCLUSION_PASS, 0 unresolved | 44 min 43 s final pass (4 proc.), after two checkpointed restarts | [logs/exclusion_run_final.log](logs/exclusion_run_final.log) |
| cone_outer.py | 4668 pieces | 4668 PASS | 24 min 49 s (2 proc.) | [logs/cone_outer_run.log](logs/cone_outer_run.log) |
| exclusion_outer.py | 1534 cells | OUTER_EXCLUSION_PASS | 10 min 23 s (2 proc.) | [logs/exclusion_outer_run.log](logs/exclusion_outer_run.log) |
| verify_ledger.py | full + 60 cells + 60 pieces | LEDGER_ACCEPTED | 1 min 37 s | [logs/verify_ledger.log](logs/verify_ledger.log) |
| verify_outer.py | full + 20 + 20 | OUTER_ACCEPTED | — | [logs/verify_outer.log](logs/verify_outer.log) |

Settings: Arb via python-flint 0.9.0 at 160 bits. Taylor order 20 (comparison pieces) or 12 (cells), with the Lagrange remainder enclosed over validated tubes. Steps h = 1/50 (pieces) and T/320 (cells). Memory consumption was not measured. Exit codes are recorded in each log.

## 9. Formal kernel verification

[formal/](formal/), Lean 4.35.0, core library only. Kernel-checked:
* `cover_of_chainOK`, `chainOK_append` and `lo_lt_hi_of_chainOK` (general);
* `ledger_chain`, `ledger_cover` and `ledger_length` (the exported 7396-cell ledger tiles [y_a seed, 8] in order with admissible tags).

Axioms: `propext` and `Quot.sound` only ([log](logs/lean_axioms.log)); no `sorry`, `admit`, `native_decide` or user axioms. Scope: finite bookkeeping only; the dynamics are not formalised.

## 10. CI

Workflow [global-closure.yml](../../.github/workflows/global-closure.yml) runs on this branch. Its results for the final head are listed in the pull request. A green run re-executes the reference, Lyapunov and acceptance checks with random revalidation, plus the Lean build and the negative tests. It does not re-run the full interval computation (several CPU-hours), and it does not by itself establish mathematical correctness.

## 11. Reproduction

See [README.md](README.md#reproduction).

## 12. Corrections to existing claims

None required. No baseline document claims an exact cycle count. The baseline strip and sink-ball statements are consistent with the independent computations here ([AUDIT.md](AUDIT.md)).

## 13. Strongest remaining obstruction

Beyond 0.07 outside C_a, the backward orbits of comparison curves reach x = 0 within τ ≈ 2.5–2.8. There ∂H/∂y = −(x + sech²(y/E)/E)/2 can change sign and the system stops being competitive, so attractor points can no longer be localised to thin strips. Without localisation, the section boxes are tall and the return-map tests fail. Closing O1 needs one of:
* an a-priori enclosure of the attractor in that region, for example a validated forward image of the absorbing box after a few revolutions;
* a different localisation principle that stays valid where x ≤ 0 in backward time.
