# Global classification on the bistability slab

Branch `research/global-slab-classification`, based on `d406f5a`. The full
mathematics is in [SLAB.md](SLAB.md), and the final report with exact numbers is
[REPORT.md](REPORT.md). Machine-readable decisions are in
[ACCEPTANCE.json](ACCEPTANCE.json) and the evidence manifest is in
[SHA256SUMS](SHA256SUMS).

## Result

**Theorem S (COMPUTER-ASSISTED CERTIFIED).** Fix E = 43/100 and let
S = [52924245/10^7, 5292434/10^6]. For every gain e ∈ S:

* the system has a unique equilibrium, a hyperbolic sink;
* it has no nonconstant periodic orbit for e < f;
* it has exactly one at e = f (non-hyperbolic, quadratic fold);
* it has exactly two for f < e ≤ b: one attracting and one saddle, both
  hyperbolic.

The fold f is unique on S. All cycles with gain in S lie on one smooth arc,
so there are no isolas, no secondary folds and no off-component neutral
cycles in this gain range. The d406f5a exclusion obligation
"G = 0 and (M = 0 or det DG ≤ 0)" is empty on S (Corollary 9.1).

## Evidence

| item | file | class |
|---|---|---|
| attractor box for all e ≤ b | SLAB.md §2 (Lemma K′-mono) | PROVED |
| exterior [Y_L, Y_B] over S | `exterior_slab_ledger.json` | COMPUTER-ASSISTED CERTIFIED |
| graph zone [Y_B, 7.9845] over S | `cells_ledger.json`, `cells_results.jsonl` | COMPUTER-ASSISTED CERTIFIED |
| near the equilibrium, 10^-8 ≤ s ≤ 0.0155 + 10^-14 | `blowup5_ledger.json`, `blowup_ext_ledger.json` | COMPUTER-ASSISTED CERTIFIED |
| Lyapunov ball, s ≤ 1.14·10^-8 | `lyapunov_slab.json` | COMPUTER-ASSISTED CERTIFIED |
| z-ranges near the equilibrium | `cone_slab_results.jsonl` | COMPUTER-ASSISTED CERTIFIED |
| multiplier signs on the graph | `floquet_slab.json` | COMPUTER-ASSISTED CERTIFIED |
| exact composition | `assemble_slab.py` | exact rational check |
| ledger bookkeeping | `formal/` | KERNEL-VERIFIED (bookkeeping only) |
| quantitative three-parameter box | SLAB.md §10 | OPEN |

## Reproduction

Requires Python 3.13 with python-flint 0.9.0, numpy 2.5.3, scipy 1.18.1 and
mpmath 1.4.1, plus Lean 4.35.0 for `formal/`, on an x86-64 CPU with AVX2
and FMA. Every computing script calls `fpenv.ensure()` before numpy loads.
That pins the OpenBLAS and numpy kernels, so ledger entries replay bit for
bit on any such CPU (REPORT.md §4a). Run from this directory:

```bash
PROCS=4 python slab_exterior.py
```
```bash
PROCS=2 python slab_cone.py
```
```bash
python -c "import slab_lyap as L; L.write_ledger()"
```
```bash
python blowup5.py
```
```bash
PROCS=4 python blowup_ext.py
```
The committed cell ledger comes from the pinned regeneration on the grid
of the first run:
```bash
PROCS=4 python regen_cells_pinned.py
```
The first run itself:
```bash
PROCS=4 python slab_cells.py "$(python -c 'import sys; sys.path.insert(0,"../global-closure"); import exterior as X; print(X.Y_B)')" 79845/10000
```
```bash
PROCS=4 python floquet_slab.py
```
```bash
python assemble_slab.py
```
```bash
python negative_tests_slab.py
```
```bash
python selftest_slab.py
```
```bash
python verify_slab.py cells --all --procs 4
```
```bash
cd formal && python gen_ledger_slab.py && lake build && lake env lean AxiomsSlab.lean
```

All long runs resume from their `*_results.jsonl`. `verify_slab.py` replays
any ledger (`exterior`, `cells`, `blowup`, `blowup_ext`, `cone`, `floquet`, `lyapunov`),
either completely (`--all`, optionally `--shard k/n`) or as a seeded sample
(`--sample N`). A sample is a sampled revalidation, not a complete replay.
