# Audit of the NEON-01 continuation prover (Attack A)

Source: `src_continuation/cont_prover.cpp`, verbatim from the archive. Its SHA-256 is checked by `audit_neon01.py` against [archive_SHA256SUMS.txt](archive_SHA256SUMS.txt). It shares `iv.hpp` and `ode_iv.hpp` with the exclusion prover; they are byte-identical to `src/`.

## 1. What is proved

The y-coordinate on the section ray R is the branch parameter. For each segment Y = [y_lo, y_hi] the unknowns are q = (z, T, e), and the equation is

  G(y, q) = Φ_T(1/2, y, z; e) − (1/2, y, z) = 0 ∈ ℝ³.

This is three equations in three unknowns. The fold in e is regular in this parametrisation: ∂G/∂q = B = [∂_zΦ − e_z, f(Φ), ∂_eΦ] is invertible along the whole branch, with det B ≥ 5.11e-5 > 0 on every segment. The fold in e (y ≈ 7.96544, segment 3068) is a strict local **minimum** of e(y), by the [separate fold calculation](../../fold.md) and [exact identification](../../bridge.md). The continuation alone does not establish its curvature.

Per segment, the parametric Krawczyk operator is

  K = q_pred(y) − C·G(y_mid, q0) − C·(∂_yG(box) + ∂_qG(box)·v0)·(y − y_mid) + (I − C·∂_qG(box))·(Q − q_pred(y)),

with q_pred(y) = q0 + v0(y − y_mid) and Q = q_pred(y) + [−ρ, ρ]. The partial derivatives are enclosed by the variational equations over the whole box (U_end, f at the end point, and the e-sensitivity `we_end`). If K ⊂ int Q in the scaled sup-norm (max K/ρ = 0.843 < 0.98), then for every y ∈ Y there is exactly one zero of G(y, ·) in the uniqueness tube q_pred(y) + [−ρ, ρ]. The zero depends continuously on y (implicit function theorem, since B is invertible).

Adjacent segments pass the overlap test: the Krawczyk image at the common endpoint of one segment lies in the uniqueness box of the other. By uniqueness the two zeros coincide there, so the union of the segments is a single continuous curve y ↦ (z(y), T(y), e(y)) of periodic orbits over [7.953731536865234, 7.982534408569336].

## 2. Review

| item | finding |
|---|---|
| equations, parameters | identical to the exclusion prover; E = 43/100 outward-rounded; e is an unknown |
| derivative of G in T | f(Φ_T) evaluated on the box end enclosure: correct |
| derivative in y | the y-column of U_end minus the unit vector in the y-row: correct |
| Krawczyk form | mean-value form in (y, q) jointly about (y_mid, q0): valid, because U, f and ∂_e are enclosed over the box Y × Q |
| primitivity | upward crossings of x = 1/2 may occur only in one cluster at the start and one at the end of the 256 steps, and there must be at least one downward crossing. A k-fold cover (k ≥ 2) would cross upward near step 256/k ≤ 128, so it is rejected. This is sound provided every step whose enclosure admits a crossing is flagged, which `flow_validated` does. |
| overlap | either end_K(i−1) ⊂ start_Box(i) or start_K(i) ⊂ end_Box(i−1): sufficient for branch identity |
| grid | exact dyadic endpoints k·2⁻¹⁸ and k·2⁻¹⁹; contiguity is re-checked exactly by `check_continuation.py` |
| **D3** | the Floquet multiplier `mu_mid` encloses √disc with one Newton step around a floating-point square root. If that check fails it falls back to `ball(s_approx, 1e-8)` **without verification**. Only the stability labels are affected, not existence, uniqueness or branch identity. At e* the stability of C_a and C_s is certified independently in this repository (Theorem A and `references.py`), so nothing used below depends on `mu_mid`. |

No defect affecting existence, uniqueness or branch connectivity was found.

## 3. Identification with the certified cycles at e* = 5292434/10⁶

`check_continuation.py` uses exact rational arithmetic on the binary64 ledger values. It checks that the certified Krawczyk enclosures of C_a and C_s, together with the exact gain e*, lie strictly inside the uniqueness tube of every segment that meets their y-hull:

```
attracting: inside the uniqueness boxes of segments [0];     max |q - q_pred|/rho = 0.00375, 0.000936, 2.98e-06
saddle:     inside the uniqueness boxes of segments [11360]; max |q - q_pred|/rho = 0.00598, 0.00101, 3.49e-06
```

So at y = y_a the triple (z_a, T_a, e*) solves G = 0 inside the tube, and by uniqueness it is the branch point. The same holds for C_s at y = y_s. **C_a and C_s are the two ends of one continuous branch of periodic orbits through the fold.** The argument uses only the existence and uniqueness parts of the certificate.

## 4. Replay

`replay_continuation.sh` compiles the archived source with g++ 13.3.0 (the archive used 12.2.0), using `-std=c++17 -O2 -frounding-math -fno-fast-math -ffp-contract=off -fopenmp`, and recomputes every segment:

| run | segments | overlap failures | wall | CPU | peak RSS | result |
|---|---|---|---|---|---|---|
| replay (4 threads) | 11361 | 0 | 122.0 s | 464.8 s | 13.6 MB | CONTINUATION_PASS, exit 0 |
| archive record (2 CPUs) | 11361 | 0 | 283 s | – | – | CONTINUATION_PASS |

The replayed segment list is **identical** to the archived one: its canonical SHA-256 `7e358370…b815` matches [continuation_ledger_digest.json](continuation_ledger_digest.json). `check_continuation.py` accepts it, and `negative_continuation.py` rejects all 11 corruptions:
* gap;
* overlap flag;
* primitivity flag;
* Krawczyk radius;
* contraction;
* det B;
* shifted interior tube;
* ε;
* gain at the C_a end;
* tube at the C_s end;
* truncation before C_s.

Logs: [logs/replay_continuation_session.log](logs/replay_continuation_session.log), [logs/check_continuation_archive.log](logs/check_continuation_archive.log), [logs/negative_continuation.log](logs/negative_continuation.log). The 7.3 MB ledger is not committed: CI regenerates it in the `neon01-replay` job.

**Status.** COMPUTER-ASSISTED CERTIFIED (with D3 excluded from scope): a continuous branch of periodic orbits joins C_a (e = e*) to C_s (e = e*) through the fold in e, parametrised by the crossing height y ∈ [7.953731536865234, 7.982534408569336].
