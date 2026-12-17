# From the fold through the Hopf point

Branch `research/fold-hopf-global-classification`, based on `f8585ad`
(Theorem S, draft PR #9). Nothing in `research/slab` or
`research/global-closure` is modified; every new file is in this directory,
in `formal/`, or in `.github/workflows/fold-hopf.yml`.

* Mathematics: [CHAIN.md](CHAIN.md) (slab S2, chart cells, Theorem S2,
  Corollary FH) and [NORMAL_FORM.md](NORMAL_FORM.md) (normal form at
  E = 43/100, Proposition H, fold asymptotics).
* Report with exact numbers: [REPORT.md](REPORT.md).
* Machine-readable decisions: [ACCEPTANCE.json](ACCEPTANCE.json); evidence
  manifest: [SHA256SUMS](SHA256SUMS); history: [CHRONOLOGY.md](CHRONOLOGY.md);
  failed approaches: [FAILED.md](FAILED.md).

## Result

Fix E = 43/100. Let e₋ = 52924245/10^7, b = 5292434/10^6,
e_top = 5292445/10^6, f the certified fold gain and e_H the Hopf gain
(e₋ < f < b < e_H < e_top).

**Corollary FH (COMPUTER-ASSISTED CERTIFIED).** In the closed nonnegative
octant the equilibrium p is unique for every gain, and the nonconstant periodic
orbits are:

| gain | cycles | equilibrium |
|---|---|---|
| e₋ ≤ e < f | none | hyperbolic sink |
| e = f | one, non-hyperbolic (quadratic fold) | hyperbolic sink |
| f < e < e_H | exactly two: attracting and saddle, both hyperbolic | hyperbolic sink |
| e = e_H | exactly one: attracting | spectrum {±iω, −(3+m)}, l1 > 0 |
| e_H < e ≤ e_top | exactly one: attracting | saddle-focus, 2-dim unstable manifold |

The saddle cycle is the subcritical Hopf branch: its crossing distance to p
is a continuous, strictly monotone function δ(e) with δ(e) → 0 as e ↑ e_H,
δ(e) ~ κ_H (e_H − e)^{1/2}. The attracting cycle continues through e_H with no
secondary bifurcation. In the blow-up chart both cycles lie on one certified
curve of zeros δ ↦ (c, T, h(δ)) issuing from the Hopf point: h decreases from
e_H (saddle half), turns at the fold and increases through e_H to e_top
(attracting half). There are no isolas or disconnected families in this gain
range.

Why the diagram has this shape: at E = 43/100 the first Lyapunov coefficient
l1 = 0.003675 is small and positive, and the second is l2 = −1.0072
(both certified). This is the unfolding of the Bautin point at
E ≈ 0.431106: a subcritical Hopf at e_H whose cycle branch turns at
amplitude ρ* ≈ l1/|l2| and gain gap e_H − f ≈ ω l1²/(4|l2| Re λ′). The
truncated normal forms reproduce the certified gap to 3·10⁻⁸ relative
(NUMERICALLY SUPPORTED, no remainder bound); the certified statement comes
from the blown-up shooting chart, which is the gain-parametric blown-up
return map with the vanishing amplitude factored out.

## Evidence

| item | file | class |
|---|---|---|
| normal-form coefficients at E = 43/100 | `nf_audit.json` | COMPUTER-ASSISTED CERTIFIED |
| Proposition H (h(0) = e_H, h′(0) = 0, h″(0) = −0.06555) | NORMAL_FORM.md §4 | PROVED + certified constants |
| attractor box for all e ≤ e_top | CHAIN.md §2 (Lemma K″-mono) | PROVED |
| exterior [Y_L″, Y_B] over S2 | `exterior_s2_ledger.json` | COMPUTER-ASSISTED CERTIFIED |
| physical cells [Y_B, Y_STAR ≈ 7.94786] over S2 | `cells_s2_ledger.json` | COMPUTER-ASSISTED CERTIFIED |
| chart cells δ ∈ [0, 0.025 + 10⁻¹³] over S2 (Hopf point, saddle half) | `chain_ledger.json` | COMPUTER-ASSISTED CERTIFIED |
| chart cells δ ∈ [0.025 + 10⁻¹³, 8 + 10⁻¹³ − Y_STAR] (fold, attracting half) | `chain_ext_ledger.json` | COMPUTER-ASSISTED CERTIFIED |
| zone P− cone over S2 | `cone_s2_results.jsonl` | COMPUTER-ASSISTED CERTIFIED |
| multiplier bounds on the attracting chart cells | `floquet_s2.json` | COMPUTER-ASSISTED CERTIFIED |
| exact composition | `assemble_s2.py` | exact rational check |
| ledger bookkeeping | `formal/` | KERNEL-VERIFIED (bookkeeping only) |
| fold location from the normal form | NORMAL_FORM.md §3 | NUMERICALLY SUPPORTED |
| gains below e₋ or above e_top | REPORT.md §7 | OPEN |
| explicit three-parameter box | REPORT.md §7 | OPEN |

## Reproduction

Python 3.13 with python-flint 0.9.0, numpy 2.5.3, scipy 1.18.1, mpmath 1.4.1
on x86-64 with AVX2 and FMA; Lean 4.35.0 for `formal/`. The floating-point
kernels are pinned by `../slab/fpenv.py` (imported by `s2config.py`). Long
runs resume from their results file. From this directory:

```bash
python nf_audit.py
```
```bash
PROCS=2 python cone_s2.py
```
```bash
PROCS=4 python exterior_s2.py
```
```bash
PROCS=4 python cells_s2.py
```
```bash
python cells_s2.py ledger
```
```bash
PROCS=4 python chain.py
```
```bash
PROCS=4 python chain_ext.py
```
```bash
PROCS=4 python floquet_s2.py
```
```bash
python assemble_s2.py
```
```bash
python negative_tests_s2.py
```
```bash
python verify_s2.py chain --all --procs 4
```
```bash
python verify_s2.py chain_ext --all --procs 4
```
```bash
cd formal && python gen_ledger_s2.py && lake build && lake env lean AxiomsS2.lean
```

`PROCS=4 python cells_s2.py` reruns the whole physical-cell tree on
[Y_B, 7975/1000]; its leaves above Y_STAR do not close (FAILED.md F8) and are
not used, so the run is stopped once the leaves below Y_STAR are resolved;
`python cells_s2.py ledger` then writes the ledger on [Y_B, Y_STAR].
`verify_s2.py KIND --all` is a complete replay; `--sample N` is a seeded
sampled revalidation and is reported as such. The workflow
`.github/workflows/fold-hopf.yml` runs complete replays of every ledger.
