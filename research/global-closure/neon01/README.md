# Audit and replay of the NEON-01 archive

**Input.** The research owner supplied `PHYSICS_NEON_01_GLOBAL_DYNAMICS_ATTACK.zip`, an independent investigation of PR #5 head `d6d672f`. SHA-256 `24bf577fb7c88d889c2c6ad84359b515e75d101e2da7ee04f6cc7a6b76ae5d23` was verified on receipt. The archive manifest is kept as [archive_SHA256SUMS.txt](archive_SHA256SUMS.txt).

**Archived here.**
* `src/`: the global-exclusion sources `iv.hpp`, `ode_iv.hpp` and `kamke_excl_prover.cpp`, verbatim. Their hashes are checked against the manifest.
* The archive's exclusion ledger (`kamke_exclusion_ledger.archive.json.gz`).
* Its run log (`logs/archive_attack_b_kamke_mvt_excl.log`).
* The continuation prover's audit results (§3).

The 7.3 MB continuation ledger and the figures are not copied; their hashes are in the manifest.

## 1. Exclusion prover: hostile review

Each check below was done by reading the code. The checks marked *(exact audit)* are also re-executed by [audit_neon01.py](audit_neon01.py).

| item | finding |
|---|---|
| equations | `field` and `jacobian` are identical to the system in [EXTERIOR.md](../EXTERIOR.md); the jets of tanh(y/E) and tanh(z/E) use a' = (1-a²)/E·y' and b' = (1-b²)/E·z' correctly |
| parameters | E = `Iv(43)/Iv(100)`, e = `Iv(5292434)/Iv(1000000)`, both outward-rounded; ledger header `5292434/1000000`, `43/100` *(exact audit)* |
| rounding | persistent `FE_UPWARD`; lower bounds carried as `-lo`; operands `volatile`; flags `-frounding-math -fno-fast-math -ffp-contract=off`; runtime self-test of the rounding mode |
| exp / tanh | range reduction x/2^k, Taylor degree 16, Lagrange remainder ≤ 1.5e-30 (budget 1e-28), squaring; tanh = 1 - 2/(1+e^{2x}) with odd symmetry and a cap for x > 25. No libm rounding is assumed. The double literals `1e-15` and `1e-28` are only upper-bound slack. |
| a-priori tube | Picard condition h·|f(tube)| < rad on a symmetric tube: valid for both time directions |
| remainders | Taylor remainder from tube jets; variational remainder from I + [-1,1] under e^{‖J‖h} < 2 (Gronwall) |
| transport | Lohner parallelepiped form c + P(W·Q·B + dx) with interval step matrix: valid enclosure |
| fence | implements Lemma F of [EXTERIOR.md](../EXTERIOR.md): point orbit in D validated, exit tested on the enclosure at step boundaries. Thresholds 0.122 < x_l, 8.97 > y_u, 27.47 > z_u, 0.965 > x_u, 1.84 < y_l, 0.139 < z_l hold for K and K' *(exact audit)* |
| direct test | crossing phases are checked on every step; the returned y-hull must be disjoint from the strip *(exact audit of the recorded hull)* |
| MVT test | the centre trajectory lies in the box enclosure, so the tube remainder is valid; landing window τ: Picard tube, unique upward crossing; DΦ_τ ∈ I + τJ(tube) + ½(‖J‖τ)²e^{‖J‖τ}; projection with F over the landing tube; functional φ = (P_y - y) + α(P_z - z), α any double |
| **D1** | `if (k < M_steps - 2)` skips the crossing-sign checks on the last two steps. A first upward crossing followed by a downward one inside that window, but before the landing window, would go unnoticed, and the certificate would then concern a later return. **Repaired** by [check_every_step.patch](check_every_step.patch). |
| **D2** | zone endpoints are formed in binary64 (`ya + (yb-ya)*i/n`). The exact-rational audit finds contiguous leaves whose union is exactly [7, 7.951] ∪ [7.962, 7.974] ∪ [7.989, 7.993] (binary64 values of these literals) *(exact audit)* |
| coverage semantics | z ∈ (1, 27.47] is covered by the two fences plus the ribbon; z > 27.47 lies outside K; z ≤ 1 is not on R (F2) |

No other defect was found. The exclusion is a fixed-point exclusion for the first return. On the ribbons it is not an attractor exclusion.

## 2. Exclusion prover: complete replay

`replay.sh` compiles the archived source and the patched source with g++ (13.3.0 here; the archive used 12.2.0). It runs both completely on all 5100 base intervals and audits and compares the ledgers.

| build | leaves | failures | wall | max RSS | result |
|---|---|---|---|---|---|
| archived source | 6229 | 0 | 89.3 s (3 threads) | 13.9 MB | KAMKE_MVT_GLOBAL_EXCLUSION_ALL_PASS, exit 0 |
| patched (D1 repaired) | 6229 | 0 | 86.5 s (3 threads) | 13.6 MB | KAMKE_MVT_GLOBAL_EXCLUSION_ALL_PASS, exit 0 |

Both ledgers are **identical** to the archived ledger in every leaf: endpoints, fence heights, exit faces, certificate intervals and α. So the checks restored by D1 pass on every leaf. `audit_neon01.py` accepts all three ledgers (`NEON01_LEDGER_ACCEPTED`). Logs: [logs/replay_fixed_session.log](logs/replay_fixed_session.log), [logs/replay_orig_session.log](logs/replay_orig_session.log). The workflow `global-closure` repeats the complete replay at every push.

**Status.** COMPUTER-ASSISTED CERTIFIED with the patched source: no periodic orbit meets R at y ∈ [7, 7.951] ∪ [7.962, 7.974] ∪ [7.989, 7.993]. This independently confirms Theorems A, B and D on these intervals, using a different arithmetic, integrator and exclusion functional. It shares with them the competitive structure (F1) and the section reduction (F2).

## 3. Continuation prover (Attack A)

See [CONTINUATION_AUDIT.md](CONTINUATION_AUDIT.md).
