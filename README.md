<p align="center"><a href="https://github.com/reggaesharkk/Reggae-shark-universe-"><img src="https://raw.githubusercontent.com/reggaesharkk/Reggae-shark-universe-/main/assets/universe_bar.svg" alt="Reggae Shark Universe — public research map" width="100%" /></a></p>

<p align="center"><a href="https://github.com/reggaesharkk/Reggae-shark-universe-">Public research map</a> &nbsp;·&nbsp; <a href="https://github.com/reggaesharkk?tab=repositories">All public repositories</a> &nbsp;·&nbsp; <a href="https://orcid.org/0009-0002-1170-4487">ORCID</a></p>

# Physics v1.5 · Dynamical Sector

**Prince Upadhyay** · Independent researcher · [ORCID](https://orcid.org/0009-0002-1170-4487)

## Research overview · 31 December 2026

I study what a bounded nonlinear system can do, how its long-term behaviour changes with feedback, and how much information and intervention are needed to move it between possible outcomes.

Three questions now organize this work: **which attractors exist, how they can be controlled, and how their certificates can be independently checked.** The numerical evidence, analytical arguments and Lean kernel results are deliberately distinguished.

| Research front | Current result | Evidence |
|---|---|---|
| Bistability at fixed gain | One stable equilibrium and exactly two primitive periodic orbits at equal widths 0.43 and gain 5.292434 (computer-assisted global exclusion) | [Stage II exclusion](research/global-closure/EXTERIOR.md) |
| Fold, Hopf point and exact counts in the gain | At widths 0.43, for every gain in [5.2924245, 5.292445]: no cycle below the fold, one at it, two between the fold and the Hopf threshold, one attracting cycle at and above it; the fold is unique and all cycles lie on one branch | [Slab theorem](research/slab/REPORT.md) · [Fold-to-Hopf theorem](research/hopf/REPORT.md) |
| Two gate widths | The same classification uniformly over the width box [2/5, 23/50] × [429/1000, 431041/10⁶]; one fold surface, with explicit bounds on the fold–Hopf separation | [Width-box report](research/widths/REPORT.md) |
| Bautin point | Bautin curve located to width 5.72·10⁻¹³ near E_z ≈ 0.43110601; closed-form first Lyapunov coefficient with exactly one zero; exact cycle counts across the curve; fold–Hopf gap ∝ (E_B − E_z)², limit constant in [14.1396, 14.1410]; attractor and basins | [Bautin report](research/bautin/REPORT.md) · [Mathematics](research/bautin/BAUTIN.md) |
| Manuscript | Plain-English 14-page account of the cycle classification from one gain value to the Bautin point | [PDF](manuscript/cycle-classification/paper.pdf) · [Source](manuscript/cycle-classification/) |
| Geometry of Bounded Agency | Bidirectional moderate-gain transfer, robust basin entry, feedback cost advantage and quantitative common-control bounds | Separate research archive; latest checkpoint `7e3c77c` (private supporting evidence) |
| Floquet formal verification (separate e=20 configuration) | 2,400/2,400 integer rows replayed; consolidated closure: Lean theorem `FloquetConcreteLedger.verified_floquet_return` with independent assurance | [Consolidated closure](research/floquet-consolidated/README.md) · [V46 evidence and replay](research/floquet-formal-recovery-v46/README.md) |

### Global dynamics: beyond coexistence

At the fixed gain $b=5.292434$, the global closure proof excludes additional periodic orbits in the physical nonnegative octant. The saddle cycle separates the two open basins in the open octant.

The later phases extend this to exact counts over whole parameter regions (all COMPUTER-ASSISTED CERTIFIED, with complete CI replay at each phase head):

- **Gain slab containing the fold** ([research/slab](research/slab/REPORT.md)). On $[5.2924245, b]$ the equilibrium is a hyperbolic sink; there is no cycle below the fold $f\approx5.29242459657590115$, one quadratic fold cycle at $f$, and exactly two hyperbolic cycles for $f<e\le b$. The fold is unique and there are no disconnected cycle families.
- **Through the Hopf point** ([research/hopf](research/hopf/REPORT.md)). On $[b, 5.292445]$ the saddle cycle shrinks into the equilibrium at $e_H\approx5.29244219387244$ and the attracting cycle continues through it: counts 0 / 1 / 2 / 1 across fold and Hopf threshold.
- **Two gate widths** ([research/widths](research/widths/REPORT.md)). The classification holds uniformly over $[2/5,23/50]\times[429/1000,431041/10^6]$ in 21 certified boxes, with one $C^1$ fold surface.
- **Bautin point** ([research/bautin](research/bautin/REPORT.md)). A symmetric chart in the squared amplitude makes the degenerate Hopf point an ordinary fold. The Bautin curve lies in $[0.4311060092435, 0.4311060092442]$; $l_1$ is an exact polynomial in the slope and curvature of the $z$-gate and changes sign once; exact counts hold across the curve, with certified scaling laws and the global attractor and basins.

Correction: earlier documents gave the Bautin width as 0.4311067; the certified value is 0.43110601.

[Stage II exclusion](research/global-closure/EXTERIOR.md) · [Rational continuation checker](research/multiplicity/check.py) · [Persistence argument](research/persistence-count.md) · [Manuscript](manuscript/cycle-classification/paper.pdf)

### Geometry of Bounded Agency — controlled transitions

The related research develops finite-world decision models, information bounds, action construction, noisy observations, adaptive control and ordered interventions. Its continuous-system extension uses the width-0.43 soft-wall model, not the separate e=20 Floquet benchmark.

The exact equilibrium is invariant under gain-only modulation. Transfer results concern perturbed initial states in its basin, or states near the attracting cycle, followed by restoration of the original gain.

| Certified control milestone | Result |
|---|---|
| Moderate-gain forward transfer | Gain 5.9999999999995 for 330 time units |
| Moderate-gain reverse transfer | Gain 5.000005 for 820 time units in the original certificate |
| Robust forward transfer | 66 time units from a different certified perturbed start |
| Robust reverse transfer | 155 time units from a certified starting neighborhood; 194 for the all-phase schedule |
| Enlarged return-section region | Radius $7.5\times10^{-5}$ |
| Common observation-free schedule | Gain 6 for 400.242443 time units, then gain 5 for 93.702111, then restore 5.292434 |
| Quantitative limits | $87.22\le J^*_{\rm common}\le310.599627551912$ |
| Feedback cost | Expected effort at most 66.37910547566 for the specified original 90/10 class prior and sensor model, including one unit of observation cost |

Here $J=\int |e(t)-5.292434|\,dt$ until restoration. The common-control certificate covers slow and fast shifted-coordinate starting boxes of radii $10^{-13}$ and $4\times10^{-8}$, respectively, under its stated error model. The nominal common schedule cost is an upper bound; the lower bound is universal within the specified successful gain-only class. Neither is an optimality certificate. The feedback comparison uses the original measurement contract, not a new sensor certificate for the enlarged boxes.

The strengthened nonlinear switching audit resolved the 66 previously inconclusive entries of the 195-case grid (78 positive, 78 negative, 39 exact identities). The quantitative-limits archive records eight matching numerical replay logs, independent integer polynomial corner checks, SharkByte VM and Certify scalar receipts and four additional Lean checks. These are computer-assisted results with documented assumptions. Full nonlinear integration in Lean, independent broad derivative validation, practical low-slew control and global optimality remain open.

Research checkpoints: moderate gain `88310d1` → robust control `245d5f4` → quantitative limits `7e3c77c`. These are separate archive commits, not merged commits in this repository. Private archives, waveforms beyond the public summary, and supporting checkpoint contents are not published here.

### Floquet verification — Colab V46 recovery

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/reggaesharkk/physics-v1-dynamical-sector/blob/b998a059d11d453e6a57ea795a77ae4b3ab7410c/research/floquet-formal-recovery-v46/Floquet_V46_Colab.ipynb) &nbsp; [Notebook source](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/b998a059d11d453e6a57ea795a77ae4b3ab7410c/research/floquet-formal-recovery-v46/Floquet_V46_Colab.ipynb) · [Replay guide](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/b998a059d11d453e6a57ea795a77ae4b3ab7410c/research/floquet-formal-recovery-v46/README.md)

The notebook is a guided, **unexecuted** recovery workflow. Full replay and additional shard generation require the pinned private historical checkpoint; the published sanitized material does not provide that archive.

| Verification layer | Status |
|---|---|
| V43 historical tally | 177 accepted root checks, including replays (not 177 distinct theorems) |
| V44 historical ledger | 8 accepted shards covering 2,400 rows |
| V45 original pilots | 0 accepted; failure preserved |
| V46 repaired pilots | **4/4 accepted**, Lean 4.35.0; 47 original conjuncts per pilot retained |
| Independent Python integer replay | **2,400/2,400 rows**, 48 resumable receipts, adjacent links and stored return arithmetic |
| Corruption control | Rejected; false acceptance theorem exits 1 |
| Full row-by-row Lean replay | Open |
| Real ODE, return-map and Floquet soundness | Open |

| Lean pilot | Recorded runtime | Peak memory (bytes) |
|---|---:|---:|
| `pilot_0_pass` | 45.094 s | 849231872 |
| `pilot_799_pass` | 44.844 s | 884981760 |
| `pilot_1599_pass` | 45.844 s | 861487104 |
| `pilot_2399_pass` | 42.078 s | 855965696 |

Only `propext`, `Classical.choice` and `Quot.sound` appear in the four accepted pilot logs. The chunked sources import Std and preserve the original predicates. The published [recovery commit](https://github.com/reggaesharkk/physics-v1-dynamical-sector/commit/b998a059d11d453e6a57ea795a77ae4b3ab7410c) retains sanitized evidence, source-bound receipts and a resumable generator. The original private checkpoint remains private. No new CI verdict is inferred from these local kernel logs.

**Configuration boundary:** the e=20 campaign checks a different state/variational certificate from the width-0.43 bistability and control system. Integer certificate replay is not a proof of continuous-flow correspondence. The remaining work is to connect outward rounding, transcendental and Taylor bounds, Picard tubes, variational estimates, return-time enclosure, Krawczyk existence and Floquet stability in the real ODE.

### Research infrastructure and reproducibility

| Environment | Role |
|---|---|
| Local Windows / Ubuntu WSL | Exact arithmetic and optimized Python replays, interval C++ integration, resource measurements |
| Google Colab | Historical Lean and arithmetic campaigns; resumable V46 notebook above |
| Arb / python-flint and directed-rounding C++ | Validated numerical enclosures |
| Lean | Kernel checks of selected analytical and arithmetic obligations |
| SharkByte VM / Certify | Separate policy and scalar-effort checks; not an ODE integrator certificate |

The fixed-gain, continuation, control and Floquet milestones are research results within their declared models. They do not establish a general physical law, consciousness claim, universal control optimum or scientific priority.

---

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

**Historical checkpoint scope:** this original paper did not settle the full basin boundary, the fold of cycles, or uniqueness above the Hopf threshold. The research overview above records subsequent progress. The [wider interval trial](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/continuation.log) was inconclusive. The results concern this model; its empirical interpretation remains open.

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
| Cyclewise sufficient stability test | **Analytical criterion; later conditional certificate.** A weighted matrix-norm bound gives an explicit integral condition forcing the larger transverse multiplier below $1$. The original DOP853 trial was exploratory. V46 now independently replays the stored e=20 integer certificate; complete analytic correspondence and kernel verification remain open (see research overview). |
| Parameter counterexamples | **Analytical examples.** With all parameters fixed as specified in [the global analysis](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/global-dynamics.md), gain $e=0.01$ satisfies the singleton-equilibrium sufficient condition, while $e=20>e_c\approx10.2844$ has an unstable equilibrium and a stable periodic orbit. This rules out universal equilibrium convergence across gains. |

The archived v1.4 positivity theorem concerns the quadratic reduction. Finite gate widths change the derivative tensors. See the [first sign-change audit](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/critical_hopf_interval_audit.json), [exploratory cycle scan](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/periodic_cycle_scan.json) and [weighted Floquet trials](https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/75360162dcde231b8086b34971fe273578cc57e2/research/weighted_floquet_bound_scan.json).

### What remains open

- Cycle counts for gains outside the certified slabs (in particular uniqueness of the periodic orbit far above threshold) and for widths outside $[2/5,23/50]\times[429/1000,4312/10^4]$.
- Basin geometry on the fold surface beyond the limit sets, and the extent of the separating manifold outside the attractor.
- Full Lean derivations connecting all three ODEs to the variational equation, divergence integral, Liouville identity and Perron properties; Lean currently checks ledger bookkeeping and exact algebra only.
- Empirical physical interpretation and worldwide originality remain unestablished.

Competitive-system theorems classify omega-limits but do not supply cycle uniqueness or stability by themselves; see [Grün's statement of the Smith theorem and its limits](https://kluedo.ub.rptu.de/frontdoor/deliver/index/docId/641/file/gruen_202.pdf#page=5). The stable-cycle implication is from [Zhu and Smith (1994)](https://doi.org/10.1006/jdeq.1994.1063).

</details>

<details>
<summary>Lean theorem inventory, CI history and research timeline</summary>

## Historical formal verification — 32 audited theorem roots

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
