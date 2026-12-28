# The Bautin point: location, unfolding and exact cycle count across it

Branch `research/bautin-unfolding-closure`, based on `7f1460e` (Theorems
W1–W25, Corollary W-U21, Proposition W-ext; draft PR #12). Nothing in
`research/widths`, `research/hopf`, `research/slab` or
`research/global-closure` is modified; every new file is in this directory
or in `.github/workflows/bautin-unfolding.yml`.

* Mathematics: [BAUTIN.md](BAUTIN.md) (mechanism, location of the Bautin
  surface, Proposition G: l1 in closed form in the gate derivatives, the
  symmetric chart in s = ρ², Lemmas S, B, I, Theorem BA, Theorem L,
  Proposition N, Corollary BA-U, Theorem BA-G: global attractor and basins
  across the Bautin surface).
* Report with exact numbers: [REPORT.md](REPORT.md).
* Machine-readable decisions: [ACCEPTANCE.json](ACCEPTANCE.json); evidence
  manifest: [SHA256SUMS](SHA256SUMS); history: [CHRONOLOGY.md](CHRONOLOGY.md);
  failed approaches: [FAILED.md](FAILED.md).
* Figures (`figures_b.py`): [fig_bautin.png](fig_bautin.png) (fold–Hopf
  separation and the gain along the branch),
  [fig_bautin_diagram.png](fig_bautin_diagram.png) (bifurcation diagram and
  cycle counts near the Bautin point),
  [fig_bautin_mechanism.png](fig_bautin_mechanism.png) (Proposition G: the
  three contributions to l1).

## Result

**Theorem BA (COMPUTER-ASSISTED CERTIFIED).** For every width pair
(E_y, E_z) ∈ BA = [2/5, 23/50] × [431041/10⁶, 4312/10⁴], a box that contains
the Bautin curve E_z = E_B(E_y) (E_B ≈ 0.43110601), and every gain
κ = e·tanh(1/E_z) in the slab [K_LO, K_TOP] = [51923059/10⁷, 1622597/312500],
the nonconstant periodic orbits in the closed nonnegative octant are:

* below the Bautin curve: none below the fold surface κ_F, one at it, two
  between κ_F and the Hopf surface κ_H (a hyperbolic saddle cycle inside a
  hyperbolic attracting cycle), one attracting cycle at and above κ_H;
* at and above the Bautin curve: none for κ ≤ κ_H, one attracting cycle for
  κ > κ_H; no fold and no saddle cycle.

All of them lie on one real-analytic branch, parameterized by the squared
amplitude s through the degenerate Hopf point. The fold surface ends on the
Hopf surface exactly along the Bautin curve, with
κ_H − κ_F ∈ [10.12143452, 22.32006390]·(E_B − E_z)² and
s_F ∈ [0.7111433289, 1.504148181]·(E_B − E_z).

**Mechanism (Proposition G).** On the Hopf surface the first Lyapunov
coefficient is l1 = c₀ + c₁a + c₂a² + c₃b exactly, where a and b are the
slope and curvature terms of the z-gate tanh(z/E_z) at the equilibrium and,
at the idealized y-gate data, the cᵢ are integers times 78√26/1498181485
(PROVED, exact symbolic computation). For every E_y ∈ (0, 23/50], l1 has
exactly one zero in E_z > 0, simple, within 5.3·10⁻¹⁵ of the root
E_B* ≈ 0.43110600924392969878 of an explicit equation; the curvature term
supplies about 78 % of the cancellation of c₀ there (COMPUTER-ASSISTED
CERTIFIED). The whole Bautin curve is nondegenerate: l2 ≤ −1.0096749 and
dl1/dE_z ≤ −3.3225141 along it (Corollary G).

**Scaling laws (Theorem L, Proposition N).** (κ_H − κ_F)/(E_B − E_z)² →
C_sep ∈ [14.1396282315, 14.1409831048] and s_F/(E_B − E_z) →
C_amp ∈ [0.972737361676, 0.972826515325]; the s-chart curvature at the
Bautin point agrees with the closed-form l2, which checks the normalization
of both Lyapunov coefficients by validated shooting.

**Union (Corollary BA-U).** With Corollary W-U21 of PR #12 the classification
covers U = [2/5, 23/50] × [429/1000, 4312/10⁴] without gaps, across the
Bautin curve; the fold surface is one real-analytic function below it.

**Global attractor and basins (Theorem BA-G).** Without cycles the
equilibrium attracts every orbit; in the bistable window the basins of the
equilibrium and of the attracting cycle are separated by the stable manifold
of the saddle cycle; on and above the Hopf surface the attracting cycle
attracts every orbit off a curve through the equilibrium.

**Open.** Gains outside the slab; cycle counts for widths outside U (only
the local Hopf/Bautin picture of Corollary G extends to E_y ∈ (0, 23/50]);
basins on the fold surface beyond the limit sets; a remainder bound for
the truncated vector-field normal form (not needed: the certified model of
K in s replaces it); formal verification of the continuous dynamics (the
Lean development covers bookkeeping and exact algebra only). Details,
evidence classes and the remaining obstruction: [REPORT.md](REPORT.md).

## Files

| file | role |
|---|---|
| `wconfig.py`, `wslab.py` | shims: the box and slab registries of `../widths`, executed unchanged with the entry BA (and its chart extension 3/100) |
| `run_widths.py` | runs a `../widths` driver with this directory's registries (cone part and κ sub-slab set before the registry is imported, `FAILED.md` B17) |
| `bautin_locate.py`, `bautin_locate.json` | Proposition L: the zero of l1 over the E_y ball, transversality, l2 < 0, regularity (Arb, closed-form recursion of `../bautin.py`) |
| `l1_structure.py`, `l1_structure.json`, `l1_structure_sym.py` | Proposition G: l1 = c₀ + c₁a + c₂a² + c₃b on the Hopf surface (invariant formula, Arb), exact idealized coefficients (SymPy), global sign in E_z, the idealized Bautin width and the E_y-dependence |
| `bautin_curve.py`, `bautin_curve.json` | Corollary G: l2 < 0 and transversality along the whole Bautin curve, E_y ∈ (0, 23/50] (the recursion of `bautin_locate.py` with the y-gate as Taylor-coefficient balls) |
| `check_orbits_float.py` | floating-point closing check of sampled s-chart orbits in the original system (no proof weight) |
| `replay_hostile.py` | hostile controls of the replay functions |
| `capd/schart.cpp`, `capd/build.sh` | the symmetric half-period chart in s: CAPD C² Lohner integration of the residual R and its derivatives; pinned CAPD commit |
| `schart.py`, `schart_run.py` | s-chart cells (parametric Krawczyk, implicit derivatives, labels), s-joins, E-joins, replay |
| `bpoint.py` | point jets at s = 0: direct Bautin bracket, K_ss, K_sE, scaling constants, normal-form comparison |
| `bchart.py` | δ-chart cells (steps 1–3 of `../widths/wchart.py`): UNIQUE, OUTSIDE, EXCLUDED |
| `bfloquet.py` | trace and determinant bounds of the return map on every UNIQUE δ-cell |
| `run_global.sh` | cone parts, exterior strips and physical ray cells over BA (drivers of `../widths`) |
| `run_bautin.sh` | the Bautin-box certificate stages in order, resumable |
| `bexact.py` | exact rational ends of the boxes used, outward dyadic rounding |
| `bassemble.py` | exact assembly of all BA ledgers (BA_ASSEMBLY_PASS) |
| `bunion.py`, `union_U21_BA.json` | the union with Corollary W-U21 across the face E_z = 431041/10⁶ |
| `breplay.py` | complete or sharded replays of the δ-chart and Floquet records |
| `negative_tests_b.py` | hostile ledger corruptions and soundness probes (including Proposition G with wrong inputs) |
| `audit_decimals_b.py` | every decimal bound quoted in BAUTIN.md, REPORT.md and README.md is rounded outward from the exact certificate values |
| `formal/` | Lean bookkeeping of the BA ledgers (`BLedger.lean`), the exact algebra of the idealized Hopf data of Proposition G (`HopfIdeal.lean`), the axiom report (`AxiomsB.lean`); `lean_negative.py`: corrupted ledgers and Hopf data rejected by the kernel |
| `figures_b.py`, `make_acceptance_b.py` | the three figures; ACCEPTANCE.json |
| `box_BA/` | ledgers, results and logs |

## Reproduction

Pinned libraries: `python-flint==0.9.0 numpy==2.5.3 scipy==1.18.1
mpmath==1.3.0 sympy==1.14.0`, Python 3.13 (sympy 1.14.0 requires mpmath < 1.4; no certificate path loads mpmath, `FAILED.md` B26); floating point pinned by `../slab/fpenv.py`;
g++ 13 for the s-chart integrator. Every long run resumes from its
`*_results.jsonl`. From this directory (the box registry defaults to B1 of
`../widths`, so the box tag is set first, as in CI):

```bash
export BOX_TAG=BA
```
```bash
./capd/build.sh
```
```bash
python bautin_locate.py
```
```bash
python l1_structure.py && python l1_structure_sym.py && python bautin_curve.py
```
```bash
BOX_TAG=BA PROCS=4 ./run_global.sh
```
```bash
PROCS=4 ./run_bautin.sh
```
```bash
python negative_tests_b.py && python bunion.py && python audit_decimals_b.py
```
```bash
python check_orbits_float.py 10 && python replay_hostile.py
```
```bash
cd formal && python gen_ledger_b.py && lake build && lake env lean AxiomsB.lean && python lean_negative.py
```
```bash
python make_acceptance_b.py && python figures_b.py
```

(`python figures_b.py mechanism` draws the Proposition G figure alone; it
needs no chart data.)

Complete replays (as in CI):

```bash
PROCS=4 python schart_run.py replay cells
```
```bash
PROCS=4 python schart_run.py replay joins && PROCS=4 python schart_run.py replay ejoins
```
```bash
python breplay.py bchart --procs 4 && python breplay.py floquet --procs 4
```
```bash
python bpoint.py verify
```
```bash
for k in 0 1; do PART=$k python run_widths.py verify_w.py cone --all --procs 4; done
```
```bash
python run_widths.py verify_w.py exterior --all --procs 4 && python run_widths.py verify_w.py cells --all --procs 4
```
