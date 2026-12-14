<p align="center"><a href="https://github.com/reggaesharkk/Reggae-shark-universe-"><img src="https://raw.githubusercontent.com/reggaesharkk/Reggae-shark-universe-/main/assets/universe_bar.svg" alt="Reggae Shark Universe — public research map" width="100%" /></a></p>

<p align="center"><a href="https://github.com/reggaesharkk/Reggae-shark-universe-">Public research map</a> &nbsp;·&nbsp; <a href="https://github.com/reggaesharkk?tab=repositories">All public repositories</a> &nbsp;·&nbsp; <a href="https://orcid.org/0009-0002-1170-4487">ORCID</a></p>

> I keep each project’s evidence, scope, and open questions alongside the work.

---

# Physics v1.5 — Dynamical Sector

Author: **Prince Upadhyay** · Independent research

**[Illustrated paper](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/bistability.pdf) · [Proof](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/two-cycle.md) · [Interval bounds](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/validate.log)**

With the same settings, the system can settle to a steady state or keep oscillating. Which outcome you see depends on where it starts. A second, shorter oscillation is unstable.

At equal gate widths **0.43** and feedback gain **5.292434**, a computer-assisted proof establishes three distinct motions in the original equations. The bounds hold for every gain within $10^{-21}$ of that value.

| Motion | Primitive period | Larger transverse multiplier |
|---|---:|---:|
| Stable equilibrium | — | — |
| Saddle cycle | 16.023373545604 ± 7.17 × 10⁻¹³ | 1.0000165 ± 2.31 × 10⁻⁸ |
| Attracting cycle | 16.046853228080 ± 6.52 × 10⁻¹³ | 0.99989330 ± 7.61 × 10⁻⁹ |

![Numerical projection of the two cycles and one return](https://raw.githubusercontent.com/reggaesharkk/physics-v1-dynamical-sector/75360162dcde231b8086b34971fe273578cc57e2/research/orbits.svg)

*Numerical illustration.* The [validated return calculation](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/validate.py) uses 192-bit Arb arithmetic, order-30 Taylor bounds and two disjoint section boxes. Reverse-flow positivity gives $0 < \\mu_- < 1.2\\times10^{-7}$ on both cycles. The [wider trial](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/continuation.log) at radius $10^{-19}$ was inconclusive.

[Paper source](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/bistability.typ) · [Figure code](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/figures.py) · [ARM64 reproduction](https://github.com/reggaesharkk/physics-v1-dynamical-sector/tree/75360162dcde231b8086b34971fe273578cc57e2/research/evidence/20261213-arm64/) · [Research PR #5](https://github.com/reggaesharkk/physics-v1-dynamical-sector/pull/5)

**Rights boundary — effective 1 October 2026:** New author-owned original material first published here from this date is **All Rights Reserved** by default.

Archival records: [OSF DOI 10.17605/OSF.IO/TSW4B](https://doi.org/10.17605/OSF.IO/TSW4B) and the frozen Appendix A v1.4 record [OSF DOI 10.17605/OSF.IO/U7M6H](https://doi.org/10.17605/OSF.IO/U7M6H). The active Appendix A v1.5 line is documented below; its earlier formal release remains archived at [Zenodo DOI 10.5281/zenodo.23501526](https://doi.org/10.5281/zenodo.23501526).

## Main mathematical results

The [generalized Hopf calculation](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/bautin.md) predicts a local region with two cycles below threshold. The [independent tensor calculation](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/independent.md) confirms a unique first-coefficient zero within the bracket and a negative second coefficient. The return proof above establishes coexistence directly at the stated physical parameters.

### Equations and analytical results

The proposed model is

$$
\dot\gamma=aEI(1-\gamma/G)-b\gamma,\qquad
\dot H=c\gamma(K-H)-R\tanh(H/\varepsilon_H),\qquad
\dot I=e\tanh(I/\varepsilon_I)\dot H+g(I_*-I),
$$

with positive parameters and $I_*=fP/g$.

| Result | Evidence and scope |
|---|---|
| Competitive-system reduction | **Analytical derivation.** The signed coordinates $(\gamma,-H,-I)$ make the interior Jacobian competitive. This is model-specific sign analysis using established monotone-systems theory. |
| Boundedness, compact absorbing region and uniform persistence | **Analytical derivation.** Explicit eventual bounds keep every positive trajectory in a compact subset of the physical interior for each fixed positive parameter set. |
| Unique equilibrium and critical feedback threshold | **Analytical derivation.** The equilibrium and its cubic characteristic polynomial are computed from the ODE. The threshold $e_c$ separates the locally stable equilibrium regime from the regime with two unstable directions. |
| Small-gain global equilibrium convergence | **Analytical sufficient condition.** A velocity-energy estimate rules out nonconstant cycles under $e<e_c$ and $eP_1Q_1\le A_0D_0$. This condition is sufficient, not necessary. |
| Above-threshold omega limits | **Application of established theory.** For $e>e_c$, every trajectory outside the equilibrium's one-dimensional stable manifold has a periodic orbit as its omega-limit. This follows from a three-dimensional competitive-system theorem under the verified model hypotheses. |
| Stable periodic-orbit existence | **Application of Zhu–Smith (1994).** The model is analytic, dissipative, irreducible competitive, has one unstable equilibrium and $\det J(p)<0$. The cited theorem then guarantees at least one orbitally asymptotically stable periodic orbit. It does not prove uniqueness. |
| Generalized Hopf point | **Interval arithmetic and local theory.** The common width lies between 0.431106008887 and 0.431106009484. [Tensor bounds](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/tensor.log) give a strictly negative derivative and quintic coefficient. |
| Transverse Floquet multipliers | **Analytical derivation.** On any interior periodic orbit the two transverse multipliers are real, positive and distinct. Classical period-doubling and Neimark–Sacker bifurcations are excluded. The larger multiplier may still be below, equal to or above $1$; a $+1$ crossing remains possible. |
| Cyclewise sufficient stability test | **Analytical criterion; numerical candidate only.** A weighted matrix-norm bound gives an explicit integral condition forcing the larger transverse multiplier below $1$. A DOP853 trial at $e=20$ gives a negative sampled margin for rational weights, but the orbit and integral are not rigorously enclosed, so no additional stability theorem is claimed. |
| Parameter counterexamples | **Analytical examples.** With all parameters fixed as specified in [the global analysis](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/global-dynamics.md), gain $e=0.01$ satisfies the singleton-equilibrium sufficient condition, while $e=20>e_c\approx10.2844$ has an unstable equilibrium and a stable periodic orbit. This rules out universal equilibrium convergence across gains. |

The archived v1.4 positivity theorem concerns the quadratic reduction. Finite gate widths change the derivative tensors. See the [first sign-change audit](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/critical_hopf_interval_audit.json), [exploratory cycle scan](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/periodic_cycle_scan.json) and [weighted Floquet trials](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/weighted_floquet_bound_scan.json).

### What remains open

- Uniqueness of the periodic orbit above threshold; multiple cycles above threshold have neither been established nor ruled out.
- Stability of every cycle above threshold and uniform estimates forcing the larger transverse multiplier below $1$.
- Finite location of the fold, global return-map monotonicity and basin boundaries.
- The certified first-Lyapunov zero is localized to a narrow epsilon interval, but its exact closed form and global continuation remain open; the global critical-gain return-map argument remains a review candidate.
- Full Lean derivations connecting all three ODEs to the variational equation, divergence integral, Liouville identity and Perron properties.
- Empirical physical interpretation and worldwide originality remain unestablished.

Competitive-system theorems classify omega-limits but do not supply cycle uniqueness or stability by themselves; see [Grün's statement of the Smith theorem and its limits](https://kluedo.ub.rptu.de/frontdoor/deliver/index/docId/641/file/gruen_202.pdf#page=5). The stable-cycle implication is from [Zhu and Smith (1994)](https://doi.org/10.1006/jdeq.1994.1063).

## Formal verification — 32 audited theorem roots

The [Lean package](https://github.com/reggaesharkk/physics-v1-dynamical-sector/tree/75360162dcde231b8086b34971fe273578cc57e2/research/formal-periodic-bounds/) preserves the original 26 roots and adds six. The [axiom inventory](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/formal-periodic-bounds/AXIOMS.txt) contains only `propext`, `Classical.choice` and `Quot.sound`. The kernel checks selected steps; the validated ODE calculation runs separately.

- Original 11 roots: `mean_split`, `surplus_nonneg`, `surplus_strict`, `feedback_identity`, `feedback_bound`, `integrated_surplus`, `integrated_feedback`, `primitive_derivative`, `balance_increment`, `periodic_balance`, `ode_surplus_feedback`.
- Additional accepted 15: `gate_derivative`, `gate_slope_pos`, `gate_increasing`, `gate_pos`, `gate_slope_decreasing`, `gate_concave`, `gate_le_linear`, `processing_minimum`, `gamma_minimum`, `periodic_minimum_exists`, `floquet_bound`, `no_unit_pair`, `reverse_perron_split`, `small_gain_exclusion`, `tanh_cycle`.
- Four new roots: `physics_gamma_partial`, `physics_entropy_partial`, `physics_processing_partial`, `physics_divergence_formula`.
- Normalized radial algebra and scalar inclusion estimate: `radial_two_roots`, `inclusion_margin`.

`physics_divergence_formula` kernel-checks the trace identity obtained by differentiating the three exact ODE component expressions with respect to their own state variables. The new source and module checksums are frozen in [the `bd07f26` commit](https://github.com/reggaesharkk/physics-v1-dynamical-sector/commit/bd07f26c2079f73c94e5eb1a15415be8e58b365e).

**Formal scope boundary:** The Lean theorems verify exact real-analysis and algebraic components. `tanh_cycle` composes the processing equation with periodic balance estimates under explicit lower-bound, endpoint and nonconstant-witness assumptions. `floquet_bound` is conditional on a scalar divergence inequality. The new divergence theorem checks the pointwise trace formula, but it does not prove the trajectory variational equation, Liouville's determinant identity for this flow, the integrated divergence bound, positive inverse monodromy, or Perron spectral properties. Thus the complete global and Floquet conclusions remain analytical arguments or applications of cited theory, not end-to-end Lean theorems.

## CI and preserved history

At [7536016](https://github.com/reggaesharkk/physics-v1-dynamical-sector/commit/75360162dcde231b8086b34971fe273578cc57e2): [Lean #20](https://github.com/reggaesharkk/physics-v1-dynamical-sector/actions/runs/49273839745), [Appendix #43](https://github.com/reggaesharkk/physics-v1-dynamical-sector/actions/runs/49273839683), [interval PR #7](https://github.com/reggaesharkk/physics-v1-dynamical-sector/actions/runs/49273839721) and [interval push #6](https://github.com/reggaesharkk/physics-v1-dynamical-sector/actions/runs/49273827323) all passed. Earlier checkpoints follow.

| Checkpoint | Result |
|---|---|
| [Formal Periodic-Orbit Bounds, run 49088864354](https://github.com/reggaesharkk/physics-v1-dynamical-sector/actions/runs/49088864354) | **PASS** — all 30 roots, standard axioms only, no `sorryAx` |
| [Appendix A v1.5 verification, run 49088864396](https://github.com/reggaesharkk/physics-v1-dynamical-sector/actions/runs/49088864396) | **PASS** — six-face Lean certificate and 60/750/1450-digit numerical/symbolic suite |
| [Run 49083516115](https://github.com/reggaesharkk/physics-v1-dynamical-sector/actions/runs/49083516115) | **Historical failure** — cache command formatting; repaired |
| [Run 49083633644](https://github.com/reggaesharkk/physics-v1-dynamical-sector/actions/runs/49083633644) | **Historical failure** — tanh derivative elaboration; repaired at `60c8778` |
| [Run 49085261343](https://github.com/reggaesharkk/physics-v1-dynamical-sector/actions/runs/49085261343) | **Historical failure** — formal README hash mismatch; repaired at `2b8cd8b` |
| [Run 49086334848](https://github.com/reggaesharkk/physics-v1-dynamical-sector/actions/runs/49086334848) | **Historical failure** — first divergence-derivative proof used function extensionality on scalar goals; repaired at `bd07f26` |

### Research timeline

- [3a9a625](https://github.com/reggaesharkk/physics-v1-dynamical-sector/commit/3a9a6256d2adc5250621fd8743f960732b73bf05) — quantitative periodic-orbit contraction estimate.
- [b024e09](https://github.com/reggaesharkk/physics-v1-dynamical-sector/commit/b024e0928031ca18d6e010f4870ae2113851d9bb) — strict mean-processing surplus and positive Floquet structure.
- [619a975](https://github.com/reggaesharkk/physics-v1-dynamical-sector/commit/619a975c405f86369704b4e2ac23a09149b8f3a) — initial 11-root formal package and CI.
- [063a583](https://github.com/reggaesharkk/physics-v1-dynamical-sector/commit/063a58310feea5903349fbb6095e0ee78d1fe89b) — pinned Lean CI bootstrap repair.
- [385c3e9](https://github.com/reggaesharkk/physics-v1-dynamical-sector/commit/385c3e97e5e9e205a33d3332c456f753270ba5dd) and [383bdf8](https://github.com/reggaesharkk/physics-v1-dynamical-sector/commit/383bdf8fcda060361ef8ce8d510c0ff74914df71) — expanded formal scope; first cache and elaboration attempts recorded above.
- [60c8778](https://github.com/reggaesharkk/physics-v1-dynamical-sector/commit/60c877806372c91d7062c124f88e974e3e14a293) — accepted 26-root formal checkpoint and two passing workflows.
- [f376081](https://github.com/reggaesharkk/physics-v1-dynamical-sector/commit/f37608181769946a915eb4b513b18753d662481d) — initial competitive-system and periodic-orbit stability review.
- [4e93a85](https://github.com/reggaesharkk/physics-v1-dynamical-sector/commit/4e93a85310abe4525a2c35c8fcbe16067a5f1e93) — conservative literature-theorem application and synchronized evidence classification.
- [2b8cd8b](https://github.com/reggaesharkk/physics-v1-dynamical-sector/commit/2b8cd8b16d261c7f7202ffc41538e71560c18911) — formal package checksum repair after the documentation update.
- [8bb7aea](https://github.com/reggaesharkk/physics-v1-dynamical-sector/commit/8bb7aeae983bd6b9e26c92f61b1ee0d6dd6b2fb4) — recorded the first direct divergence proof attempt and multi-start cycle scan; initial formal build failed.
- [d165df7](https://github.com/reggaesharkk/physics-v1-dynamical-sector/commit/d165df7355328b34c8f2bcdfc2a597f732c3c8a4) — corrected the three partial derivative formulas; the first proof-tactic repair still failed and is preserved in run 49086334848.
- [bd07f26](https://github.com/reggaesharkk/physics-v1-dynamical-sector/commit/bd07f26c2079f73c94e5eb1a15415be8e58b365e) — repaired scalar derivative proof goals; 30-root formal and Appendix workflows passed.
- [a8e74e6](https://github.com/reggaesharkk/physics-v1-dynamical-sector/commit/a8e74e607019a4e2da481c6eeec69515bf0f8926) — weighted stability criterion.

- [6f609e3](https://github.com/reggaesharkk/physics-v1-dynamical-sector/commit/6f609e37330738ba61bc4ced843e5b18510219b3) — added the reproducible Arb/Acb critical-Hopf sign-change certificate and exact rational zero bracket.

- [4f28f0f](https://github.com/reggaesharkk/physics-v1-dynamical-sector/commit/4f28f0f320709a7d885fa1a1ca86b947a413b99b) — generalized Hopf certificate.

- [2d093fb](https://github.com/reggaesharkk/physics-v1-dynamical-sector/commit/2d093fb6700d042b138cb80279928225a2109b86) — independent tensors and 31 accepted roots.
- [7f5b721](https://github.com/reggaesharkk/physics-v1-dynamical-sector/commit/7f5b7215bb4c138451d97dccef0bd8c54a264c7d) — Two-cycle proof and 32nd Lean root.
- [3cf2181](https://github.com/reggaesharkk/physics-v1-dynamical-sector/commit/3cf2181817cada4c2d9bc8ccd00b1eedd70fe61f) — ARM64 evidence and interval workflow repair.
- [7d74903](https://github.com/reggaesharkk/physics-v1-dynamical-sector/commit/7d7490306067b2a216c2a338194734a5a53fa583) — First manuscript.
- [7536016](https://github.com/reggaesharkk/physics-v1-dynamical-sector/commit/75360162dcde231b8086b34971fe273578cc57e2) — Illustrated revision.

## Reproduce the checks

From a fresh clone, check out the paper revision. Run each later command block from the repository root.

```bash
git checkout --detach 75360162dcde231b8086b34971fe273578cc57e2
python3 -m pip install --only-binary=:all: python-flint==0.9.0
python3 research/critical_hopf_interval_audit.py
python3 research/bautin.py
python3 research/tensor_check.py
python3 research/validate.py
```

Expect four validation passes: each cycle at the central gain and over the interval. The [ARM64 replay](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/evidence/20261213-arm64/README.md) also tested order 34 and 256-bit working precision after import. It uses the same integrator.

### Lean 4.35.0 and pinned Mathlib

```bash
cd research/formal-periodic-bounds
sha256sum --strict -c SHA256SUMS
MATHLIB_NO_CACHE_ON_UPDATE=1 lake update
lake exe cache get Mathlib.Analysis.SpecialFunctions.Trigonometric.DerivHyp \
  Mathlib.Analysis.Convex.Deriv Mathlib.Analysis.Calculus.LocalExtr.Basic \
  Mathlib.Algebra.Ring.Periodic Mathlib.Analysis.SpecialFunctions.Trigonometric.Deriv \
  Mathlib.Analysis.SpecialFunctions.Trigonometric.Bounds Mathlib.Analysis.Calculus.Taylor \
  Mathlib.Tactic.FieldSimp Mathlib.Tactic.Ring Mathlib.Tactic.Linarith \
  Mathlib.MeasureTheory.Integral.IntervalIntegral.Basic \
  Mathlib.MeasureTheory.Integral.IntervalIntegral.FundThmCalculus
lake build PeriodicBounds PeriodicIntegral PeriodicBalance Floquet Divergence
lake env leanchecker PeriodicBounds PeriodicIntegral PeriodicBalance Floquet Divergence
```

The expanded axiom audit is in [the formal CI workflow](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/.github/workflows/formal-periodic-bounds.yml). Failure and repair history is recorded in [`research/formal-periodic-bounds/VERIFICATION_HISTORY.md`](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/formal-periodic-bounds/VERIFICATION_HISTORY.md). The separate Appendix A checks use Python 3.11 and elan:

```bash
cd appendix/v1.5
lake exe cache get
lake build BoundaryVerification
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python verification_patch_v1_5.py
```

The release guide lists expected outputs and checksums: [Appendix A v1.5 README](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/appendix/v1.5/README.md). The v1.4 line remains frozen in [the archived source tree](https://github.com/reggaesharkk/physics-v1-dynamical-sector/tree/75360162dcde231b8086b34971fe273578cc57e2/appendix/v1.4/), with earlier records in [`analysis/`](https://github.com/reggaesharkk/physics-v1-dynamical-sector/tree/75360162dcde231b8086b34971fe273578cc57e2/analysis/).
