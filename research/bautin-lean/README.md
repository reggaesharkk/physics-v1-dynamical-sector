# BautinLean — Zero-Mathlib Lean 4.35.0 Engine & Proposition G Kernel Proofs

Standalone, zero-dependency Lean 4.35.0 (`eb6cafb7290e8bd5f2937522d8d804f58f02bafc`)
package built on branch `research/bautin-lean-engine`. No frozen directory or
manifest in this repository was modified.

## Why zero Mathlib

The historical `e=20` Nanoda closure took **10,201 s (~2.83 h)** over
**1,001,529 declarations / 3.66 GB export**. This package uses **Lean 4 core
(`Init`) only**: clean rebuild takes **~2 seconds**, zero `sorry`, zero
`native_decide`, zero `axiom`, and only standard axioms (`propext`,
`Classical.choice`, `Quot.sound` — most theorem roots depend on **no axioms at
all**).

## Modules and Verified Results

| Module | What is kernel-verified | Axiom status |
|---|---|---|
| [`BautinLean/PolyInterval.lean`](BautinLean/PolyInterval.lean) | Precision-parameterized fixed-point interval arithmetic (generalizing `FloquetCore.S = 2^192`): Euclidean floor/ceil rounding bounds, `mem_add`, `mem_neg`, `mem_sub`, `mul_sound`, `divN_sound`, `S192_eq_FloquetCore`, vector/matrix/Horner ops, `krawczykOk`, `ivIntersect`, and `meanValueEnclose` (trap B2/(b)) | `propext`, `Quot.sound` (`S192_eq_FloquetCore`: none) |
| [`BautinLean/DoubledChart.lean`](BautinLean/DoubledChart.lean) | Exact algebraic core of Lemma S (`research/bautin/capd/schart.cpp`): `T3` doubled arithmetic (`o ± ρa + sb`, `s = ρ²`), `mul_evalPlus`/`mul_evalMinus`, `phase2_evalPlus`/`phase2_evalMinus`, `ρ ↦ −ρ` symmetry, exact 5-variable polynomial-extension soft-wall field (`doubledSoftWallField`, `doubledPhase1`, `doubledPhase2Step`) and zero-transcendental `polyJetStep` | `propext`, `Quot.sound` |
| [`BautinLean/PropositionG.lean`](BautinLean/PropositionG.lean) | Exact kernel-verified proof of **Proposition G(i)** in `ℚ[t]/(t² + 2/13)`: `Aq₀ = iωq₀`, `Aᵀp₀ = −iωp₀`, `det(A) = −1/2`, `det(2iωI−A) ≠ 0`, `⟨q₀, q₀⟩ = 13009/585`, `⟨p₀, q₀⟩ = 44/9 + (182/45)iω`, exact resolvent vectors `u₀, u₁, v₀, v₁`, all 4 exact coefficients `(1957236, −958723, 80652, 721215)` × `78√26/1498181485`, and algebraic sign mechanism **G(iv)** (`l1_zero_gate_pos`, `l1_slope_neg_on_range`, `l1_curv_neg`) | None for 15 roots; `propext, Classical.choice, Quot.sound` for `proposition_G_i` |
| [`BautinLean/GateBounds.lean`](BautinLean/GateBounds.lean) | 16-digit kernel-verified sign-change bracket of the idealized Bautin width `E_B*` (**Proposition G(v)**) in 192-bit fixed-point arithmetic (`E_lo* = 4311060092439296/10¹⁶`, `E_hi* = 4311060092439298/10¹⁶`, width `2×10⁻¹⁶`): `bautin_star_lower_pos`, `bautin_star_upper_neg`, `bautin_star_in_box_N` | **None** (0 axioms) |
| [`BautinLean/PropositionGii.lean`](BautinLean/PropositionGii.lean) | Fixed-point checks at `E_y = 23/50` (`v = 800/23`): `expPosIv(800/23).lo > 1.27613×10¹⁵`, `sech2MaxIv.hi < 3.14×10⁻¹⁵`, `T1MaxIv.hi < 6.82×10⁻¹⁵`, `T2MaxIv.hi < 2.97×10⁻¹⁴`, `T3MaxIv.hi < 1.29×10⁻¹³`, and **G2** check `g2ValueIv.lo > 1.000385 > 1` at `u = 6/5` | **None** (0 axioms) |
| [`BautinLean/PilotCell.lean`](BautinLean/PilotCell.lean) | Bookkeeping checks on verbatim `box_BA/schart_ledger.json` rationals for the recommended INC pilot leaf (`E_z ∈ [10779/25000, 43117/100000]`, `s ∈ [43/62500, 7/10000]`): `pilot_krawczyk_strict`, `pilot_krawczyk_centre_strict`, `pilot_Kp_margin` (`< 5.2%`), `pilot_KsE_and_above_hopf`, `pilot_period_bracket` (`(16.029, 16.030)`) | **None** (0 axioms) |
| [`BautinLean/FlowUpgrade.lean`](BautinLean/FlowUpgrade.lean) | Abstract zero-Mathlib closure lemmas for the 3 statement gaps in `FloquetConcreteLedger.verified_floquet_return`: minimal positive return period (`minimal_period_of_collar_and_interior`, `minimal_period_of_sign_split`), fallback-independent first-return uniqueness (`first_return_unique_independent_of_fallback`, `section_map_unique_on_domain`), and geometric `10^k` orbital contraction / Lyapunov stability / convergence | `propext`, `Quot.sound` (+ `Classical.choice` for convergence) |
| [`BautinLean/Axioms.lean`](BautinLean/Axioms.lean) | `#print axioms` audit for every exported theorem root (66 roots) | — |

## Scope Boundaries

- `GateBounds.lean` and `PropositionGii.lean` check fixed-point evaluations via `expPosI` (48-term Taylor series + argument reduction, mirroring `FloquetCore.lean`). Extending `PropositionGii` to "for all `E_y ∈ (0, 23/50]`" additionally requires (i) a real-analysis bridge tying `expPosIv` to `Real.exp`, (ii) monotonicity of `sech²(8/E)·E⁻ᵏ` on `(0, 23/50]` (`k = 0,1,2,3`), and (iii) Lipschitz sensitivity bounds `∂cᵢ/∂d`.
- `PilotCell.lean` checks copied ledger inequalities only (bookkeeping, not yet a flow-map Krawczyk proof). `pilot_integrator.py` / `pilot_lohner.py` validate the fixed-step Mode-1 Rect2 doubleton integrator in pure-Python 192-bit intervals matching `PolyInterval.lean`; porting those fixed steps into Lean `polyJetStep` is the next step.
- `FlowUpgrade.lean` proves the 3 upgrade theorems abstractly; instantiating them onto `FloquetConcreteLedger.verified_floquet_return` requires the local `.olean` files and a Mathlib bridge.

## Reproduce

```bash
cd research/bautin-lean
lake build
python3 audit_axioms.py
```

## Google Drive Archive Inventory (GCE `7bb6f13` Floquet Closure)

Checked read-only against `Full57.py` (Drive ID `1w_9xqC2O554xkrDseaXPCe5enxdy7IhK`)
and `research/floquet-consolidated/assurance/evidence/preserved/evidence-index.json`
(verified SHA-256 `c666f9754a85543e75c8d7131c915035d4223f6f21292acabf93ad81d3563daf`).

| Artifact | Location | Size / SHA-256 | Status |
|---|---|---|---|
| `evidence-index.json` | Repo (`research/floquet-consolidated/...`) | `c666f9754a85543e…` | **Present & verified** |
| `Floquet.part00` | Google Drive (`1chqZ20QwDyBx59HMgCkSJalaEgH0tBi_`) | 848,208,596 B / `d10241e6…` | Present in Drive (Dec 20) |
| `Floquet.part01` | Google Drive (`1gR779dxjy8VQ0AK4JU0oZTnvHS7pVXiE`) | 848,614,561 B / `66e87024…` | Present in Drive (Dec 20) |
| `Floquet.part02` | Google Drive (`1chvIY2N4hEy5fHaJJ-RqO7rtKlIARqG4`) | 845,157,448 B / `735b2310…` | Present in Drive (Dec 20) |
| `Floquet.part03` | Google Drive (`1WgFWyqjnXIBVUxR0XLmvzNNziJp7NcUj`) | 845,472,976 B / `1e705a13…` | Present in Drive (Dec 20) |
| `Floquet.part04` | Google Drive (`19PUqyLonCfJj2IkM_B2iSM6dbIQYgnkG`) | 842,443,628 B / `c48a1580…` | Present in Drive (Dec 20) |
| `Floquet.part05` | Google Drive (`14aTxFus5Gx0A7qA7J6enb8_r6g9hMeR8`) | 48,203,805 B / `ce196608…` | Present in Drive (Dec 20) |
| `Full57.py` | Google Drive (`1w_9xqC2O554xkrDseaXPCe5enxdy7IhK`) | 8.1 KB | Present in Drive |
| `calibration-7bb6f13/objects.zip` (1,245 prior `.olean`s) | Local machine (not found in Drive) | `a2d831f70a3afc87…` | **Needed from laptop** |
| `leanexport` / `nanoda_bin 0.4.19` (`aarch64`) | GCE replay host (`≥36 GiB RAM`, `≥55 GiB disk`) | `51fbcd9a…` / `c240b74c…` | **Needed for full replay** |

Exact byte sizes of `Floquet.part00..part05` in Drive match `Full57.py`'s `PARTS` table.
No large Drive archives were copied into Git.
