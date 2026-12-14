<p align="center"><a href="https://github.com/reggaesharkk/Reggae-shark-universe-"><img src="https://raw.githubusercontent.com/reggaesharkk/Reggae-shark-universe-/main/assets/universe_bar.svg" alt="Reggae Shark Universe — public research map" width="100%" /></a></p>

<p align="center"><a href="https://github.com/reggaesharkk/Reggae-shark-universe-">Public research map</a> &nbsp;·&nbsp; <a href="https://github.com/reggaesharkk?tab=repositories">All public repositories</a> &nbsp;·&nbsp; <a href="https://orcid.org/0009-0002-1170-4487">ORCID</a></p>

# Physics v1.5 · Dynamical Sector

**Prince Upadhyay** · Independent researcher · [ORCID](https://orcid.org/0009-0002-1170-4487)

## One set of equations, two stable outcomes

Keep every parameter fixed and change only the starting point. In this three-variable model, some trajectories settle to a steady state. Others keep oscillating, repeating a cycle every **16.05 time units**. A second cycle takes slightly less time and is unstable.

**[Read the illustrated preprint](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/bistability.pdf)** · [Follow the proof](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/two-cycle.md) · [Inspect the code](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/validate.py) · [See the raw bounds](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/validate.log)

![Two periodic orbits projected onto the state plane, with the equilibrium and one period of each signal](https://raw.githubusercontent.com/reggaesharkk/physics-v1-dynamical-sector/75360162dcde231b8086b34971fe273578cc57e2/research/orbits.svg)

*The dots mark upward crossings of the same section. The curves are numerical illustrations. The proof uses interval bounds on the first return.*

## What the calculation establishes

At equal gate widths **0.43** and feedback gain **5.292434**, the following three motions coexist. The result holds throughout a closed gain interval of radius $10^{-21}$ around that value.

| Motion | Primitive period | Larger transverse multiplier |
|---|---:|---:|
| Stable equilibrium | — | — |
| Saddle cycle | 16.023373545604 ± 7.17 × 10⁻¹³ | 1.0000165 ± 2.31 × 10⁻⁸ |
| Attracting cycle | 16.046853228080 ± 6.52 × 10⁻¹³ | 0.99989330 ± 7.61 × 10⁻⁹ |

A transverse multiplier measures how a small disturbance changes after one circuit. On the shorter cycle one disturbance grows by about **16.5 parts per million** per turn. On the longer cycle the slowest decaying disturbance shrinks by about **106.7 parts per million**. The other transverse multiplier is positive and smaller than $1.2\times10^{-7}$ on both cycles.

![Certified distances of the larger transverse multipliers from one, in millionths](https://raw.githubusercontent.com/reggaesharkk/physics-v1-dynamical-sector/75360162dcde231b8086b34971fe273578cc57e2/research/margins.svg)

## How the evidence fits together

| Question | Result and evidence |
|---|---|
| Can trajectories escape? | [Analytical bounds](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/global-dynamics.md) give a compact absorbing region and uniform persistence for each fixed positive parameter set. |
| When do oscillations appear? | [Two calculations of the generalized Hopf point](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/independent.md) identify a change of criticality near width 0.431106009. The local theory predicts a region with two cycles. |
| Do the cycles exist at the stated settings? | [Validated shooting](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/two-cycle.md) encloses two distinct first returns using 192-bit Arb arithmetic and order-30 Taylor bounds. The proof works directly with the original equations. |
| What did Lean check? | The [six boundary faces](appendix/v1.5/BoundaryVerification.lean) and [32 selected theorem roots](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/formal-periodic-bounds/AXIOMS.txt) cover parts of the analysis. The interval integrator remains outside the Lean kernel. |
| Has the computation been repeated? | The [ARM64 replay](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/evidence/20261213-arm64/README.md) passed at the original settings and with order 34 and increased working precision. Both runs use the same integrator. |

**Still open:** the full basin boundary, the exact location of the fold of cycles, and uniqueness above the Hopf threshold. The [wider interval trial](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/continuation.log) was inconclusive. The results concern this model; its empirical interpretation remains open.

## Reproduce the paper

The paper and its evidence are pinned to [revision 7536016](https://github.com/reggaesharkk/physics-v1-dynamical-sector/tree/75360162dcde231b8086b34971fe273578cc57e2). The research files are on [PR #5](https://github.com/reggaesharkk/physics-v1-dynamical-sector/pull/5). From an existing clone, use a separate worktree so your current checkout stays in place.

```bash
git fetch origin research/periodic-orbit-bounds
git worktree add --detach ../physics-replay 75360162dcde231b8086b34971fe273578cc57e2
cd ../physics-replay
python3 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: python-flint==0.9.0
.venv/bin/python research/validate.py
```

Expect **four passes**: the two cycles at the central gain, then both over the gain interval. For the local bifurcation calculations, run [bautin.py](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/bautin.py) and [tensor_check.py](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/tensor_check.py) in the same environment.

**Verified runs:** [Interval replay](https://github.com/reggaesharkk/physics-v1-dynamical-sector/actions/runs/49273839721) · [Lean audit](https://github.com/reggaesharkk/physics-v1-dynamical-sector/actions/runs/49273839745) · [Appendix A](https://github.com/reggaesharkk/physics-v1-dynamical-sector/actions/runs/49273839683)

<details>
<summary>Equations, analytical results and open questions</summary>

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

</details>

<details>
<summary>Lean theorem inventory, CI history and research timeline</summary>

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

</details>

<details>
<summary>Original Appendix A results and reproduction commands (main branch)</summary>

## Appendix A v1.5

| Result | Scope and evidence |
| --- | --- |
| Gate 0 (Proposition 1) | The entropy ceiling is related to extremal-surface area under the holographic dictionary assumed in the manuscript. Gate 0 remains open for non-geometric factorizations. [Read the manuscript](appendix/v1.5/Physics_v1_5_Appendix_A.pdf). |
| Boundary confinement (Theorem 3) | The [Lean certificate](appendix/v1.5/BoundaryVerification.lean) establishes the vector-field inequalities on all six faces of the gain-dependent box. The manuscript uses those inequalities to establish forward invariance. |
| Post-Hopf oscillation | The [Python verification suite](appendix/v1.5/verification_patch_v1_5.py) examines attraction numerically using return maps and Floquet calculations for the reported parameter choices. |

Cite the [archived v1.5 Lean release](https://doi.org/10.5281/zenodo.23501526).

## Reproduce the checks

From the repository root, with Python 3.11 and elan installed:

```bash
cd appendix/v1.5
lake exe cache get
lake build BoundaryVerification
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python verification_patch_v1_5.py
```

The [v1.5 release guide](appendix/v1.5/README.md) lists the six verification layers, expected numerical results, and SHA-256 checksums. Earlier work is available in the [frozen v1.4 theorem release](appendix/v1.4/) and the [analysis directory](analysis/).

</details>

## Manuscripts and archives

[Preprint source](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/bistability.typ) · [Figure generation](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/figures.py) · [Appendix A v1.5](appendix/v1.5/Physics_v1_5_Appendix_A.pdf)

Archival records: [OSF DOI 10.17605/OSF.IO/TSW4B](https://doi.org/10.17605/OSF.IO/TSW4B) and the frozen Appendix A v1.4 record [OSF DOI 10.17605/OSF.IO/U7M6H](https://doi.org/10.17605/OSF.IO/U7M6H). The active Appendix A v1.5 line is documented below; its earlier formal release remains archived at [Zenodo DOI 10.5281/zenodo.23501526](https://doi.org/10.5281/zenodo.23501526).

**Rights boundary — effective 1 October 2026:** New author-owned original material first published here from this date is **All Rights Reserved** by default.
