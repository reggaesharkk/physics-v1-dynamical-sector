# Report: quantitative three-parameter bifurcation classification

## 1. Baseline and scope

* Branch `research/three-parameter-bifurcation-classification`, created from
  `8396f6935ff1882d2ef7d2861d5114543492d724`
  (`research/fold-hopf-global-classification`, draft PR #10; CI runs
  50530191114 and 50530235362). Theorem S, Corollary 9.1, Theorem S2,
  Corollary FH, Propositions H and W and all their ledgers are used
  unchanged; nothing under `research/slab`, `research/global-closure` or
  `research/hopf` is modified.
* Not used and not modified: the Floquet closure of the coefficient-20
  configuration (`research/floquet-final-assurance-7bb6f13`, PR #11, accepted
  at `f0db748`), `research/floquet-formal-v47`,
  `research/floquet-formal-recovery-v46`. No statement about the
  coefficient-20 configuration is made or transferred.
* System, for gate widths (E_y, E_z) > 0 and gain e > 0:
  x′ = z(1−x) − x, y′ = H = (x(10−y) − tanh(y/E_y))/2,
  z′ = e·tanh(z/E_z)·H + 1 − z, in the closed nonnegative octant.
  The three parameters are (e, E_y, E_z); all certificates below are
  uniform over boxes in (κ, E_y, E_z), κ = e·tanh(1/E_z).
* Mathematics: [WIDTHS.md](WIDTHS.md). Failed attempts: [FAILED.md](FAILED.md).
  Audit: [AUDIT.md](AUDIT.md). History: [CHRONOLOGY.md](CHRONOLOGY.md).
  Decisions: [ACCEPTANCE.json](ACCEPTANCE.json). Manifest:
  [SHA256SUMS](SHA256SUMS).

## 2. Results

| id | statement | class |
|---|---|---|
| κ-reduction | e·tanh(z/E_z) = κρ(z), ρ(1) = 1; at fixed widths e ↦ κ is an increasing linear bijection | PROVED |
| Lemma H-κ | unique equilibrium for all widths; Hopf surface κ_H(E_y) = 2a_H/TP independent of E_z; sink below, 2-dim unstable manifold above | PROVED |
| Hopf surface over B1, B2, B3, B4 | κ_H ∈ [135/26, 135/26 + 10⁻¹³]; e_H, ∂e_H/∂E_z, \|∂κ_H/∂E_y\| ≤ 2.76·10⁻¹² enclosed | COMPUTER-ASSISTED CERTIFIED |
| Lemma K-mono-W | one absorbing box for every κ ∈ (0, K_TOP] and every width in the box | PROVED (certified signs) |
| Lemma U | joined chart run with labels CONCAVE0 CONCAVE* DEC* CONVEX+ INC+ ⇒ unimodal gain, one nondegenerate fold | PROVED |
| **Theorem W1** | over B1 × [K_LO, K_TOP]: 0 / 1 / 2 / 1 cycles below / at / between / at-and-above fold and Hopf surfaces; stability; one branch; fold surface C¹ in E_z with explicit bounds; strictly positive separation | COMPUTER-ASSISTED CERTIFIED |
| Fold-surface E_y sensitivity | κ_F(E_y, 43/100) ∈ [5.1922904259974, 5.1922904281063] for all E_y ∈ [2/5, 23/50] (oscillation ≤ 2.11·10⁻⁹); contains f·tanh(100/43) of Theorem S | COMPUTER-ASSISTED CERTIFIED |
| LEAN-W1 | bookkeeping of the B1 ledgers | KERNEL-VERIFIED (exact propositions only) |
| **Theorem W2** | the same classification over B2 = [2/5, 23/50] × [4299/10⁴, 4301/10⁴] (ten times wider in E_z, contains B1) and κ ∈ [5.192286, 5.1923104]; κ_H − κ_F ∈ [1.428·10⁻⁵, 2.058·10⁻⁵] | COMPUTER-ASSISTED CERTIFIED (§6) |
| LEAN-W2 | bookkeeping of the B2 ledgers | KERNEL-VERIFIED (exact propositions only) |
| **Theorem W3** | the same classification over B3 = [2/5, 23/50] × [4301/10⁴, 4303/10⁴] (adjacent to B2, toward the Bautin width) and κ ∈ [5.192292, 5.1923104]; κ_H − κ_F ∈ [9.167·10⁻⁶, 1.434·10⁻⁵] | COMPUTER-ASSISTED CERTIFIED (§6a) |
| LEAN-W3 | bookkeeping of the B3 ledgers | KERNEL-VERIFIED (exact propositions only) |
| **Corollary W-U** | over B2 ∪ B3 = [2/5, 23/50] × [4299/10⁴, 4303/10⁴]: the classification for each width on the slab of its box, one C¹ fold surface across the face E_z = 4301/10⁴, κ_H − κ_F ∈ [9.167·10⁻⁶, 2.058·10⁻⁵], e_H − e_F ∈ [9.344·10⁻⁶, 2.097·10⁻⁵] | COMPUTER-ASSISTED CERTIFIED (§6b) |
| **Theorem W4** | the same classification over B4 = [2/5, 23/50] × [4303/10⁴, 21523/50000] (relative width 0.2 in E_B − E_z) and κ ∈ [5.192296, 5.1923104]; κ_H − κ_F ∈ [5.890·10⁻⁶, 9.209·10⁻⁶] | COMPUTER-ASSISTED CERTIFIED (§6c) |
| LEAN-W4 | bookkeeping of the B4 ledgers | KERNEL-VERIFIED (exact propositions only) |
| **Corollary W-U3** | over B2 ∪ B3 ∪ B4 = [2/5, 23/50] × [4299/10⁴, 21523/50000]: the classification for each width on the slab of its box, one C¹ fold surface across the faces 4301/10⁴ and 4303/10⁴, κ_H − κ_F ∈ [5.890·10⁻⁶, 2.058·10⁻⁵], e_H − e_F ∈ [6.004·10⁻⁶, 2.097·10⁻⁵] | COMPUTER-ASSISTED CERTIFIED (§6d) |
| **Theorem W8** | the same classification over B8 = [2/5, 23/50] × [4297/10⁴, 4299/10⁴] (adjacent to B2, away from the Bautin width) and κ ∈ [5.192277, 5.1923104]; κ_H − κ_F ∈ [2.051·10⁻⁵, 2.794·10⁻⁵] | COMPUTER-ASSISTED CERTIFIED (§6e) |
| LEAN-W8 | bookkeeping of the B8 ledgers | KERNEL-VERIFIED (exact propositions only) |
| **Corollary W-U4** | over B8 ∪ B2 ∪ B3 ∪ B4 = [2/5, 23/50] × [4297/10⁴, 21523/50000]: the classification for each width on the slab of its box, one C¹ fold surface across the faces 4299/10⁴, 4301/10⁴ and 4303/10⁴, κ_H − κ_F ∈ [5.890·10⁻⁶, 2.794·10⁻⁵], e_H − e_F ∈ [6.004·10⁻⁶, 2.848·10⁻⁵] | COMPUTER-ASSISTED CERTIFIED (§6f) |
| **Theorem W9** | the same classification over B9 = [2/5, 23/50] × [859/2000, 4297/10⁴] (adjacent to B8) and κ ∈ [5.192268, 5.1923104]; κ_H − κ_F ∈ [2.787·10⁻⁵, 3.643·10⁻⁵] | COMPUTER-ASSISTED CERTIFIED (§6g) |
| LEAN-W9 | bookkeeping of the B9 ledgers | KERNEL-VERIFIED (exact propositions only) |
| **Corollary W-U5** | over B9 ∪ B8 ∪ B2 ∪ B3 ∪ B4 = [2/5, 23/50] × [859/2000, 21523/50000]: the classification for each width on the slab of its box, one C¹ fold surface across four faces, κ_H − κ_F ∈ [5.890·10⁻⁶, 3.643·10⁻⁵], e_H − e_F ∈ [6.004·10⁻⁶, 3.713·10⁻⁵] | COMPUTER-ASSISTED CERTIFIED (§6h) |
| **Theorem W10** | the same classification over B10 = [2/5, 23/50] × [4293/10⁴, 859/2000] (adjacent to B9; chart to δ ≤ 0.0791) and κ ∈ [5.192258, 5.1923104]; κ_H − κ_F ∈ [3.636·10⁻⁵, 4.604·10⁻⁵] | COMPUTER-ASSISTED CERTIFIED (§6i) |
| LEAN-W10 | bookkeeping of the B10 ledgers | KERNEL-VERIFIED (exact propositions only) |
| **Corollary W-U6** | over B10 ∪ B9 ∪ B8 ∪ B2 ∪ B3 ∪ B4 = [2/5, 23/50] × [4293/10⁴, 21523/50000]: the classification for each width on the slab of its box, one C¹ fold surface across five faces, κ_H − κ_F ∈ [5.890·10⁻⁶, 4.604·10⁻⁵], e_H − e_F ∈ [6.004·10⁻⁶, 4.692·10⁻⁵] | COMPUTER-ASSISTED CERTIFIED (§6j) |
| **Theorem W11** | the same classification over B11 = [2/5, 23/50] × [4291/10⁴, 4293/10⁴] (adjacent to B10; chart to δ ≤ 0.1101) and κ ∈ [5.192247, 5.1923104]; κ_H − κ_F ∈ [4.597·10⁻⁵, 5.677·10⁻⁵] | COMPUTER-ASSISTED CERTIFIED (§6k) |
| LEAN-W11 | bookkeeping of the B11 ledgers | KERNEL-VERIFIED (exact propositions only) |
| **Corollary W-U7** | over B11 ∪ B10 ∪ B9 ∪ B8 ∪ B2 ∪ B3 ∪ B4 = [2/5, 23/50] × [4291/10⁴, 21523/50000]: the classification for each width on the slab of its box, one C¹ fold surface across six faces, κ_H − κ_F ∈ [5.890·10⁻⁶, 5.677·10⁻⁵], e_H − e_F ∈ [6.004·10⁻⁶, 5.786·10⁻⁵] | COMPUTER-ASSISTED CERTIFIED (§6l) |
| **Theorem W12** | the same classification over B12 = [2/5, 23/50] × [429/1000, 4291/10⁴] (lower end of W; chart to δ ≤ 0.1101) and κ ∈ [5.192241, 5.1923104]; κ_H − κ_F ∈ [5.670·10⁻⁵, 6.253·10⁻⁵] | COMPUTER-ASSISTED CERTIFIED (§6m) |
| LEAN-W12 | bookkeeping of the B12 ledgers | KERNEL-VERIFIED (exact propositions only) |
| **Corollary W-U8** | over B12 ∪ B11 ∪ B10 ∪ B9 ∪ B8 ∪ B2 ∪ B3 ∪ B4 = [2/5, 23/50] × [429/1000, 21523/50000] (73 % of the E_z range of W, from its lower end): the classification for each width on the slab of its box, one C¹ fold surface across seven faces, κ_H − κ_F ∈ [5.890·10⁻⁶, 6.253·10⁻⁵], e_H − e_F ∈ [6.004·10⁻⁶, 6.372·10⁻⁵] | COMPUTER-ASSISTED CERTIFIED (§6n) |
| **Theorem W13** | the same classification over B13 = [2/5, 23/50] × [21523/50000, 21529/50000] (above B4, relative width 0.19 toward the Bautin width) and κ ∈ [5.1923, 5.1923104]; κ_H − κ_F ∈ [3.907·10⁻⁶, 5.919·10⁻⁶] | COMPUTER-ASSISTED CERTIFIED (§6o) |
| LEAN-W13 | bookkeeping of the B13 ledgers | KERNEL-VERIFIED (exact propositions only) |
| **Corollary W-U9** | over B12 ∪ B11 ∪ B10 ∪ B9 ∪ B8 ∪ B2 ∪ B3 ∪ B4 ∪ B13 = [2/5, 23/50] × [429/1000, 21529/50000] (79 % of the E_z range of W, from its lower end): the classification for each width on the slab of its box, one C¹ fold surface across eight faces, κ_H − κ_F ∈ [3.907·10⁻⁶, 6.253·10⁻⁵], e_H − e_F ∈ [3.983·10⁻⁶, 6.372·10⁻⁵] | COMPUTER-ASSISTED CERTIFIED (§6p) |
| **Theorem W14** | the same classification over B14 = [2/5, 23/50] × [21529/50000, 10767/25000] (above B13, relative width 0.19 toward the Bautin width) and κ ∈ [5.192302, 5.1923104]; κ_H − κ_F ∈ [2.563·10⁻⁶, 3.922·10⁻⁶] | COMPUTER-ASSISTED CERTIFIED (§6q) |
| LEAN-W14 | bookkeeping of the B14 ledgers | KERNEL-VERIFIED (exact propositions only) |
| **Corollary W-U10** | over B12 ∪ B11 ∪ B10 ∪ B9 ∪ B8 ∪ B2 ∪ B3 ∪ B4 ∪ B13 ∪ B14 = [2/5, 23/50] × [429/1000, 10767/25000] (84 % of the E_z range of W, from its lower end): the classification for each width on the slab of its box, one C¹ fold surface across nine faces, κ_H − κ_F ∈ [2.563·10⁻⁶, 6.253·10⁻⁵], e_H − e_F ∈ [2.613·10⁻⁶, 6.372·10⁻⁵] | COMPUTER-ASSISTED CERTIFIED (§6r) |
| **Theorem W15** | the same classification over B15 = [2/5, 23/50] × [10767/25000, 10769/25000] (above B14, relative width 0.19 toward the Bautin width) and κ ∈ [5.1923034, 5.1923104]; κ_H − κ_F ∈ [1.691·10⁻⁶, 2.574·10⁻⁶] | COMPUTER-ASSISTED CERTIFIED (§6s) |
| LEAN-W15 | bookkeeping of the B15 ledgers | KERNEL-VERIFIED (exact propositions only) |
| **Corollary W-U11** | over B12 ∪ B11 ∪ B10 ∪ B9 ∪ B8 ∪ B2 ∪ B3 ∪ B4 ∪ B13 ∪ B14 ∪ B15 = [2/5, 23/50] × [429/1000, 10769/25000] (88 % of the E_z range of W, from its lower end): the classification for each width on the slab of its box, one C¹ fold surface across ten faces, κ_H − κ_F ∈ [1.691·10⁻⁶, 6.253·10⁻⁵], e_H − e_F ∈ [1.724·10⁻⁶, 6.372·10⁻⁵] | COMPUTER-ASSISTED CERTIFIED (§6t) |
| **Theorem W16** | the same classification over B16 = [2/5, 23/50] × [10769/25000, 21541/50000] (above B15, relative width 0.17 toward the Bautin width) and κ ∈ [5.1923042, 5.1923104]; κ_H − κ_F ∈ [1.155·10⁻⁶, 1.699·10⁻⁶] | COMPUTER-ASSISTED CERTIFIED (§6u) |
| LEAN-W16 | bookkeeping of the B16 ledgers | KERNEL-VERIFIED (exact propositions only) |
| **Corollary W-U12** | over B12 ∪ … ∪ B15 ∪ B16 = [2/5, 23/50] × [429/1000, 21541/50000] (91 % of the E_z range of W, from its lower end): the classification for each width on the slab of its box, one C¹ fold surface across eleven faces, κ_H − κ_F ∈ [1.155·10⁻⁶, 6.253·10⁻⁵], e_H − e_F ∈ [1.178·10⁻⁶, 6.372·10⁻⁵] | COMPUTER-ASSISTED CERTIFIED (§6v) |
| **Theorem W17** | the same classification over B17 = [2/5, 23/50] × [21541/50000, 43087/100000] (above B16, relative width 0.17 toward the Bautin width) and κ ∈ [5.1923047, 5.1923104]; κ_H − κ_F ∈ [7.869·10⁻⁷, 1.161·10⁻⁶] | COMPUTER-ASSISTED CERTIFIED (§6w) |
| LEAN-W17 | bookkeeping of the B17 ledgers | KERNEL-VERIFIED (exact propositions only) |
| **Corollary W-U13** | over B12 ∪ … ∪ B16 ∪ B17 = [2/5, 23/50] × [429/1000, 43087/100000] (93 % of the E_z range of W, from its lower end): the classification for each width on the slab of its box, one C¹ fold surface across twelve faces, κ_H − κ_F ∈ [7.869·10⁻⁷, 6.253·10⁻⁵], e_H − e_F ∈ [8.022·10⁻⁷, 6.372·10⁻⁵] | COMPUTER-ASSISTED CERTIFIED (§6x) |
| **Theorem W18** | the same classification over B18 = [2/5, 23/50] × [43087/100000, 43091/100000] (above B17, relative width 0.17 toward the Bautin width) and κ ∈ [5.1923051, 5.1923104]; κ_H − κ_F ∈ [5.428·10⁻⁷, 7.903·10⁻⁷] | COMPUTER-ASSISTED CERTIFIED (§6y) |
| LEAN-W18 | bookkeeping of the B18 ledgers | KERNEL-VERIFIED (exact propositions only) |
| **Corollary W-U14** | over B12 ∪ … ∪ B17 ∪ B18 = [2/5, 23/50] × [429/1000, 43091/100000] (95 % of the E_z range of W, from its lower end): the classification for each width on the slab of its box, one C¹ fold surface across thirteen faces, κ_H − κ_F ∈ [5.428·10⁻⁷, 6.253·10⁻⁵], e_H − e_F ∈ [5.533·10⁻⁷, 6.372·10⁻⁵] | COMPUTER-ASSISTED CERTIFIED (§6z) |
| **Theorem W19** | the same classification over B19 = [2/5, 23/50] × [43091/100000, 21547/50000] (above B18, relative width 0.15 toward the Bautin width) and κ ∈ [5.1923053, 5.1923104]; κ_H − κ_F ∈ [3.894·10⁻⁷, 5.442·10⁻⁷] | COMPUTER-ASSISTED CERTIFIED (§6za) |
| LEAN-W19 | bookkeeping of the B19 ledgers | KERNEL-VERIFIED (exact propositions only) |
| **Corollary W-U15** | over B12 ∪ … ∪ B18 ∪ B19 = [2/5, 23/50] × [429/1000, 21547/50000] (97 % of the E_z range of W, from its lower end): the classification for each width on the slab of its box, one C¹ fold surface across fourteen faces, κ_H − κ_F ∈ [3.894·10⁻⁷, 6.253·10⁻⁵], e_H − e_F ∈ [3.970·10⁻⁷, 6.372·10⁻⁵] | COMPUTER-ASSISTED CERTIFIED (§6zb) |
| **Theorem W20** | the same classification over B20 = [2/5, 23/50] × [21547/50000, 43097/100000] (above B19, relative width 0.18 toward the Bautin width) and κ ∈ [5.1923055, 5.1923104]; κ_H − κ_F ∈ [2.614·10⁻⁷, 3.907·10⁻⁷] | COMPUTER-ASSISTED CERTIFIED (§6zc) |
| LEAN-W20 | bookkeeping of the B20 ledgers | KERNEL-VERIFIED (exact propositions only) |
| **Corollary W-U16** | over B12 ∪ … ∪ B19 ∪ B20 = [2/5, 23/50] × [429/1000, 43097/100000] (98 % of the E_z range of W, from its lower end): the classification for each width on the slab of its box, one C¹ fold surface across fifteen faces, κ_H − κ_F ∈ [2.614·10⁻⁷, 6.253·10⁻⁵], e_H − e_F ∈ [2.665·10⁻⁷, 6.372·10⁻⁵] | COMPUTER-ASSISTED CERTIFIED (§6zd) |
| **Theorem W21** | the same classification over B21 = [2/5, 23/50] × [43097/100000, 43099/100000] (above B20, relative width 0.15 toward the Bautin width) and κ ∈ [5.1923056, 5.1923104]; κ_H − κ_F ∈ [1.902·10⁻⁷, 2.623·10⁻⁷] | COMPUTER-ASSISTED CERTIFIED (§6ze) |
| LEAN-W21 | bookkeeping of the B21 ledgers | KERNEL-VERIFIED (exact propositions only) |
| **Corollary W-U17** | over B12 ∪ … ∪ B20 ∪ B21 = [2/5, 23/50] × [429/1000, 43099/100000] (99 % of the E_z range of W, from its lower end): the classification for each width on the slab of its box, one C¹ fold surface across sixteen faces, κ_H − κ_F ∈ [1.902·10⁻⁷, 6.253·10⁻⁵], e_H − e_F ∈ [1.939·10⁻⁷, 6.372·10⁻⁵] | COMPUTER-ASSISTED CERTIFIED (§6zf) |
| **Theorem W22** | the same classification over B22 = [2/5, 23/50] × [43099/100000, 431/1000] (top of W, relative width 0.09 toward the Bautin width; Hopf cell [0, 5·10⁻⁶]) and κ ∈ [5.1923057, 5.1923104]; κ_H − κ_F ∈ [1.587·10⁻⁷, 1.906·10⁻⁷] | COMPUTER-ASSISTED CERTIFIED (§6zg) |
| LEAN-W22 | bookkeeping of the B22 ledgers | KERNEL-VERIFIED (exact propositions only) |
| **Corollary W-U18** | over B12 ∪ … ∪ B21 ∪ B22 = [2/5, 23/50] × [429/1000, 431/1000] = W, the whole Proposition W box: the classification for each width on the slab of its box, bistability (fold strictly below Hopf) at every width of W, one C¹ fold surface across seventeen faces, κ_F ∈ [5.192245168379, 5.192307533511], κ_H − κ_F ∈ [1.587·10⁻⁷, 6.253·10⁻⁵], e_H − e_F ∈ [1.618·10⁻⁷, 6.372·10⁻⁵] | COMPUTER-ASSISTED CERTIFIED (§6zh) |
| Proposition W-ext | on [2/5, 23/50] × [431/1000, 43106/100000] (above W): e_H ∈ [5.29353923026889, 5.29360530199574], third eigenvalue ≤ −3.25, Re λ′ ≥ 0.0743678930736944, l1 ≥ 1.19830578796609·10⁻⁴ > 0, l2 ≤ −1.00069866701961: nondegenerate subcritical Hopf points | COMPUTER-ASSISTED CERTIFIED (WIDTHS.md §7zk) |
| **Theorem W23** | the same classification over B23 = [2/5, 23/50] × [431/1000, 86203/200000] (first box above W, relative width 0.14 toward the Bautin width) and κ ∈ [5.1923058, 5.1923104]; κ_H − κ_F ∈ [1.170·10⁻⁷, 1.594·10⁻⁷] | COMPUTER-ASSISTED CERTIFIED (§6zi) |
| LEAN-W23 | bookkeeping of the B23 ledgers | KERNEL-VERIFIED (exact propositions only) |
| **Corollary W-U19** | over W ∪ B23 = [2/5, 23/50] × [429/1000, 86203/200000]: the classification for each width on the slab of its box, one C¹ fold surface across eighteen faces, κ_H − κ_F ∈ [1.170·10⁻⁷, 6.253·10⁻⁵], e_H − e_F ∈ [1.193·10⁻⁷, 6.372·10⁻⁵] | COMPUTER-ASSISTED CERTIFIED (§6zj) |
| **Theorem W24** | the same classification over B24 = [2/5, 23/50] × [86203/200000, 107757/250000] (relative width 0.14; initial chart grid refined near the fold, `FAILED.md` W24) and κ ∈ [5.1923058, 5.1923104]; κ_H − κ_F ∈ [8.601·10⁻⁸, 1.174·10⁻⁷] | COMPUTER-ASSISTED CERTIFIED (§6zk) |
| LEAN-W24 | bookkeeping of the B24 ledgers | KERNEL-VERIFIED (exact propositions only) |
| **Corollary W-U20** | over W ∪ B23 ∪ B24 = [2/5, 23/50] × [429/1000, 107757/250000]: one C¹ fold surface across nineteen faces, κ_H − κ_F ∈ [8.601·10⁻⁸, 6.253·10⁻⁵], e_H − e_F ∈ [8.768·10⁻⁸, 6.372·10⁻⁵] | COMPUTER-ASSISTED CERTIFIED (§6zl) |
| **Theorem W25** | the same classification over B25 = [2/5, 23/50] × [107757/250000, 431041/1000000] (relative width 0.17) and κ ∈ [5.1923059, 5.1923104]; κ_H − κ_F ∈ [5.973·10⁻⁸, 8.621·10⁻⁸] | COMPUTER-ASSISTED CERTIFIED (§6zm) |
| LEAN-W25 | bookkeeping of the B25 ledgers | KERNEL-VERIFIED (exact propositions only) |
| **Corollary W-U21** | over W ∪ B23 ∪ B24 ∪ B25 = [2/5, 23/50] × [429/1000, 431041/1000000] (up to E_B − E_z ≈ 6.6·10⁻⁵): the classification for each width on the slab of its box, bistability at every width, one C¹ fold surface across twenty faces, κ_F ∈ [5.192245168379, 5.192307632572], κ_H − κ_F ∈ [5.973·10⁻⁸, 6.253·10⁻⁵], e_H − e_F ∈ [6.090·10⁻⁸, 6.372·10⁻⁵] | COMPUTER-ASSISTED CERTIFIED (§6zn) |
| Box B5 = [2/5, 23/50] × [859/2000, 4299/10⁴] | E_z range 4·10⁻⁴: chart cells below the fold not certified | failed attempt (`FAILED.md` W12, W13) |
| Separation law over the Proposition W box | κ_H − κ_F ≈ 14.09 (E_B − E_z)², δ_F² ≈ 1.12 (E_B − E_z) (fit to the floating-point survey; bistability itself is certified, Corollary W-U18) | NUMERICALLY SUPPORTED |
| Full W box | cycle count over [2/5, 23/50] × [429/1000, 431/1000], each width over the κ-slab of its box | COMPUTER-ASSISTED CERTIFIED (Corollary W-U18) |
| Widths above W | E_z ∈ (431/1000, 431041/1000000]: certified (Corollary W-U21); E_z ∈ (431041/1000000, E_B] up to the Bautin width E_B ≈ 0.4311067 | COMPUTER-ASSISTED CERTIFIED / OPEN |
| Gains outside the slabs | classification for κ outside [K_LO, K_TOP] | OPEN |
| Normal-form remainder bound | rigorous error of the truncated normal-form fold | NOT EXECUTED |

## 3. Theorem W1 (box B1)

B1 = [2/5, 23/50] × [42999/10⁵, 43001/10⁵], κ-slab
[K_LO, K_TOP] = [51922898/10⁷, 51923104/10⁷]. For every width in B1 and
every κ in the slab (exact statement and proof: WIDTHS.md §7):

| κ | nonconstant periodic orbits | equilibrium p |
|---|---|---|
| K_LO ≤ κ < κ_F(E) | none | hyperbolic sink |
| κ = κ_F(E) | one: fold cycle, multipliers {1, μ}, 0 < μ < 1 | hyperbolic sink |
| κ_F(E) < κ < κ_H(E_y) | exactly two: saddle (0 < μ_s < 1 < μ_u) and attracting (multipliers in (0, 1)) | hyperbolic sink |
| κ = κ_H(E_y) | exactly one: attracting | {±iω, −(3+m)}, l1 > 0 |
| κ_H(E_y) < κ ≤ K_TOP | exactly one: attracting | saddle-focus, 2-dim unstable manifold |

Quantitative data (uniform over B1):

| quantity | certified enclosure |
|---|---|
| fold surface κ_F(E_y, E_z) | [5.192290103558, 5.192290739010] |
| Hopf surface κ_H(E_y) | [135/26, 135/26 + 10⁻¹³] |
| separation κ_H − κ_F | [1.69532978896·10⁻⁵, 1.75887494067·10⁻⁵] |
| separation e_H − e_F | [1.72802086100·10⁻⁵, 1.79279890702·10⁻⁵] |
| dκ_F/dE_z | [0.029760948986, 0.032571277034] |
| de_F/dE_z | [1.12372206470, 1.12693439454] |
| de_H/dE_z | [1.09339093975, 1.09373847583] |
| d(e_H − e_F)/dE_z | [−0.0335434547782, −0.0299835888979] |
| \|∂κ_H/∂E_y\| | ≤ 2.75045·10⁻¹² |
| fold scale δ_F | [34/1000, 703/20000] |
| e-slab at width E_z | [K_LO/t(E_z), K_TOP/t(E_z)], t = tanh(1/E_z); lower end ∈ [5.29241279507, 5.29243512457], upper end ∈ [5.29243378336, 5.29245611285] |

Robustness margins of the certificate (all uniform over B1): DEC slope upper
bounds ≤ −1.985·10⁻⁷ (tightest on the cell next to the Hopf cell);
INC slope lower bounds ≥ 8.91·10⁻⁶; h″ ≥ 0.00525 on the fold block;
h″ ∈ [−0.0717, −0.0568] on the Hopf cell [0, 10⁻⁵]; run-end gain
≥ 5.19231080 = K_TOP + 4.0·10⁻⁷; fold value ≥ K_LO + 3.0·10⁻⁷; det B̃ ≥ 0.2624;
Floquet tr DP ≥ 0.6973, det DP ≤ 0.2871; OUTSIDE gains ≥ 5.192312053 > K_TOP.

The certified fold enclosure contains the floating-point fold values at
E_z = 0.42999 and 0.43001 (5.1922901147 and 5.1922907384, `survey/`), and the
point fold of Theorem S, f·tanh(100/43) = 5.19229042795698 (§5).

## 4. Certificates for B1

| ledger | entries | outcome | cost |
|---|---|---|---|
| `box_B1/hopf_surface.json` | Arb, 200 bits | W_HOPF_SURFACE_PASS | < 1 s |
| `box_B1/cone_part{0..3}of4.jsonl` | 4 × 596 pieces | all PASS | 4 × 250 s |
| `box_B1/exterior_ledger.json`, [Y_L, Y_B] | 379 strips (343 + splits) | all EXCLUDED | 0.97 CPU-h (all records) |
| `box_B1/cells_ledger.json`, [Y_B, Y_STAR − 2/100] | 230 leaves | all EXCLUDED at stage 1 | 0.23 CPU-h (leaves), 0.61 CPU-h all records incl. the abandoned band (W7) |
| `box_B1/chart_ledger.json`, δ ∈ [0, D_TOP + 2/100] | 169 leaves | CONCAVE0 1, DEC 86, CONVEX 7, INC 34, OUTSIDE 26, EXCLUDED 15 | 6.4 CPU-h (pass 2); pass 1 (6.5 CPU-h) superseded, W6 |
| `box_B1/joins.json` | 153 joins | all certified in one Krawczyk step | 1198 s wall on 3 workers |
| `box_B1/floquet.json` | 41 chart boxes (CONVEX, INC) | all tr > 0, det < 1 | 12 s wall |
| `box_B1/assembly.json` | exact rational assembly | W_ASSEMBLY_PASS | < 1 s |

Run structure: one run [0, 257/5000] of 127 cells, word
H D⁸⁶ C⁷ I³³; after it one INC cell with gain above the slab, 26 OUTSIDE
cells and 15 EXCLUDED cells (first return misses the ray) up to
D_EXT = D_TOP + 2/100 ≈ 0.07214. Every consecutive pair of unique cells is
joined, so the cycle curve continues as one curve above K_TOP.

## 5. Sensitivity to E_y and cross-check with Theorem S

`ey_fold.py` recomputes 17 run cells around the fold over
EY43 = [2/5, 23/50] × {43/100} (c-ranges from the B1 records), until no B1
record limits the bound (`box_EY43/ey_fold.json`):

    κ_F(E_y, 43/100) ∈ [5.1922904259974, 5.1922904281063]   for every E_y ∈ [2/5, 23/50],

so |κ_F(E_y, 43/100) − κ_F(E_y′, 43/100)| ≤ 2.11·10⁻⁹ (COMPUTER-ASSISTED
CERTIFIED). The enclosure contains f·tanh(100/43) = 5.192290427956977 ±
1.6·10⁻¹⁵, where f = 5.29242459657590115… is the fold gain of Theorem S,
certified by bordered physical cells at E = 43/100 (`../slab`): two
certificates by different methods agree. In the chart the y-width enters only through
CP = sech²(p_y/E_y) ≤ 3.2·10⁻¹⁵ (`AUDIT.md` A8); the floating-point survey
finds κ_F independent of E_y to about 10⁻¹⁴.

## 6. Theorem W2 (box B2)

B2 = [2/5, 23/50] × [4299/10⁴, 4301/10⁴] ⊃ B1, κ-slab
[K_LO, K_TOP] = [2596143/500000, 1622597/312500] = [5.192286, 5.1923104]
⊃ slab of B1. The classification table of §3 holds verbatim for every width
in B2 and every κ in this slab (WIDTHS.md §7a).

| quantity | certified enclosure (uniform over B2) |
|---|---|
| fold surface κ_F(E_y, E_z) | [5.192287120352, 5.192293409695] |
| separation κ_H − κ_F | [1.42826135964·10⁻⁵, 2.05719557075·10⁻⁵] |
| separation e_H − e_F | [1.45577496695·10⁻⁵, 2.09691309367·10⁻⁵] |
| e_F, e_H | [5.29230979080, 5.29253914213], [5.29233075673, 5.29255370056] |
| dκ_F/dE_z | [0.024567031085, 0.038037101595] |
| de_F/dE_z | [1.11686444204, 1.13407190059] |
| de_H/dE_z | [1.09182848408, 1.09530344234] |
| d(e_H − e_F)/dE_z | [−0.0422434165088, −0.0215609997101] |
| fold scale δ_F | [49/1600, 153/4000] |
| e-slab at width E_z | lower end ∈ [5.29230865086, 5.29253159469], upper end ∈ [5.29233351345, 5.29255645727] |

Margins (uniform over B2): DEC slope ≤ −2.84·10⁻⁶; CONCAVE h″ ≤ −0.0129;
INC slope ≥ 7.20·10⁻⁶; h″ ≥ 0.0279 on the fold block (61 cells);
h″ ∈ [−0.0833, −0.0452] on the Hopf cell; run-end gain ≥ K_TOP + 9.6·10⁻⁷;
fold value ≥ K_LO + 1.12·10⁻⁶; det B̃ ≥ 0.2626; tr DP ≥ 0.7138,
det DP ≤ 0.2742; OUTSIDE gains ≥ 5.1923116368 > K_TOP.

| ledger | entries | outcome | cost |
|---|---|---|---|
| `box_B2/hopf_surface.json` | Arb | W_HOPF_SURFACE_PASS | < 1 s |
| `box_B2/cone_part{0..4}of5.jsonl` | 5 × 596 pieces | all PASS | 5 × about 240 s |
| `box_B2/exterior_ledger.json` | 399 strips | all EXCLUDED | 1.41 CPU-h |
| `box_B2/cells_ledger.json`, [Y_B, Y_STAR − 2/100] | 238 leaves | all EXCLUDED | 0.31 CPU-h |
| `box_B2/chart_ledger.json` | 221 leaves | CONCAVE0 1, CONCAVE 16, DEC 70, CONVEX 61, INC 37, OUTSIDE 29, EXCLUDED 7 | 9.93 CPU-h (8950 s wall, 4 workers), plus 0.49 CPU-h for the first pass (W8) |
| `box_B2/joins.json` | 213 joins | all certified in one step | 1623 s wall, 3 workers |
| `box_B2/floquet.json` | 98 chart boxes | all tr > 0, det < 1 | 89 s |
| `box_B2/assembly.json` | exact assembly | W_ASSEMBLY_PASS | < 1 s |

Run: [0, 536411248721/10¹³], 184 cells, word H K¹⁶ D⁷⁰ C⁶¹ I³⁶; then one INC
cell with gains above the slab, 29 OUTSIDE and 7 EXCLUDED cells to D_EXT.
The fold block is nine times longer in δ than for B1 because δ_F moves with
E_z across the box (δ_F² ≈ 1.12 (E_B − E_z) in the survey).

## 6a. Theorem W3 (box B3)

B3 = [2/5, 23/50] × [4301/10⁴, 4303/10⁴], adjacent to B2 on the side of
the Bautin width, κ-slab [K_LO, K_TOP] = [1298073/250000, 1622597/312500]
= [5.192292, 5.1923104]. The classification table of §3 holds verbatim for
every width in B3 and every κ in this slab (WIDTHS.md §7b).

| quantity | certified enclosure (uniform over B3) |
|---|---|
| fold surface κ_F(E_y, E_z) | [5.192293360214, 5.192298524904] |
| separation κ_H − κ_F | [9.16740432105·10⁻⁶, 1.43320937197·10⁻⁵] |
| separation e_H − e_F | [9.34438864443·10⁻⁶, 1.46094027074·10⁻⁵] |
| e_F, e_H | [5.29253485794, 5.29276334500], [5.29254946852, 5.29277269548] |
| dκ_F/dE_z | [0.018938681561, 0.032402529648] |
| de_F/dE_z | [1.11252297953, 1.12972607315] |
| de_H/dE_z | [1.09322169049, 1.09669852817] |
| d(e_H − e_F)/dE_z | [−0.0365043826463, −0.0158244513730] |
| fold scale δ_F | [0.02675 + 5·10⁻¹⁴, 281/8000] |
| e-slab at width E_z | lower end ∈ [5.29253347213, 5.29275669908], upper end ∈ [5.29255222524, 5.29277545219] |

Margins (uniform over B3, `box_B3/margins.json`, run cells only): DEC slope
≤ −1.20·10⁻⁶; CONCAVE h″ ≤ −0.00170; INC slope ≥ 1.24·10⁻⁵; h″ ≥ 0.0103
on the fold block (67 cells); h″ ∈ [−0.0716, −0.0337] on the Hopf cell;
run-end gain ≥ K_TOP + 7.1·10⁻⁷; fold value ≥ K_LO + 1.36·10⁻⁶;
det B̃ ≥ 0.2626; tr DP ≥ 0.6889, det DP ≤ 0.2955; OUTSIDE gains
≥ 5.1923110719 = K_TOP + 6.7·10⁻⁷. (`margins_w.py` computes the same
quantities for B1 and B2 over run cells only; its values are equal to or
sharper than the margins quoted in §3 and §6, which included cells beyond
the run. Several margins quoted in §3 and §6 at `830c4cc` had been rounded
inward in the last digit (e.g. det B̃ ≥ 0.2625 against a certified minimum
0.262498); they are now rounded outward from `margins.json`. The
certificates compare exact values and are unaffected (`AUDIT.md` A10).)

| ledger | entries | outcome | cost |
|---|---|---|---|
| `box_B3/hopf_surface.json` | Arb | W_HOPF_SURFACE_PASS | < 1 s |
| `box_B3/cone_part{0..3}of4.jsonl` | 4 × 596 pieces | all PASS | 4 × about 68 s |
| `box_B3/exterior_ledger.json` | 418 strips (343 at first pass, 60 split once) | all EXCLUDED | 2.96 CPU-h (2839 s wall) |
| `box_B3/cells_ledger.json`, [Y_B, Y_STAR − 2/100] | 251 leaves | all EXCLUDED | 0.49 CPU-h |
| `box_B3/chart_ledger.json` | 229 leaves (216 initial cells; 13 OPEN records halved) | CONCAVE0 1, CONCAVE 18, DEC 63, CONVEX 67, INC 34, OUTSIDE 33, EXCLUDED 13 | 11.75 CPU-h (10677 s wall, 4 workers) |
| `box_B3/joins.json` | 215 joins | all certified in one step | 1444 s wall |
| `box_B3/floquet.json` | 101 chart boxes | all tr > 0, det < 1 | 23 s |
| `box_B3/assembly.json` | exact assembly | W_ASSEMBLY_PASS | < 1 s |

Run: [0, 49/1000], 182 cells, word H K¹⁸ D⁶³ C⁶⁷ I³³; then one INC cell with
gains above the slab, 33 OUTSIDE and 13 EXCLUDED cells to D_EXT. The
configuration differs from B2 only in the E_z range, the slab bottom and the
position of the refined fold block ([270/10⁴, 360/10⁴]; `wconfig.py`,
`wslab.py`, `wchart.py`). A container restart at about 01:17 interrupted the
first exterior run before its first record; the stage was rerun from the
start.

## 6b. Corollary W-U (union B2 ∪ B3)

`wunion.py B2 B3` (exact arithmetic; `union/union_B2_B3.json`,
`union/union_B2_B3.log`): the E_y ranges agree, the E_z ranges meet exactly
in the face 4301/10⁴, the fold enclosures of the two boxes intersect there in
[5.192293360214, 5.192293409695], and over U = [2/5, 23/50] × [4299/10⁴,
4303/10⁴]

| quantity | certified enclosure (uniform over U) |
|---|---|
| fold surface κ_F | [5.192287120352, 5.192298524904] |
| dκ_F/dE_z | [0.018938681561, 0.038037101595] |
| separation κ_H − κ_F | [9.16740432·10⁻⁶, 2.05719557·10⁻⁵] |
| separation e_H − e_F | [9.34438864443·10⁻⁶, 2.09691309367·10⁻⁵] |
| e_F | [5.29230979080, 5.29276334500] |

The classification holds for each width over the slab of its box (no common
slab bottom: WIDTHS.md §7c, `FAILED.md` W11); κ_F is C¹ across the face
(Corollary W-U, item 2). Negative controls `negative_tests_union.py`: 11
corruptions (gap, overlap, different E_y ranges, fold or Hopf surface outside
a slab, fold above Hopf, decreasing fold surface, nonpositive separation in e,
disjoint fold enclosures on the face, lowered slab top, a single box), all
rejected (`union/negative_tests_B2_B3.log`).

## 6c. Theorem W4 (box B4)

B4 = [2/5, 23/50] × [4303/10⁴, 21523/50000], adjacent to B3 toward the
Bautin width (relative width 1.6·10⁻⁴/(E_B − 4303/10⁴) ≈ 0.2), κ-slab
[K_LO, K_TOP] = [649037/125000, 1622597/312500] = [5.192296, 5.1923104].
The classification table of §3 holds verbatim for every width in B4 and
every κ in this slab (WIDTHS.md §7d).

| quantity | certified enclosure (uniform over B4) |
|---|---|
| fold surface κ_F(E_y, E_z) | [5.192298483803, 5.192301801454] |
| separation κ_H − κ_F | [5.89085369602·10⁻⁶, 9.20850433098·10⁻⁶] |
| separation e_H − e_F | [6.00483041781·10⁻⁶, 9.38698827890·10⁻⁶] |
| e_F, e_H | [5.29275949294, 5.29294167464], [5.29276887322, 5.29294767981] |
| dκ_F/dE_z | [0.015391878862, 0.025758750354] |
| de_F/dE_z | [1.11051082973, 1.12386264654] |
| de_H/dE_z | [1.09482308849, 1.09760587291] |
| d(e_H − e_F)/dE_z | [−0.0290395580381, −0.0129049568348] |
| fold scale δ_F | [240159/10⁷, 0.031125 + 10⁻¹³] |
| e-slab at width E_z | lower end ∈ [5.29275695974, 5.29293576633], upper end ∈ [5.29277162994, 5.29295043653] |

Margins (uniform over B4, `box_B4/margins.json`, run cells only): DEC slope
≤ −9.71·10⁻⁷; CONCAVE h″ ≤ −0.00591; INC slope ≥ 8.86·10⁻⁶; h″ ≥ 0.00661
on the fold block (57 cells); h″ ∈ [−0.0582, −0.0262] on the Hopf cell;
run-end gain ≥ K_TOP + 4.02·10⁻⁷; fold value ≥ K_LO + 2.48·10⁻⁶;
det B̃ ≥ 0.26267; tr DP ≥ 0.6618, det DP ≤ 0.3181; OUTSIDE gains
≥ 5.1923105583 = K_TOP + 1.58·10⁻⁷.

| ledger | entries | outcome | cost |
|---|---|---|---|
| `box_B4/hopf_surface.json` | Arb | W_HOPF_SURFACE_PASS | < 1 s |
| `box_B4/cone_part{0..3}of4.jsonl` | 4 × 596 pieces | all PASS | 4 × about 95 s wall |
| `box_B4/exterior_ledger.json` | 435 strips (92 OPEN records halved) | all EXCLUDED | 4.04 CPU-h (5029 s wall) |
| `box_B4/cells_ledger.json`, [Y_B, Y_STAR − 2/100] | 292 leaves (115 OPEN records halved) | all EXCLUDED | 0.72 CPU-h |
| `box_B4/chart_ledger.json` | 228 leaves (210 initial cells; 18 OPEN records halved) | CONCAVE0 1, CONCAVE 17, DEC 59, CONVEX 57, INC 38, OUTSIDE 35, EXCLUDED 21 | 11.58 CPU-h (10481 s wall, 4 workers) |
| `box_B4/joins.json` | 205 joins | all certified in one step | 1761 s wall |
| `box_B4/floquet.json` | 95 chart boxes | all tr > 0, det < 1 | 24 s |
| `box_B4/assembly.json` | exact assembly | W_ASSEMBLY_PASS | < 1 s |

Run: [0, 11/250], 171 cells, word H K¹⁷ D⁵⁹ C⁵⁷ I³⁷; then one INC cell with
gains above the slab, 35 OUTSIDE and 21 EXCLUDED cells to D_EXT. The
configuration differs from B3 in the E_z range, the slab bottom and the
fold block ([240/10⁴, 330/10⁴]). Negative controls: 43 corruptions rejected,
2 soundness probes OK (`box_B4/logs/negative_tests.log`).

## 6d. Corollary W-U3 (union B2 ∪ B3 ∪ B4)

`wunion.py B2 B3 B4` (`union/union_B2_B3_B4.json`): the E_y ranges agree,
consecutive E_z ranges meet exactly in the faces 4301/10⁴ and 4303/10⁴, the
fold enclosures intersect there in [5.192293360214, 5.192293409695] and
[5.192298483803, 5.192298524904], and over U₃ = [2/5, 23/50] × [4299/10⁴,
21523/50000]

| quantity | certified enclosure (uniform over U₃) |
|---|---|
| fold surface κ_F | [5.192287120352, 5.192301801454] |
| dκ_F/dE_z | [0.015391878862, 0.038037101595] |
| separation κ_H − κ_F | [5.89085369·10⁻⁶, 2.05719557·10⁻⁵] |
| separation e_H − e_F | [6.00483041781·10⁻⁶, 2.09691309367·10⁻⁵] |
| e_F | [5.29230979080, 5.29294167464] |

Negative controls `negative_tests_union.py B2 B3 B4`: 18 corruptions (the
ten of §6b on the first face, six per-face corruptions on the second face,
a single box, an interior box left out), all rejected
(`union/negative_tests_B2_B3_B4.log`).

## 6e. Theorem W8 (box B8)

B8 = [2/5, 23/50] × [4297/10⁴, 4299/10⁴], adjacent to B2 away from the
Bautin width (relative width 2·10⁻⁴/(E_B − 4297/10⁴) ≈ 0.14), κ-slab
[K_LO, K_TOP] = [5192277/10⁶, 1622597/312500] = [5.192277, 5.1923104].
The classification table of §3 holds verbatim for every width in B8 and
every κ in this slab (WIDTHS.md §7f).

| quantity | certified enclosure (uniform over B8) |
|---|---|
| fold surface κ_F(E_y, E_z) | [5.192279753705, 5.192287174908] |
| separation κ_H − κ_F | [2.05173999·10⁻⁵, 2.79386026·10⁻⁵] |
| separation e_H − e_F | [2.09117779614·10⁻⁵, 2.84768260809·10⁻⁵] |
| e_F, e_H | [5.29208385939, 5.29231406754], [5.29211233551, 5.29233498132] |
| dκ_F/dE_z | [0.030208824016, 0.043815980231] |
| de_F/dE_z | [1.12121899781, 1.13856420590] |
| de_H/dE_z | [1.09043538011, 1.09390845523] |
| d(e_H − e_F)/dE_z | [−0.0481288257875, −0.0273105425874] |
| fold scale δ_F | [273/8000, 33/800] |
| e-slab at width E_z | lower end ∈ [5.29208105797, 5.29230369633], upper end ∈ [5.29211509222, 5.29233773803] |

Margins (uniform over B8, `box_B8/margins.json`, run cells only): DEC slope
≤ −1.02·10⁻⁶; CONCAVE h″ ≤ −0.0242; INC slope ≥ 1.29·10⁻⁵; h″ ≥ 0.0450
on the fold block (57 cells); h″ ∈ [−0.0953, −0.0565] on the Hopf cell;
run-end gain ≥ K_TOP + 1.69·10⁻⁶; fold value ≥ K_LO + 2.75·10⁻⁶;
det B̃ ≥ 0.26236; tr DP ≥ 0.7288, det DP ≤ 0.2612; OUTSIDE gains
≥ 5.1923106311 = K_TOP + 2.31·10⁻⁷.

| ledger | entries | outcome | cost |
|---|---|---|---|
| `box_B8/hopf_surface.json` | Arb | W_HOPF_SURFACE_PASS | < 1 s |
| `box_B8/cone_part{0..6}of7.jsonl` | 7 κ sub-slabs, 299 knots per side | all PASS, W_CONE_PARTS_PASS | 8 min wall in all |
| `box_B8/exterior_ledger.json` | 419 strips (76 OPEN records halved) | all EXCLUDED | 3.45 CPU-h (3531 s wall) |
| `box_B8/cells_ledger.json`, [Y_B, Y_STAR − 2/100] | 285 leaves (108 OPEN records halved) | all EXCLUDED | 0.74 CPU-h |
| `box_B8/chart_ledger.json` | 233 leaves (231 initial cells; 2 OPEN records halved) | CONCAVE0 1, CONCAVE 16, DEC 86, CONVEX 57, INC 45, OUTSIDE 27, EXCLUDED 1 | 13.2 CPU-h (11963 s wall, 4 workers) |
| `box_B8/joins.json` | 231 joins | all certified in one step | 1696 s wall |
| `box_B8/floquet.json` | 102 chart boxes | all tr > 0, det < 1 | 24 s |
| `box_B8/assembly.json` | exact assembly | W_ASSEMBLY_PASS | < 1 s |

Run: [0, 0.0581411248721], 205 cells, word H K¹⁶ D⁸⁶ C⁵⁷ I⁴⁵; then 27
OUTSIDE cells and one EXCLUDED cell to D_EXT. Fold block [315/10⁴,
430/10⁴]. Negative controls: 43 corruptions rejected, 2 soundness probes OK
(`box_B8/logs/negative_tests.log`).

## 6f. Corollary W-U4 (union B8 ∪ B2 ∪ B3 ∪ B4)

`wunion.py B8 B2 B3 B4` (`union/union_B8_B2_B3_B4.json`): the E_y ranges
agree, consecutive E_z ranges meet exactly in the faces 4299/10⁴, 4301/10⁴
and 4303/10⁴, the fold enclosures intersect there in [5.192287120352,
5.192287174908], [5.192293360214, 5.192293409695] and [5.192298483803,
5.192298524904], and over U₄ = [2/5, 23/50] × [4297/10⁴, 21523/50000]

| quantity | certified enclosure (uniform over U₄) |
|---|---|
| fold surface κ_F | [5.192279753705, 5.192301801454] |
| dκ_F/dE_z | [0.015391878862, 0.043815980231] |
| separation κ_H − κ_F | [5.89085369·10⁻⁶, 2.79386026·10⁻⁵] |
| separation e_H − e_F | [6.00483041781·10⁻⁶, 2.84768260809·10⁻⁵] |
| e_F | [5.29208385939, 5.29294167464] |

Negative controls `negative_tests_union.py B8 B2 B3 B4`: 24 corruptions
(six per face, a single box, an interior box left out), all rejected
(`union/negative_tests_B8_B2_B3_B4.log`).

## 6g. Theorem W9 (box B9)

B9 = [2/5, 23/50] × [859/2000, 4297/10⁴], adjacent to B8 (relative width
2·10⁻⁴/(E_B − 859/2000) ≈ 0.12), κ-slab [K_LO, K_TOP] =
[1298067/250000, 1622597/312500] = [5.192268, 5.1923104]. The classification
table of §3 holds verbatim for every width in B9 and every κ in this slab
(WIDTHS.md §7h).

| quantity | certified enclosure (uniform over B9) |
|---|---|
| fold surface κ_F(E_y, E_z) | [5.192271265807, 5.192279812855] |
| separation κ_H − κ_F | [2.78794528·10⁻⁵, 3.64265007·10⁻⁵] |
| separation e_H − e_F | [2.84141703060·10⁻⁵, 3.71267068625·10⁻⁵] |
| e_F, e_H | [5.29185707117, 5.29208812123], [5.29189418251, 5.29211653774] |
| dκ_F/dE_z | [0.035678262814, 0.049422134849] |
| de_F/dE_z | [1.12539729258, 1.14287987092] |
| de_H/dE_z | [1.08904237672, 1.09251358920] |
| d(e_H − e_F)/dE_z | [−0.0538374941976, −0.0328837033882] |
| fold scale δ_F | [149/4000, 11/250] |
| e-slab at width E_z | lower end ∈ [5.29185373331, 5.29207608854], upper end ∈ [5.29189693922, 5.29211929446] |

Margins (uniform over B9, `box_B9/margins.json`, run cells only): DEC slope
≤ −5.18·10⁻⁶; CONCAVE h″ ≤ −0.0459; INC slope ≥ 5.91·10⁻⁶; h″ ≥ 0.0609
on the fold block (54 cells); h″ ∈ [−0.1072, −0.0678] on the Hopf cell;
run-end gain ≥ K_TOP + 1.29·10⁻⁶; fold value ≥ K_LO + 3.26·10⁻⁶;
det B̃ ≥ 0.26235; tr DP ≥ 0.7350, det DP ≤ 0.2558; OUTSIDE gains
≥ 5.1923126103 = K_TOP + 2.21·10⁻⁶.

| ledger | entries | outcome | cost |
|---|---|---|---|
| `box_B9/hopf_surface.json` | Arb | W_HOPF_SURFACE_PASS | < 1 s |
| `box_B9/cone_part{0..8}of9.jsonl` | 9 κ sub-slabs, 299 knots per side | all PASS, W_CONE_PARTS_PASS | 857 s wall in all |
| `box_B9/exterior_ledger.json` | 449 strips (106 OPEN records halved; pad rule of `FAILED.md` W14) | all EXCLUDED | 3.10 CPU-h (2824 s wall) |
| `box_B9/cells_ledger.json`, [Y_B, Y_STAR − 2/100] | 396 leaves (219 OPEN records halved) | all EXCLUDED | 1.41 CPU-h |
| `box_B9/chart_ledger.json` | 221 leaves (219 initial cells; 2 OPEN records halved) | CONCAVE0 1, CONCAVE 15, DEC 82, CONVEX 54, INC 50, OUTSIDE 19 | 10.39 CPU-h (9447 s wall, 4 workers) |
| `box_B9/joins.json` | 220 joins | all certified in one step | 1692 s wall |
| `box_B9/floquet.json` | 104 chart boxes | all tr > 0, det < 1 | < 1 min |
| `box_B9/assembly.json` | exact assembly | W_ASSEMBLY_PASS | < 1 s |

Run: [0, 0.0621411248721], 201 cells, word H K¹⁵ D⁸² C⁵⁴ I⁴⁹; then one INC
cell with gains above the slab and 19 OUTSIDE cells to D_EXT. Fold block
[365/10⁴, 460/10⁴]. The failed first exterior run (pad halving) is kept as
`box_B9/failed_W14_exterior_results.jsonl`. Negative controls: 43
corruptions rejected, 2 soundness probes OK (`box_B9/logs/negative_tests.log`).

## 6h. Corollary W-U5 (union B9 ∪ B8 ∪ B2 ∪ B3 ∪ B4)

`wunion.py B9 B8 B2 B3 B4` (`union/union_B9_B8_B2_B3_B4.json`): the E_y
ranges agree, consecutive E_z ranges meet exactly in the faces 4297/10⁴,
4299/10⁴, 4301/10⁴ and 4303/10⁴, the fold enclosures intersect at the new
face 4297/10⁴ in [5.192279753705, 5.192279812855] (the other faces as in
§6f), and over U₅ = [2/5, 23/50] × [859/2000, 21523/50000]

| quantity | certified enclosure (uniform over U₅) |
|---|---|
| fold surface κ_F | [5.192271265807, 5.192301801454] |
| dκ_F/dE_z | [0.015391878862, 0.049422134849] |
| separation κ_H − κ_F | [5.89085369·10⁻⁶, 3.64265007·10⁻⁵] |
| separation e_H − e_F | [6.00483041781·10⁻⁶, 3.71267068625·10⁻⁵] |
| e_F | [5.29185707117, 5.29294167464] |

Negative controls `negative_tests_union.py B9 B8 B2 B3 B4`: 30 corruptions,
all rejected (`union/negative_tests_B9_B8_B2_B3_B4.log`).

## 6i. Theorem W10 (box B10)

B10 = [2/5, 23/50] × [4293/10⁴, 859/2000], adjacent to B9 (relative width
≈ 0.11), κ-slab [K_LO, K_TOP] = [2596129/500000, 1622597/312500] =
[5.192258, 5.1923104], chart extended to D_EXT = 0.0791411248721
(`FAILED.md` W15). The classification table of §3 holds verbatim for every
width in B10 and every κ in this slab (WIDTHS.md §7j).

| quantity | certified enclosure (uniform over B10) |
|---|---|
| fold surface κ_F(E_y, E_z) | [5.192261657092, 5.192271325813] |
| separation κ_H − κ_F | [3.63664947·10⁻⁵, 4.60352153·10⁻⁵] |
| separation e_H − e_F | [3.70624644953·10⁻⁵, 4.69181902358·10⁻⁵] |
| e_F, e_H | [5.29162940378, 5.29186129575], [5.29167632008, 5.29189836984] |
| dκ_F/dE_z | [0.041058902974, 0.055315840437] |
| de_F/dE_z | [1.12948452586, 1.14748799943] |
| de_H/dE_z | [1.08764949626, 1.09111882002] |
| d(e_H − e_F)/dE_z | [−0.0598385031632, −0.0383657058406] |
| fold scale δ_F | [321/8000, 187/4000] |
| e-slab at width E_z | lower end ∈ [5.29162567104, 5.29184772080], upper end ∈ [5.29167907680, 5.29190112656] |

Margins (uniform over B10, `box_B10/margins.json`, run cells only): DEC
slope ≤ −4.00·10⁻⁶; CONCAVE h″ ≤ −0.0642; INC slope ≥ 2.01·10⁻⁵;
h″ ≥ 0.0759 on the fold block (53 cells); h″ ∈ [−0.1191, −0.0792] on the
Hopf cell; run-end gain ≥ K_TOP + 1.58·10⁻⁶; fold value ≥ K_LO + 3.65·10⁻⁶;
det B̃ ≥ 0.26231; tr DP ≥ 0.7375, det DP ≤ 0.2536; OUTSIDE gains
≥ 5.1923105596 = K_TOP + 1.59·10⁻⁷.

| ledger | entries | outcome | cost |
|---|---|---|---|
| `box_B10/hopf_surface.json` | Arb | W_HOPF_SURFACE_PASS | < 1 s |
| `box_B10/cone_part{0..10}of11.jsonl` | 11 κ sub-slabs, 299 knots per side | all PASS, W_CONE_PARTS_PASS | 1030 s wall in all |
| `box_B10/exterior_ledger.json` | 480 strips (137 OPEN records halved; pad rule of W14) | all EXCLUDED | 2.32 CPU-h (2121 s wall) |
| `box_B10/cells_ledger.json`, [Y_B, 7.920858875128] | 410 leaves (261 OPEN records halved) | all EXCLUDED | 1.50 CPU-h (1367 s wall) |
| `box_B10/chart_ledger.json`, [0, 0.0791411248721] | 231 leaves (230 initial cells; 1 OPEN record halved) | CONCAVE0 1, CONCAVE 14, DEC 87, CONVEX 53, INC 50, OUTSIDE 23, EXCLUDED 3 | 10.75 CPU-h (9803 s wall, 4 workers) |
| `box_B10/joins.json` | 227 joins | all certified in one step | 1511 s wall |
| `box_B10/floquet.json` | 103 chart boxes | all tr > 0, det < 1 | < 1 min |
| `box_B10/assembly.json` | exact assembly | W_ASSEMBLY_PASS | < 1 s |

Run: [0, 0.0661411248721], 205 cells, word H K¹⁴ D⁸⁷ C⁵³ I⁵⁰; then 23
OUTSIDE cells and 3 EXCLUDED cells to D_EXT. Fold block [395/10⁴, 485/10⁴].
The failed first cell run (default chart top) is kept as
`box_B10/failed_W15_cells_results.jsonl`. Negative controls: 43 corruptions
rejected, 2 soundness probes OK (`box_B10/logs/negative_tests.log`).

## 6j. Corollary W-U6 (union of six boxes)

`wunion.py B10 B9 B8 B2 B3 B4` (`union/union_B10_B9_B8_B2_B3_B4.json`):
consecutive E_z ranges meet exactly in the faces 859/2000, 4297/10⁴,
4299/10⁴, 4301/10⁴ and 4303/10⁴, the fold enclosures intersect at the new
face 859/2000 in [5.192271265807, 5.192271325813], and over
U₆ = [2/5, 23/50] × [4293/10⁴, 21523/50000]

| quantity | certified enclosure (uniform over U₆) |
|---|---|
| fold surface κ_F | [5.192261657092, 5.192301801454] |
| dκ_F/dE_z | [0.015391878862, 0.055315840437] |
| separation κ_H − κ_F | [5.89085369·10⁻⁶, 4.60352153·10⁻⁵] |
| separation e_H − e_F | [6.00483041781·10⁻⁶, 4.69181902358·10⁻⁵] |
| e_F | [5.29162940378, 5.29294167464] |

Negative controls `negative_tests_union.py B10 B9 B8 B2 B3 B4`: 36
corruptions, all rejected.

## 6k. Theorem W11 (box B11)

B11 = [2/5, 23/50] × [4291/10⁴, 4293/10⁴], adjacent to B10 (relative width
≈ 0.10), κ-slab [K_LO, K_TOP] = [5192247/10⁶, 1622597/312500] =
[5.192247, 5.1923104], chart extended to D_EXT = 0.1101411248721
(`FAILED.md` W16). The classification table of §3 holds verbatim for every
width in B11 and every κ in this slab (WIDTHS.md §7l).

| quantity | certified enclosure (uniform over B11) |
|---|---|
| fold surface κ_F(E_y, E_z) | [5.192250927612, 5.192261721322] |
| separation κ_H − κ_F | [4.59709866·10⁻⁵, 5.67646951·10⁻⁵] |
| separation e_H − e_F | [4.68488375112·10⁻⁵, 5.78510839798·10⁻⁵] |
| e_F, e_H | [5.29140088702, 5.29163364326], [5.29145872588, 5.29168049251] |
| dκ_F/dE_z | [0.046764168537, 0.060916379063] |
| de_F/dE_z | [1.13390200949, 1.15179674656] |
| de_H/dE_z | [1.08625672384, 1.08972417005] |
| d(e_H − e_F)/dE_z | [−0.0655400227122, −0.0441778394447] |
| fold scale δ_F | [43/1000, 197/4000] |
| e-slab at width E_z | lower end ∈ [5.29139687861, 5.29161863779], upper end ∈ [5.29146148259, 5.29168324923] |

Margins (uniform over B11, `box_B11/margins.json`, run cells only): DEC
slope ≤ −1.00·10⁻⁶; CONCAVE h″ ≤ −0.0805; INC slope ≥ 1.24·10⁻⁵;
h″ ≥ 0.0920 on the fold block (50 cells); h″ ∈ [−0.1310, −0.0905] on the
Hopf cell; run-end gain ≥ K_TOP + 3.03·10⁻⁶; fold value ≥ K_LO + 3.92·10⁻⁶;
det B̃ ≥ 0.26229; tr DP ≥ 0.7372, det DP ≤ 0.2538; OUTSIDE gains
≥ 5.1923119458 = K_TOP + 1.54·10⁻⁶.

| ledger | entries | outcome | cost |
|---|---|---|---|
| `box_B11/hopf_surface.json` | Arb | W_HOPF_SURFACE_PASS | < 1 s |
| `box_B11/cone_part{0..12}of13.jsonl` | 13 κ sub-slabs, 299 knots per side | all PASS, W_CONE_PARTS_PASS | 15 min wall in all |
| `box_B11/exterior_ledger.json` | 515 strips (172 OPEN records halved; pad rule of W14) | all EXCLUDED | 2.53 CPU-h (2283 s wall) |
| `box_B11/cells_ledger.json`, [Y_B, 7.889858875128] | 25 cells | all EXCLUDED | 0.03 CPU-h (28 s wall) |
| `box_B11/chart_ledger.json`, [0, 0.1101411248721] | 289 cells | CONCAVE0 1, CONCAVE 13, DEC 95, CONVEX 50, INC 50, OUTSIDE 19, EXCLUDED 61 | 10.91 CPU-h (9825 s wall, 4 workers) |
| `box_B11/joins.json` | 227 joins | all certified in one step | 1709 s wall |
| `box_B11/floquet.json` | 100 chart boxes | all tr > 0, det < 1 | < 1 min |
| `box_B11/assembly.json` | exact assembly | W_ASSEMBLY_PASS | < 1 s |

Run: [0, 0.0701411248721], 209 cells, word H K¹³ D⁹⁵ C⁵⁰ I⁵⁰; then 19
OUTSIDE and 61 EXCLUDED cells to D_EXT. Fold block [420/10⁴, 505/10⁴]. The
failed first cell run (chart top 0.0791) is kept as
`box_B11/failed_W16_cells_results.jsonl`. Negative controls: 43 corruptions
rejected, 2 soundness probes OK (`box_B11/logs/negative_tests.log`).

## 6l. Corollary W-U7 (union of seven boxes)

`wunion.py B11 B10 B9 B8 B2 B3 B4` (`union/union_B11_B10_B9_B8_B2_B3_B4.json`):
consecutive E_z ranges meet exactly in the faces 4293/10⁴, 859/2000,
4297/10⁴, 4299/10⁴, 4301/10⁴ and 4303/10⁴, the fold enclosures intersect at
the new face 4293/10⁴ in [5.192261657092, 5.192261721322], and over
U₇ = [2/5, 23/50] × [4291/10⁴, 21523/50000]

| quantity | certified enclosure (uniform over U₇) |
|---|---|
| fold surface κ_F | [5.192250927612, 5.192301801454] |
| dκ_F/dE_z | [0.015391878862, 0.060916379063] |
| separation κ_H − κ_F | [5.89085369·10⁻⁶, 5.67646951·10⁻⁵] |
| separation e_H − e_F | [6.00483041781·10⁻⁶, 5.78510839798·10⁻⁵] |
| e_F | [5.29140088702, 5.29294167464] |

Negative controls `negative_tests_union.py B11 B10 B9 B8 B2 B3 B4`: 42
corruptions, all rejected.

## 6m. Theorem W12 (box B12)

B12 = [2/5, 23/50] × [429/1000, 4291/10⁴], adjacent to B11 and ending at
the lower end of W (relative width ≈ 0.05), κ-slab [K_LO, K_TOP] =
[5192241/10⁶, 1622597/312500] = [5.192241, 5.1923104], chart extended to
D_EXT = 0.1101411248721 as for B11. The classification table of §3 holds
verbatim for every width in B12 and every κ in this slab (WIDTHS.md §7n).

| quantity | certified enclosure (uniform over B12) |
|---|---|
| fold surface κ_F(E_y, E_z) | [5.192245168379, 5.192250989129] |
| separation κ_H − κ_F | [5.67031788·10⁻⁵, 6.25239279·10⁻⁵] |
| separation e_H − e_F | [5.77847933101·10⁻⁵, 6.37179069250·10⁻⁵] |
| e_F, e_H | [5.29128735507, 5.29140406852], [5.29135106499, 5.29146185523] |
| dκ_F/dE_z | [0.054212730068, 0.061404848795] |
| de_F/dE_z | [1.14131153536, 1.15037636426] |
| de_H/dE_z | [1.08607777580, 1.08781078645] |
| d(e_H − e_F)/dE_z | [−0.0642985884485, −0.0535007489229] |
| fold scale δ_F | [93/2000, 99/2000] |
| e-slab at width E_z | lower end ∈ [5.29128310079, 5.29139389103], upper end ∈ [5.29135382170, 5.29146461194] |

Margins (uniform over B12, `box_B12/margins.json`, run cells only): DEC
slope ≤ −3.09·10⁻⁸; CONCAVE h″ ≤ −0.1078; INC slope ≥ 1.08·10⁻⁵;
h″ ≥ 0.1315 on the fold block (24 cells); h″ ∈ [−0.1332, −0.1057] on the
Hopf cell; run-end gain ≥ K_TOP + 9.63·10⁻⁷; fold value ≥ K_LO + 4.16·10⁻⁶;
det B̃ ≥ 0.26234; tr DP ≥ 0.7386, det DP ≤ 0.2516; OUTSIDE gains
≥ 5.1923135625 = K_TOP + 3.16·10⁻⁶. The DEC margin is the thinnest of all
boxes; it is attained next to the fold block, where the DEC cells meet the
CONVEX cells of the fold.

| ledger | entries | outcome | cost |
|---|---|---|---|
| `box_B12/hopf_surface.json` | Arb | W_HOPF_SURFACE_PASS | < 1 s |
| `box_B12/cone_part{0..13}of14.jsonl` | 14 κ sub-slabs, 299 knots per side | all PASS, W_CONE_PARTS_PASS | 18 min wall in all |
| `box_B12/exterior_ledger.json` | 530 strips (187 OPEN records halved; pad rule of W14) | all EXCLUDED | 2.71 CPU-h (2448 s wall) |
| `box_B12/cells_ledger.json`, [Y_B, 7.889858875128] | 25 cells | all EXCLUDED | 0.03 CPU-h (27 s wall) |
| `box_B12/chart_ledger.json`, [0, 0.1101411248721] | 277 cells | CONCAVE0 1, CONCAVE 6, DEC 115, CONVEX 24, INC 55, OUTSIDE 15, EXCLUDED 61 | 9.79 CPU-h (8819 s wall, 4 workers) |
| `box_B12/joins.json` | 215 joins | all certified in one step | 1654 s wall |
| `box_B12/floquet.json` | 79 chart boxes | all tr > 0, det < 1 | < 1 min |
| `box_B12/assembly.json` | exact assembly | W_ASSEMBLY_PASS | < 1 s |

Run: [0, 0.0716411248721], 200 cells, word H K⁶ D¹¹⁵ C²⁴ I⁵⁴; then one INC
cell with gains above K_TOP, 15 OUTSIDE and 61 EXCLUDED cells to D_EXT.
Fold block [445/10⁴, 510/10⁴]. The Hopf surface stage first stopped on an
assertion that compared Arb balls (`FAILED.md` W17); it was rerun with an
exact comparison and its output is unchanged in form. Negative controls: 43
corruptions rejected, 2 soundness probes OK (`box_B12/logs/negative_tests.log`).

## 6n. Corollary W-U8 (union of eight boxes)

`wunion.py B12 B11 B10 B9 B8 B2 B3 B4`
(`union/union_B12_B11_B10_B9_B8_B2_B3_B4.json`): consecutive E_z ranges
meet exactly in the faces 4291/10⁴, 4293/10⁴, 859/2000, 4297/10⁴,
4299/10⁴, 4301/10⁴ and 4303/10⁴, the fold enclosures intersect at the new
face 4291/10⁴ in [5.192250927612, 5.192250989129], and over
U₈ = [2/5, 23/50] × [429/1000, 21523/50000]

| quantity | certified enclosure (uniform over U₈) |
|---|---|
| fold surface κ_F | [5.192245168379, 5.192301801454] |
| dκ_F/dE_z | [0.015391878862, 0.061404848795] |
| separation κ_H − κ_F | [5.89085369·10⁻⁶, 6.25239279·10⁻⁵] |
| separation e_H − e_F | [6.00483041781·10⁻⁶, 6.37179069250·10⁻⁵] |
| e_F | [5.29128735507, 5.29294167464] |

Negative controls `negative_tests_union.py B12 B11 B10 B9 B8 B2 B3 B4`: 48
corruptions, all rejected.

## 6o. Theorem W13 (box B13)

B13 = [2/5, 23/50] × [21523/50000, 21529/50000] = [2/5, 23/50] ×
[0.43046, 0.43058], adjacent to B4 toward the Bautin width (relative width
≈ 0.19, as B3 and B4), κ-slab [K_LO, K_TOP] = [51923/10⁴, 1622597/312500]
= [5.1923, 5.1923104], default chart top D_EXT = 0.0721411248721. The
classification table of §3 holds verbatim for every width in B13 and every
κ in this slab (WIDTHS.md §7p).

| quantity | certified enclosure (uniform over B13) |
|---|---|
| fold surface κ_F(E_y, E_z) | [5.192301774124, 5.192303784328] |
| separation κ_H − κ_F | [3.90798047·10⁻⁶, 5.91818304·10⁻⁶] |
| separation e_H − e_F | [3.98372472935·10⁻⁶, 6.03304188511·10⁻⁶] |
| e_F, e_H | [5.29293866450, 5.29307493573], [5.29294468457, 5.29307892179] |
| dκ_F/dE_z | [0.012873808273, 0.020336343179] |
| de_F/dE_z | [1.10926829811, 1.11896430370] |
| de_H/dE_z | [1.09614622219, 1.09823410400] |
| d(e_H − e_F)/dE_z | [−0.0228180814886, −0.0110341941180] |
| fold scale δ_F | [218909/10⁷, 0.0275000000001] |
| e-slab at width E_z | lower end ∈ [5.29293684656, 5.29307108378], upper end ∈ [5.29294744129, 5.29308167850] |

Margins (uniform over B13, `box_B13/margins.json`, run cells only): DEC
slope ≤ −3.42·10⁻⁷; CONCAVE h″ ≤ −0.00186; INC slope ≥ 4.64·10⁻⁶;
h″ ≥ 0.00545 on the fold block (45 cells); h″ ∈ [−0.0472, −0.0209] on the
Hopf cell; run-end gain ≥ K_TOP + 6.14·10⁻⁷; fold value ≥ K_LO + 1.77·10⁻⁶;
det B̃ ≥ 0.26267; tr DP ≥ 0.6181, det DP ≤ 0.3542; OUTSIDE gains
≥ 5.1923106571 = K_TOP + 2.57·10⁻⁷. The fold enclosure fills 0.34–0.51 of
the separation, as for B3 and B4 at the same relative width.

| ledger | entries | outcome | cost |
|---|---|---|---|
| `box_B13/hopf_surface.json` | Arb | W_HOPF_SURFACE_PASS | < 1 s |
| `box_B13/cone_part{0..2}of3.jsonl` | 3 κ sub-slabs, 299 knots per side | all PASS, W_CONE_PARTS_PASS | 5 min wall in all |
| `box_B13/exterior_ledger.json` | 448 strips (105 OPEN records halved) | all EXCLUDED | 3.83 CPU-h (3513 s wall) |
| `box_B13/cells_ledger.json`, [Y_B, 7.927858875128] | 335 cells (158 OPEN records halved) | all EXCLUDED | 0.85 CPU-h (776 s wall) |
| `box_B13/chart_ledger.json`, [0, 0.0721411248721] | 213 cells (27 OPEN records halved, three rounds) | CONCAVE0 1, CONCAVE 15, DEC 53, CONVEX 45, INC 35, OUTSIDE 38, EXCLUDED 26 | 12.57 CPU-h (11454 s wall, 4 workers) |
| `box_B13/joins.json` | 185 joins | all certified in one step | 1718 s wall |
| `box_B13/floquet.json` | 80 chart boxes | all tr > 0, det < 1 | < 1 min |
| `box_B13/assembly.json` | exact assembly | W_ASSEMBLY_PASS | < 1 s |

Run: [0, 1/25], 148 cells, word H K¹⁵ D⁵³ C⁴⁵ I³⁴; then one INC cell with
gains above K_TOP, 38 OUTSIDE and 26 EXCLUDED cells to D_EXT (one EXCLUDED
cell lies among the OUTSIDE cells, which the tag-4/tag-0 pattern allows).
Fold block [205/10⁴, 290/10⁴]; the initial cells of width 5·10⁻⁴ just
below the fold and just past the CONCAVE cells were halved automatically
until they certified (down to 1.25·10⁻⁴). Negative controls: 43 corruptions
rejected, 2 soundness probes OK (`box_B13/logs/negative_tests.log`); two of
the controls had assumed at least four cone parts and were adapted
(`FAILED.md` W19).

## 6p. Corollary W-U9 (union of nine boxes)

`wunion.py B12 B11 B10 B9 B8 B2 B3 B4 B13`
(`union/union_B12_B11_B10_B9_B8_B2_B3_B4_B13.json`): consecutive E_z ranges
meet exactly in the faces 4291/10⁴, 4293/10⁴, 859/2000, 4297/10⁴,
4299/10⁴, 4301/10⁴, 4303/10⁴ and 21523/50000, the fold enclosures
intersect at the new face 21523/50000 in [5.192301774124, 5.192301801454],
and over U₉ = [2/5, 23/50] × [429/1000, 21529/50000]

| quantity | certified enclosure (uniform over U₉) |
|---|---|
| fold surface κ_F | [5.192245168379, 5.192303784328] |
| dκ_F/dE_z | [0.012873808273, 0.061404848795] |
| separation κ_H − κ_F | [3.90798047·10⁻⁶, 6.25239279·10⁻⁵] |
| separation e_H − e_F | [3.98372472935·10⁻⁶, 6.37179069250·10⁻⁵] |
| e_F | [5.29128735507, 5.29307493573] |

Negative controls `negative_tests_union.py B12 B11 B10 B9 B8 B2 B3 B4 B13`:
54 corruptions, all rejected.

## 6q. Theorem W14 (box B14)

B14 = [2/5, 23/50] × [21529/50000, 10767/25000] = [2/5, 23/50] ×
[0.43058, 0.43068], adjacent to B13 toward the Bautin width (relative width
≈ 0.19), κ-slab [K_LO, K_TOP] = [2596151/500000, 1622597/312500] =
[5.192302, 5.1923104], default chart top D_EXT = 0.0721411248721. The
classification table of §3 holds verbatim for every width in B14 and every
κ in this slab (WIDTHS.md §7r).

| quantity | certified enclosure (uniform over B14) |
|---|---|
| fold surface κ_F(E_y, E_z) | [5.192303770595, 5.192305128408] |
| separation κ_H − κ_F | [2.56390051·10⁻⁶, 3.92171195·10⁻⁶] |
| separation e_H − e_F | [2.61365900462·10⁻⁶, 3.99790647445·10⁻⁶] |
| e_F, e_H | [5.29307255889, 5.29318588977], [5.29307655240, 5.29318850493] |
| dκ_F/dE_z | [0.010427611979, 0.016480835553] |
| de_F/dE_z | [1.10771588662, 1.11562764585] |
| de_H/dE_z | [1.09708673320, 1.09882714787] |
| d(e_H − e_F)/dE_z | [−0.0185409126427, −0.00888873876820] |
| fold scale δ_F | [196409/10⁷, 246409/10⁷] |
| e-slab at width E_z | lower end ∈ [5.29307074840, 5.29318270093], upper end ∈ [5.29307930911, 5.29319126164] |

Margins (uniform over B14, `box_B14/margins.json`, run cells only; label
inequalities as re-derived by the exact assembly, WIDTHS.md §7t): DEC slope
≤ −8.85·10⁻⁷; CONCAVE h″ ≤ −0.00373; INC slope ≥ 5.09·10⁻⁸; h″ ≥ 4.03·10⁻⁴
on the fold block (40 cells); h″ ∈ [−0.0395, −0.0158] on the Hopf cell;
run-end gain ≥ K_TOP + 2.38·10⁻⁷; fold value ≥ K_LO + 1.77·10⁻⁶;
det B̃ ≥ 0.2626; tr DP ≥ 0.5814, det DP ≤ 0.3844; OUTSIDE gains
≥ 5.1923108474 = K_TOP + 4.47·10⁻⁷. The fold enclosure fills 0.34–0.53 of
the separation.

| ledger | entries | outcome | cost |
|---|---|---|---|
| `box_B14/hopf_surface.json` | Arb | W_HOPF_SURFACE_PASS | < 1 s |
| `box_B14/cone_part{0,1}of2.jsonl` | 2 κ sub-slabs, 299 knots per side | all PASS, W_CONE_PARTS_PASS | 202 s wall in all |
| `box_B14/exterior_ledger.json` | 459 strips (116 OPEN records halved) | all EXCLUDED | 3.48 CPU-h (3141 s wall) |
| `box_B14/cells_ledger.json`, [Y_B, 7.927858875128] | 347 cells (170 OPEN records halved) | all EXCLUDED | 0.72 CPU-h (657 s wall) |
| `box_B14/chart_ledger.json`, [0, 0.0721411248721] | 214 cells (42 OPEN records halved, three rounds; one INC record re-read as OPEN and halved, `FAILED.md` W20) | CONCAVE0 1, CONCAVE 14, DEC 52, CONVEX 40, INC 37, OUTSIDE 40, EXCLUDED 30 | 12.58 CPU-h (11270 s + 173 s wall, 4 workers) |
| `box_B14/joins.json` | 182 joins | all certified | 2919 s wall (second run, shared with B15) |
| `box_B14/floquet.json` | 77 chart boxes | all tr > 0, det < 1 | < 1 min |
| `box_B14/assembly.json` | exact assembly | W_ASSEMBLY_PASS | < 1 s |

Run: [0, 73/2000], 142 cells, word H K¹⁴ D⁵² C⁴⁰ I³⁵; then two INC cells
with gains above K_TOP, 40 OUTSIDE and 30 EXCLUDED cells to D_EXT (one
EXCLUDED cell lies among the OUTSIDE cells). Fold block [185/10⁴,
265/10⁴]. The first exact assembly (00:48) rejected the INC label of the
cell [0.0247659, 0.025] (`FAILED.md` W20); after the chart check was made
stricter the cell was halved into two INC cells and the Floquet bounds and
joins were recomputed. Negative controls: 43 corruptions rejected, 2
soundness probes OK (`box_B14/logs/negative_tests.log`).

## 6r. Corollary W-U10 (union of ten boxes)

`wunion.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14`
(`union/union_B12_B11_B10_B9_B8_B2_B3_B4_B13_B14.json`): consecutive E_z
ranges meet exactly in the faces 4291/10⁴, 4293/10⁴, 859/2000, 4297/10⁴,
4299/10⁴, 4301/10⁴, 4303/10⁴, 21523/50000 and 21529/50000, the fold
enclosures intersect at the new face 21529/50000 in [5.192303770595,
5.192303784328], and over U₁₀ = [2/5, 23/50] × [429/1000, 10767/25000]

| quantity | certified enclosure (uniform over U₁₀) |
|---|---|
| fold surface κ_F | [5.192245168379, 5.192305128408] |
| dκ_F/dE_z | [0.010427611979, 0.061404848795] |
| separation κ_H − κ_F | [2.56390051·10⁻⁶, 6.25239279·10⁻⁵] |
| separation e_H − e_F | [2.61365900462·10⁻⁶, 6.37179069250·10⁻⁵] |
| e_F | [5.29128735507, 5.29318588977] |

Negative controls `negative_tests_union.py B12 B11 B10 B9 B8 B2 B3 B4 B13
B14`: 60 corruptions, all rejected.

## 6s. Theorem W15 (box B15)

B15 = [2/5, 23/50] × [10767/25000, 10769/25000] = [2/5, 23/50] ×
[0.43068, 0.43076], adjacent to B14 toward the Bautin width (relative width
≈ 0.19), κ-slab [K_LO, K_TOP] = [25961517/5000000, 1622597/312500] =
[5.1923034, 5.1923104], default chart top D_EXT = 0.0721411248721. The
classification table of §3 holds verbatim for every width in B15 and every
κ in this slab (WIDTHS.md §7u).

| quantity | certified enclosure (uniform over B15) |
|---|---|
| fold surface κ_F(E_y, E_z) | [5.192305118828, 5.192306000835] |
| separation κ_H − κ_F | [1.69147271·10⁻⁶, 2.57347963·10⁻⁶] |
| separation e_H − e_F | [1.72433553177·10⁻⁶, 2.62352294549·10⁻⁶] |
| e_F, e_H | [5.29318394507, 5.29327446228], [5.29318656767, 5.29327618336] |
| dκ_F/dE_z | [0.008633833146, 0.013416888953] |
| de_F/dE_z | [1.10668902101, 1.11295809236] |
| de_H/dE_z | [1.09788799099, 1.09928065912] |
| d(e_H − e_F)/dE_z | [−0.0150701013555, −0.00740836190373] |
| fold scale δ_F | [177659/10⁷, 221409/10⁷] |
| e-slab at width E_z | lower end ∈ [5.29318218673, 5.29327180987], upper end ∈ [5.29318932439, 5.29327894007] |

Margins (uniform over B15, `box_B15/margins.json`, run cells only; label
inequalities as re-derived by the exact assembly, WIDTHS.md §7t): DEC slope
≤ −4.61·10⁻⁸; CONCAVE h″ ≤ −0.00445; INC slope ≥ 2.50·10⁻⁶; h″ ≥ 3.85·10⁻⁴
on the fold block (40 cells); h″ ∈ [−0.0330, −0.0119] on the Hopf cell;
run-end gain ≥ K_TOP + 5.56·10⁻⁷; fold value ≥ K_LO + 1.71·10⁻⁶;
det B̃ ≥ 0.2626; tr DP ≥ 0.5200, det DP ≤ 0.4345; OUTSIDE gains
≥ 5.1923104311 = K_TOP + 3.11·10⁻⁸. The fold enclosure fills 0.34–0.52 of
the separation.

| ledger | entries | outcome | cost |
|---|---|---|---|
| `box_B15/hopf_surface.json` | Arb | W_HOPF_SURFACE_PASS | 1 s |
| `box_B15/cone_part{0,1}of2.jsonl` | 2 κ sub-slabs, 299 knots per side | all PASS, W_CONE_PARTS_PASS | 197 s wall in all |
| `box_B15/exterior_ledger.json` | 472 strips (129 OPEN records halved) | all EXCLUDED | 5.08 CPU-h (4576 s wall, partly shared with B14) |
| `box_B15/cells_ledger.json`, [Y_B, 7.927858875128] | 371 cells (194 OPEN records halved) | all EXCLUDED | 0.90 CPU-h (820 s wall) |
| `box_B15/chart_ledger.json`, [0, 0.0721411248721] | 210 cells (48 OPEN records halved, three rounds) | CONCAVE0 1, CONCAVE 13, DEC 52, CONVEX 40, INC 28, OUTSIDE 43, EXCLUDED 33 | 11.54 CPU-h (10434 s wall, 4 workers) |
| `box_B15/joins.json` | 175 joins | all certified | 1174 s wall |
| `box_B15/floquet.json` | 68 chart boxes | all tr > 0, det < 1 | < 1 min |
| `box_B15/assembly.json` | exact assembly | W_ASSEMBLY_PASS | < 1 s |

Run: [0, 0.0340000000001], 133 cells, word H K¹³ D⁵² C⁴⁰ I²⁷; then one INC
cell with gains above K_TOP, 43 OUTSIDE and 33 EXCLUDED cells to D_EXT (one
EXCLUDED cell lies among the OUTSIDE cells). Fold block [165/10⁴, 240/10⁴];
this block and those quoted below for B16–B22 lie below 25/1000 and did not
refine the initial chart grid, whose cells there have width 5·10⁻⁴; the
fold cells of these boxes came from the halvings of OPEN cells (`FAILED.md`
W24).
The chart ran with the label check of `FAILED.md` W20 from the start; it
withdrew no label. Negative controls: 43 corruptions rejected, 2 soundness
probes OK (`box_B15/logs/negative_tests.log`).

## 6t. Corollary W-U11 (union of eleven boxes)

`wunion.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15`
(`union/union_B12_B11_B10_B9_B8_B2_B3_B4_B13_B14_B15.json`): consecutive
E_z ranges meet exactly in the faces 4291/10⁴, 4293/10⁴, 859/2000,
4297/10⁴, 4299/10⁴, 4301/10⁴, 4303/10⁴, 21523/50000, 21529/50000 and
10767/25000, the fold enclosures intersect at the new face 10767/25000 in
[5.192305118828, 5.192305128408], and over U₁₁ = [2/5, 23/50] ×
[429/1000, 10769/25000]

| quantity | certified enclosure (uniform over U₁₁) |
|---|---|
| fold surface κ_F | [5.192245168379, 5.192306000835] |
| dκ_F/dE_z | [0.008633833146, 0.061404848795] |
| separation κ_H − κ_F | [1.69147271·10⁻⁶, 6.25239279·10⁻⁵] |
| separation e_H − e_F | [1.72433553177·10⁻⁶, 6.37179069250·10⁻⁵] |
| e_F | [5.29128735507, 5.29327446228] |

Negative controls `negative_tests_union.py B12 B11 B10 B9 B8 B2 B3 B4 B13
B14 B15`: 66 corruptions, all rejected.

## 6u. Theorem W16 (box B16)

B16 = [2/5, 23/50] × [10769/25000, 21541/50000] = [2/5, 23/50] ×
[0.43076, 0.43082], adjacent to B15 toward the Bautin width (relative width
≈ 0.17), κ-slab [K_LO, K_TOP] = [25961521/5000000, 1622597/312500] =
[5.1923042, 5.1923104], default chart top D_EXT = 0.0721411248721. The
classification table of §3 holds verbatim for every width in B16 and every
κ in this slab (WIDTHS.md §7w).

| quantity | certified enclosure (uniform over B16) |
|---|---|
| fold surface κ_F(E_y, E_z) | [5.192305993806, 5.192306536519] |
| separation κ_H − κ_F | [1.15578885·10⁻⁶, 1.69850106·10⁻⁶] |
| separation e_H − e_F | [1.17826373681·10⁻⁶, 1.73155124067·10⁻⁶] |
| e_F, e_H | [5.29327292735, 5.29334072774], [5.29327465589, 5.29334191238] |
| dκ_F/dE_z | [0.007216271290, 0.010778912422] |
| de_F/dE_z | [1.10590619403, 1.11058307125] |
| de_H/dE_z | [1.09854995831, 1.09959466384] |
| d(e_H − e_F)/dE_z | [−0.0120331129220, −0.00631153021089] |
| fold scale δ_F | [81017/5000000, 197659/10⁷] |
| e-slab at width E_z | lower end ∈ [5.29327109451, 5.29333835100], upper end ∈ [5.29327741260, 5.29334466910] |

Margins (uniform over B16, `box_B16/margins.json`, run cells only; label
inequalities as re-derived by the exact assembly, WIDTHS.md §7t): DEC slope
≤ −3.07·10⁻⁷; CONCAVE h″ ≤ −0.00682; INC slope ≥ 2.65·10⁻⁶; h″ ≥ 2.88·10⁻⁴
on the fold block (37 cells); h″ ∈ [−0.0277, −0.00912] on the Hopf cell;
run-end gain ≥ K_TOP + 3.20·10⁻⁷; fold value ≥ K_LO + 1.79·10⁻⁶;
det B̃ ≥ 0.2626; tr DP ≥ 0.4688, det DP ≤ 0.4762; OUTSIDE gains
≥ 5.1923106399 = K_TOP + 2.39·10⁻⁷. The fold enclosure fills 0.32–0.47 of
the separation.

| ledger | entries | outcome | cost |
|---|---|---|---|
| `box_B16/hopf_surface.json` | Arb | W_HOPF_SURFACE_PASS | 1 s |
| `box_B16/cone_part{0,1}of2.jsonl` | 2 κ sub-slabs, 299 knots per side | all PASS, W_CONE_PARTS_PASS | 198 s wall in all |
| `box_B16/exterior_ledger.json` | 481 strips (138 OPEN records halved) | all EXCLUDED | 2.43 CPU-h (2192 s wall) |
| `box_B16/cells_ledger.json`, [Y_B, 7.927858875128] | 430 cells (253 OPEN records halved) | all EXCLUDED | 1.00 CPU-h (909 s wall) |
| `box_B16/chart_ledger.json`, [0, 0.0721411248721] | 212 cells (50 OPEN records halved, three rounds) | CONCAVE0 1, CONCAVE 11, DEC 53, CONVEX 37, INC 30, OUTSIDE 44, EXCLUDED 36 | 12.96 CPU-h (11852 s wall, 4 workers) |
| `box_B16/joins.json` | 174 joins | all certified | 1245 s wall |
| `box_B16/floquet.json` | 67 chart boxes | all tr > 0, det < 1 | 23 s |
| `box_B16/assembly.json` | exact assembly | W_ASSEMBLY_PASS | < 1 s |

Run: [0, 0.0315000000001], 130 cells, word H K¹¹ D⁵³ C³⁷ I²⁸; then two INC
cells with gains above K_TOP, 44 OUTSIDE and 36 EXCLUDED cells to D_EXT
(one EXCLUDED cell lies among the OUTSIDE cells). Fold block
[150/10⁴, 220/10⁴]. The label check of `FAILED.md` W20 withdrew one label
(the cell [0.0002382, 0.0002977], whose DEC slope bound ≤ −1.9·10⁻⁹ from
the cell procedure re-derives from the rounded record only as
≤ +6.2·10⁻¹⁰); the cell was halved into two certified DEC cells.
Negative controls: 43 corruptions rejected, 2 soundness probes OK
(`box_B16/logs/negative_tests.log`).

## 6v. Corollary W-U12 (union of twelve boxes)

`wunion.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15 B16`
(`union/union_B12_B11_B10_B9_B8_B2_B3_B4_B13_B14_B15_B16.json`): consecutive
E_z ranges meet exactly in the faces of §6t and 10769/25000, the fold
enclosures intersect at the new face 10769/25000 in
[5.192305993806, 5.192306000835], and over U₁₂ = [2/5, 23/50] ×
[429/1000, 21541/50000]

| quantity | certified enclosure (uniform over U₁₂) |
|---|---|
| fold surface κ_F | [5.192245168379, 5.192306536519] |
| dκ_F/dE_z | [0.007216271290, 0.061404848795] |
| separation κ_H − κ_F | [1.15578885·10⁻⁶, 6.25239279·10⁻⁵] |
| separation e_H − e_F | [1.17826373681·10⁻⁶, 6.37179069250·10⁻⁵] |
| e_F | [5.29128735507, 5.29334072774] |

Negative controls `negative_tests_union.py B12 B11 B10 B9 B8 B2 B3 B4 B13
B14 B15 B16`: 72 corruptions, all rejected.

## 6w. Theorem W17 (box B17)

B17 = [2/5, 23/50] × [21541/50000, 43087/100000] = [2/5, 23/50] ×
[0.43082, 0.43087], adjacent to B16 toward the Bautin width (relative width
≈ 0.17), κ-slab [K_LO, K_TOP] = [51923047/10⁷, 1622597/312500] =
[5.1923047, 5.1923104], default chart top D_EXT = 0.0721411248721. The
classification table of §3 holds verbatim for every width in B17 and every
κ in this slab (WIDTHS.md §7y).

| quantity | certified enclosure (uniform over B17) |
|---|---|
| fold surface κ_F(E_y, E_z) | [5.192306531531, 5.192306905355] |
| separation κ_H − κ_F | [7.86953593·10⁻⁷, 1.16077662·10⁻⁶] |
| separation e_H − e_F | [8.02266305001·10⁻⁷, 1.18337577913·10⁻⁶] |
| e_F, e_H | [5.29333952064, 5.29339598125], [5.29334070528, 5.29339678591] |
| dκ_F/dE_z | [0.005967643314, 0.008890296829] |
| de_F/dE_z | [1.10510392555, 1.10895435555] |
| de_H/dE_z | [1.09902040846, 1.09989113921] |
| d(e_H − e_F)/dE_z | [−0.00993394707267, −0.00521278636365] |
| fold scale δ_F | [73517/5000000, 178909/10⁷] |
| e-slab at width E_z | lower end ∈ [5.29333765054, 5.29339373117], upper end ∈ [5.29334346200, 5.29339954262] |

Margins (uniform over B17, `box_B17/margins.json`, run cells only; label
inequalities as re-derived by the exact assembly, WIDTHS.md §7t): DEC slope
≤ −3.39·10⁻⁷; CONCAVE h″ ≤ −0.00433; INC slope ≥ 1.05·10⁻⁶; h″ ≥ 4.16·10⁻⁴
on the fold block (40 cells); h″ ∈ [−0.0239, −0.00649] on the Hopf cell;
run-end gain ≥ K_TOP + 9.05·10⁻⁸; fold value ≥ K_LO + 1.83·10⁻⁶;
det B̃ ≥ 0.2626; tr DP ≥ 0.4204, det DP ≤ 0.5157; OUTSIDE gains
≥ 5.1923107594 = K_TOP + 3.59·10⁻⁷. The fold enclosure fills 0.32–0.48 of
the separation.

| ledger | entries | outcome | cost |
|---|---|---|---|
| `box_B17/hopf_surface.json` | Arb | W_HOPF_SURFACE_PASS | 1 s |
| `box_B17/cone_part{0,1}of2.jsonl` | 2 κ sub-slabs, 299 knots per side | all PASS, W_CONE_PARTS_PASS | 200 s wall in all |
| `box_B17/exterior_ledger.json` | 487 strips (144 OPEN records halved) | all EXCLUDED | 2.14 CPU-h (1933 s wall) |
| `box_B17/cells_ledger.json`, [Y_B, 7.927858875128] | 499 cells (322 OPEN records halved) | all EXCLUDED | 1.06 CPU-h (963 s wall) |
| `box_B17/chart_ledger.json`, [0, 0.0721411248721] | 221 cells (59 OPEN records halved, four rounds) | CONCAVE0 1, CONCAVE 11, DEC 54, CONVEX 40, INC 32, OUTSIDE 44, EXCLUDED 39 | 12.34 CPU-h (11265 s wall, 4 workers) |
| `box_B17/joins.json` | 180 joins | all certified | 1520 s wall |
| `box_B17/floquet.json` | 72 chart boxes | all tr > 0, det < 1 | 22 s |
| `box_B17/assembly.json` | exact assembly | W_ASSEMBLY_PASS | < 1 s |

Run: [0, 0.0295000000001], 135 cells, word H K¹¹ D⁵⁴ C⁴⁰ I²⁹; then three INC
cells with gains above K_TOP, 44 OUTSIDE and 39 EXCLUDED cells to D_EXT
(two EXCLUDED cells lie among the OUTSIDE cells). Fold block
[135/10⁴, 205/10⁴]; the fold-block cells at δ ∈ [0.0146, 0.0165] needed
width 6.25·10⁻⁵ (B13–B16: 1.25·10⁻⁴). The label check of `FAILED.md` W20
withdrew no label. Negative controls: 43 corruptions rejected, 2 soundness
probes OK (`box_B17/logs/negative_tests.log`).

## 6x. Corollary W-U13 (union of thirteen boxes)

`wunion.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15 B16 B17`
(`union/union_B12_B11_B10_B9_B8_B2_B3_B4_B13_B14_B15_B16_B17.json`):
consecutive E_z ranges meet exactly in the faces of §6v and 21541/50000,
the fold enclosures intersect at the new face 21541/50000 in
[5.192306531531, 5.192306536519], and over U₁₃ = [2/5, 23/50] ×
[429/1000, 43087/100000]

| quantity | certified enclosure (uniform over U₁₃) |
|---|---|
| fold surface κ_F | [5.192245168379, 5.192306905355] |
| dκ_F/dE_z | [0.005967643314, 0.061404848795] |
| separation κ_H − κ_F | [7.86953593·10⁻⁷, 6.25239279·10⁻⁵] |
| separation e_H − e_F | [8.02266305001·10⁻⁷, 6.37179069250·10⁻⁵] |
| e_F | [5.29128735507, 5.29339598125] |

Negative controls `negative_tests_union.py B12 B11 B10 B9 B8 B2 B3 B4 B13
B14 B15 B16 B17`: 78 corruptions, all rejected.

## 6y. Theorem W18 (box B18)

B18 = [2/5, 23/50] × [43087/100000, 43091/100000] = [2/5, 23/50] ×
[0.43087, 0.43091], adjacent to B17 toward the Bautin width (relative width
≈ 0.17), κ-slab [K_LO, K_TOP] = [51923051/10⁷, 1622597/312500] =
[5.1923051, 5.1923104], default chart top D_EXT = 0.0721411248721. The
classification table of §3 holds verbatim for every width in B18 and every
κ in this slab (WIDTHS.md §7za).

| quantity | certified enclosure (uniform over B18) |
|---|---|
| fold surface κ_F(E_y, E_z) | [5.192306902055, 5.192307149494] |
| separation κ_H − κ_F | [5.42814058·10⁻⁷, 7.90252594·10⁻⁷] |
| separation e_H − e_F | [5.53382007834·10⁻⁷, 8.05644706247·10⁻⁷] |
| e_F, e_H | [5.29339499021, 5.29344011848], [5.29339578742, 5.29344066983] |
| dκ_F/dE_z | [0.004968285947, 0.007392491223] |
| de_F/dE_z | [1.10448602388, 1.10765421564] |
| de_H/dE_z | [1.09942117891, 1.10011785292] |
| d(e_H − e_F)/dE_z | [−0.00823303670412, −0.00436817097575] |
| fold scale δ_F | [133909/10⁷, 162659/10⁷] |
| e-slab at width E_z | lower end ∈ [5.29339314247, 5.29343803232], upper end ∈ [5.29339854414, 5.29344342654] |

Margins (uniform over B18, `box_B18/margins.json`, run cells only; label
inequalities as re-derived by the exact assembly, WIDTHS.md §7t): DEC slope
≤ −2.41·10⁻⁷; CONCAVE h″ ≤ −0.00377; INC slope ≥ 1.82·10⁻⁶; h″ ≥ 1.98·10⁻⁴
on the fold block (42 cells); h″ ∈ [−0.0208, −0.00437] on the Hopf cell;
run-end gain ≥ K_TOP + 5.77·10⁻⁸; fold value ≥ K_LO + 1.80·10⁻⁶;
det B̃ ≥ 0.2626; tr DP ≥ 0.3608, det DP ≤ 0.5647; OUTSIDE gains
≥ 5.1923106155 = K_TOP + 2.15·10⁻⁷. The fold enclosure fills 0.31–0.46 of
the separation.

| ledger | entries | outcome | cost |
|---|---|---|---|
| `box_B18/hopf_surface.json` | Arb | W_HOPF_SURFACE_PASS | 1 s |
| `box_B18/cone_part{0,1}of2.jsonl` | 2 κ sub-slabs, 299 knots per side | all PASS, W_CONE_PARTS_PASS | 159 s wall in all |
| `box_B18/exterior_ledger.json` | 494 strips (151 OPEN records halved) | all EXCLUDED | 2.69 CPU-h (2430 s wall) |
| `box_B18/cells_ledger.json`, [Y_B, 7.927858875128] | 511 cells (334 OPEN records halved) | all EXCLUDED | 1.33 CPU-h (1208 s wall) |
| `box_B18/chart_ledger.json`, [0, 0.0721411248721] | 231 cells (69 OPEN records halved, four rounds) | CONCAVE0 1, CONCAVE 10, DEC 60, CONVEX 42, INC 32, OUTSIDE 43, EXCLUDED 43 | 12.47 CPU-h (11353 s wall, 4 workers) |
| `box_B18/joins.json` | 187 joins | all certified | 1190 s wall |
| `box_B18/floquet.json` | 74 chart boxes | all tr > 0, det < 1 | 17 s |
| `box_B18/assembly.json` | exact assembly | W_ASSEMBLY_PASS | < 1 s |

Run: [0, 0.0280000000001], 142 cells, word H K¹⁰ D⁶⁰ C⁴² I²⁹; then three INC
cells with gains above K_TOP, 43 OUTSIDE and 43 EXCLUDED cells to D_EXT.
Fold block [120/10⁴, 190/10⁴]; as in B17 the fold-block cells next to the
fold needed width 6.25·10⁻⁵, and the DEC cells needed halvings out to
δ ≈ 0.0103 (B17: 0.0063). The label check of `FAILED.md` W20 withdrew no
label. Negative controls: 43 corruptions rejected, 2 soundness probes OK
(`box_B18/logs/negative_tests.log`).

## 6z. Corollary W-U14 (union of fourteen boxes)

`wunion.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15 B16 B17 B18`
(`union/union_B12_B11_B10_B9_B8_B2_B3_B4_B13_B14_B15_B16_B17_B18.json`):
consecutive E_z ranges meet exactly in the faces of §6x and 43087/100000,
the fold enclosures intersect at the new face 43087/100000 in
[5.192306902055, 5.192306905355], and over U₁₄ = [2/5, 23/50] ×
[429/1000, 43091/100000]

| quantity | certified enclosure (uniform over U₁₄) |
|---|---|
| fold surface κ_F | [5.192245168379, 5.192307149494] |
| dκ_F/dE_z | [0.004968285947, 0.061404848795] |
| separation κ_H − κ_F | [5.42814058·10⁻⁷, 6.25239279·10⁻⁵] |
| separation e_H − e_F | [5.53382007834·10⁻⁷, 6.37179069250·10⁻⁵] |
| e_F | [5.29128735507, 5.29344011848] |

Negative controls `negative_tests_union.py B12 B11 B10 B9 B8 B2 B3 B4 B13
B14 B15 B16 B17 B18`: 84 corruptions, all rejected.

## 6za. Theorem W19 (box B19)

B19 = [2/5, 23/50] × [43091/100000, 21547/50000] = [2/5, 23/50] ×
[0.43091, 0.43094], adjacent to B18 toward the Bautin width (relative width
≈ 0.15), κ-slab [K_LO, K_TOP] = [51923053/10⁷, 1622597/312500] =
[5.1923053, 5.1923104], default chart top D_EXT = 0.0721411248721. The
classification table of §3 holds verbatim for every width in B19 and every
κ in this slab (WIDTHS.md §7zc).

| quantity | certified enclosure (uniform over B19) |
|---|---|
| fold surface κ_F(E_y, E_z) | [5.192307148127, 5.192307302827] |
| separation κ_H − κ_F | [3.89481476·10⁻⁷, 5.44180607·10⁻⁷] |
| separation e_H − e_F | [3.97067529344·10⁻⁷, 5.54783309452·10⁻⁷] |
| e_F, e_H | [5.29343932862, 5.29347316181], [5.29343987996, 5.29347356414] |
| dκ_F/dE_z | [0.004266181816, 0.005981715151] |
| de_F/dE_z | [1.10410142044, 1.10637301824] |
| de_H/dE_z | [1.09975226222, 1.10027483852] |
| d(e_H − e_F)/dE_z | [−0.00662075599764, −0.00382658194208] |
| fold scale δ_F | [123909/10⁷, 146409/10⁷] |
| e-slab at width E_z | lower end ∈ [5.29343744362, 5.29347112780], upper end ∈ [5.29344264413, 5.29347632086] |

Margins (uniform over B19, `box_B19/margins.json`, run cells only; label
inequalities as re-derived by the exact assembly, WIDTHS.md §7t): DEC slope
≤ −1.23·10⁻⁷; CONCAVE h″ ≤ −0.00404; INC slope ≥ 6.05·10⁻⁷; h″ ≥ 0.00305
on the fold block (36 cells); h″ ∈ [−0.0181, −0.00304] on the Hopf cell;
run-end gain ≥ K_TOP + 1.65·10⁻⁷; fold value ≥ K_LO + 1.84·10⁻⁶;
det B̃ ≥ 0.2626; tr DP ≥ 0.2853, det DP ≤ 0.6282; OUTSIDE gains
≥ 5.1923106813 = K_TOP + 2.81·10⁻⁷. The fold enclosure fills 0.28–0.40 of
the separation.

| ledger | entries | outcome | cost |
|---|---|---|---|
| `box_B19/hopf_surface.json` | Arb | W_HOPF_SURFACE_PASS | 1 s |
| `box_B19/cone_part{0,1}of2.jsonl` | 2 κ sub-slabs, 299 knots per side | all PASS, W_CONE_PARTS_PASS | 138 s wall in all |
| `box_B19/exterior_ledger.json` | 497 strips (154 OPEN records halved) | all EXCLUDED | 2.03 CPU-h (1830 s wall) |
| `box_B19/cells_ledger.json`, [Y_B, 7.927858875128] | 542 cells (365 OPEN records halved) | all EXCLUDED | 1.17 CPU-h (1058 s wall) |
| `box_B19/chart_ledger.json`, [0, 0.0721411248721] | 229 cells (67 OPEN records halved) | CONCAVE0 1, CONCAVE 8, DEC 61, CONVEX 36, INC 35, OUTSIDE 43, EXCLUDED 45 | 10.63 CPU-h (9682 s wall, 4 workers) |
| `box_B19/joins.json` | 183 joins | all certified | 1216 s wall |
| `box_B19/floquet.json` | 71 chart boxes | all tr > 0, det < 1 | 18 s |
| `box_B19/assembly.json` | exact assembly | W_ASSEMBLY_PASS | < 1 s |

Run: [0, 0.0270000000001], 138 cells, word H K⁸ D⁶¹ C³⁶ I³²; then three INC
cells with gains above K_TOP, 43 OUTSIDE and 45 EXCLUDED cells to D_EXT.
Fold block [105/10⁴, 175/10⁴]; every fold-block cell has width
6.25·10⁻⁵, and the DEC cells needed halvings out to δ ≈ 0.0093. The label
check of `FAILED.md` W20 withdrew no label. Negative controls: 43
corruptions rejected, 2 soundness probes OK
(`box_B19/logs/negative_tests.log`).

## 6zb. Corollary W-U15 (union of fifteen boxes)

`wunion.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15 B16 B17 B18 B19`
(`union/union_B12_B11_B10_B9_B8_B2_B3_B4_B13_B14_B15_B16_B17_B18_B19.json`):
consecutive E_z ranges meet exactly in the faces of §6z and 43091/100000,
the fold enclosures intersect at the new face 43091/100000 in
[5.192307148127, 5.192307149494], and over U₁₅ = [2/5, 23/50] ×
[429/1000, 21547/50000]

| quantity | certified enclosure (uniform over U₁₅) |
|---|---|
| fold surface κ_F | [5.192245168379, 5.192307302827] |
| dκ_F/dE_z | [0.004266181816, 0.061404848795] |
| separation κ_H − κ_F | [3.89481476·10⁻⁷, 6.25239279·10⁻⁵] |
| separation e_H − e_F | [3.97067529344·10⁻⁷, 6.37179069250·10⁻⁵] |
| e_F | [5.29128735507, 5.29347316181] |

Negative controls `negative_tests_union.py B12 B11 B10 B9 B8 B2 B3 B4 B13
B14 B15 B16 B17 B18 B19`: 90 corruptions, all rejected.

## 6zc. Theorem W20 (box B20)

B20 = [2/5, 23/50] × [21547/50000, 43097/100000] = [2/5, 23/50] ×
[0.43094, 0.43097], adjacent to B19 toward the Bautin width (relative width
≈ 0.18), κ-slab [K_LO, K_TOP] = [51923055/10⁷, 1622597/312500] =
[5.1923055, 5.1923104], default chart top D_EXT = 0.0721411248721. The
classification table of §3 holds verbatim for every width in B20 and every
κ in this slab (WIDTHS.md §7ze).

| quantity | certified enclosure (uniform over B20) |
|---|---|
| fold surface κ_F(E_y, E_z) | [5.192307301624, 5.192307430826] |
| separation κ_H − κ_F | [2.61481919·10⁻⁷, 3.90683124·10⁻⁷] |
| separation e_H − e_F | [2.66576546861·10⁻⁷, 3.98297596877·10⁻⁷] |
| e_F, e_H | [5.29347249115, 5.29350630199], [5.29347288603, 5.29350657021] |
| dκ_F/dE_z | [0.003459331177, 0.005118254515] |
| de_F/dE_z | [1.10348807018, 1.10570199200] |
| de_H/dE_z | [1.09996142237, 1.10048403965] |
| d(e_H − e_F)/dE_z | [−0.00574056960255, −0.00300403055368] |
| fold scale δ_F | [111409/10⁷, 135159/10⁷] |
| e-slab at width E_z | lower end ∈ [5.29347065086, 5.29350434249], upper end ∈ [5.29347564275, 5.29350933438] |

Margins (uniform over B20, `box_B20/margins.json`, run cells only; label
inequalities as re-derived by the exact assembly, WIDTHS.md §7t): DEC slope
≤ −5.83·10⁻⁸; CONCAVE h″ ≤ −0.00160; INC slope ≥ 6.46·10⁻⁷; h″ ≥ 1.19·10⁻⁴
on the fold block (38 cells); h″ ∈ [−0.0164, −0.00123] on the Hopf cell;
run-end gain ≥ K_TOP + 7.10·10⁻⁸; fold value ≥ K_LO + 1.80·10⁻⁶;
det B̃ ≥ 0.2626; tr DP ≥ 0.2544, det DP ≤ 0.6559; OUTSIDE gains
≥ 5.1923105043 = K_TOP + 1.04·10⁻⁷. The fold enclosure fills 0.33–0.49 of
the separation.

| ledger | entries | outcome | cost |
|---|---|---|---|
| `box_B20/hopf_surface.json` | Arb | W_HOPF_SURFACE_PASS | 1 s |
| `box_B20/cone_part{0,1}of2.jsonl` | 2 κ sub-slabs, 299 knots per side | all PASS, W_CONE_PARTS_PASS | 152 s wall in all |
| `box_B20/exterior_ledger.json` | 504 strips (161 OPEN records halved) | all EXCLUDED | 2.31 CPU-h (2082 s wall) |
| `box_B20/cells_ledger.json`, [Y_B, 7.927858875128] | 635 cells (458 OPEN records halved) | all EXCLUDED | 1.33 CPU-h (1207 s wall) |
| `box_B20/chart_ledger.json`, [0, 0.0721411248721] | 234 cells (72 OPEN records halved) | CONCAVE0 1, CONCAVE 9, DEC 59, CONVEX 38, INC 37, OUTSIDE 45, EXCLUDED 45 | 11.16 CPU-h (10321 s wall, 4 workers) |
| `box_B20/joins.json` | 188 joins | all certified | 1235 s wall |
| `box_B20/floquet.json` | 75 chart boxes | all tr > 0, det < 1 | 18 s |
| `box_B20/assembly.json` | exact assembly | W_ASSEMBLY_PASS | < 1 s |

Run: [0, 0.0260000000001], 141 cells, word H K⁹ D⁵⁹ C³⁸ I³⁴; then three INC
cells with gains above K_TOP, 45 OUTSIDE and 45 EXCLUDED cells to D_EXT.
Fold block [90/10⁴, 160/10⁴]; every fold-block cell has width 6.25·10⁻⁵.
Every curvature margin is smaller than in B19 (Hopf cell h″ ≤ −0.00123
against −0.00304), as h″(0) ∝ l1 shrinks toward E_B. The label check of
`FAILED.md` W20 withdrew no label. Negative controls: 43 corruptions
rejected, 2 soundness probes OK (`box_B20/logs/negative_tests.log`).

## 6zd. Corollary W-U16 (union of sixteen boxes)

`wunion.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15 B16 B17 B18 B19 B20`
(`union/union_B12_B11_B10_B9_B8_B2_B3_B4_B13_B14_B15_B16_B17_B18_B19_B20.json`):
consecutive E_z ranges meet exactly in the faces of §6zb and 21547/50000,
the fold enclosures intersect at the new face 21547/50000 in
[5.192307301624, 5.192307302827], and over U₁₆ = [2/5, 23/50] ×
[429/1000, 43097/100000]

| quantity | certified enclosure (uniform over U₁₆) |
|---|---|
| fold surface κ_F | [5.192245168379, 5.192307430826] |
| dκ_F/dE_z | [0.003459331177, 0.061404848795] |
| separation κ_H − κ_F | [2.61481919·10⁻⁷, 6.25239279·10⁻⁵] |
| separation e_H − e_F | [2.66576546861·10⁻⁷, 6.37179069250·10⁻⁵] |
| e_F | [5.29128735507, 5.29350630199] |

Negative controls `negative_tests_union.py B12 B11 B10 B9 B8 B2 B3 B4 B13
B14 B15 B16 B17 B18 B19 B20`: 96 corruptions, all rejected.

## 6ze. Theorem W21 (box B21)

B21 = [2/5, 23/50] × [43097/100000, 43099/100000] = [2/5, 23/50] ×
[0.43097, 0.43099], adjacent to B20 toward the Bautin width (relative width
≈ 0.15), κ-slab [K_LO, K_TOP] = [51923056/10⁷, 1622597/312500] =
[5.1923056, 5.1923104], default chart top D_EXT = 0.0721411248721. The
classification table of §3 holds verbatim for every width in B21 and every
κ in this slab (WIDTHS.md §7zg).

| quantity | certified enclosure (uniform over B21) |
|---|---|
| fold surface κ_F(E_y, E_z) | [5.192307430097, 5.192307502086] |
| separation κ_H − κ_F | [1.90222590·10⁻⁷, 2.62210040·10⁻⁷] |
| separation e_H − e_F | [1.93930037539·10⁻⁷, 2.67321658536·10⁻⁷] |
| e_F, e_H | [5.29350573564, 5.29352828121], [5.29350599641, 5.29352847492] |
| dκ_F/dE_z | [0.003028341029, 0.004149372353] |
| de_F/dE_z | [1.10331011501, 1.10480148066] |
| de_H/dE_z | [1.10022280923, 1.10057125987] |
| d(e_H − e_F)/dE_z | [−0.00457867140908, −0.00273885516251] |
| fold scale δ_F | [103909/10⁷, 121409/10⁷] |
| e-slab at width E_z | lower end ∈ [5.29350385810, 5.29352634405], upper end ∈ [5.29350875313, 5.29353123164] |

Margins (uniform over B21, `box_B21/margins.json`, run cells only; label
inequalities as re-derived by the exact assembly, WIDTHS.md §7t): DEC slope
≤ −3.46·10⁻⁸; CONCAVE h″ ≤ −0.00232; INC slope ≥ 8.08·10⁻⁷; h″ ≥ 3.62·10⁻⁵
on the fold block (30 cells); h″ ∈ [−0.0143, −0.000370] on the Hopf cell;
run-end gain ≥ K_TOP + 2.88·10⁻⁷; fold value ≥ K_LO + 1.83·10⁻⁶;
det B̃ ≥ 0.2626; tr DP ≥ 0.1850, det DP ≤ 0.7192; OUTSIDE gains
≥ 5.1923107338 = K_TOP + 3.33·10⁻⁷. The fold enclosure fills 0.27–0.38 of
the separation.

| ledger | entries | outcome | cost |
|---|---|---|---|
| `box_B21/hopf_surface.json` | Arb | W_HOPF_SURFACE_PASS | 1 s |
| `box_B21/cone_part{0,1}of2.jsonl` | 2 κ sub-slabs, 299 knots per side | all PASS, W_CONE_PARTS_PASS | 140 s wall in all |
| `box_B21/exterior_ledger.json` | 508 strips (165 OPEN records halved) | all EXCLUDED | 2.36 CPU-h (05:09–05:26 and 1129 s wall; container restart in between) |
| `box_B21/cells_ledger.json`, [Y_B, 7.927858875128] | 705 cells (528 OPEN records halved) | all EXCLUDED | 1.92 CPU-h (1742 s wall) |
| `box_B21/chart_ledger.json`, [0, 0.0721411248721] | 227 cells (65 OPEN records halved) | CONCAVE0 1, CONCAVE 6, DEC 59, CONVEX 30, INC 40, OUTSIDE 45, EXCLUDED 46 | 11.98 CPU-h (11061 s wall, 4 workers) |
| `box_B21/joins.json` | 180 joins | all certified | 1381 s wall |
| `box_B21/floquet.json` | 70 chart boxes | all tr > 0, det < 1 | 19 s |
| `box_B21/assembly.json` | exact assembly | W_ASSEMBLY_PASS | < 1 s |

Run: [0, 0.0255000000001], 133 cells, word H K⁶ D⁵⁹ C³⁰ I³⁷; then three INC
cells with gains above K_TOP, 45 OUTSIDE and 46 EXCLUDED cells to D_EXT.
Fold block [80/10⁴, 150/10⁴]; 26 fold-block cells of width 6.25·10⁻⁵ and 4
of width 3.125·10⁻⁵. The label check of `FAILED.md` W20 withdrew one label
(an INC cell beyond the fold, halved into two INC cells). The upper
curvature bound on the Hopf cell [0, 10⁻⁵], −0.00037, is the closest to
zero so far; the half cell [0, 5·10⁻⁶] gives −0.00537 over B21 (diagnostic
run, WIDTHS.md §7zg), and B22 starts with it. Negative controls: 43
corruptions rejected, 2 soundness probes OK
(`box_B21/logs/negative_tests.log`).

## 6zf. Corollary W-U17 (union of seventeen boxes)

`wunion.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15 B16 B17 B18 B19 B20 B21`
(`union/union_B12_B11_B10_B9_B8_B2_B3_B4_B13_B14_B15_B16_B17_B18_B19_B20_B21.json`):
consecutive E_z ranges meet exactly in the faces of §6zd and 43097/100000,
the fold enclosures intersect at the new face 43097/100000 in
[5.192307430097, 5.192307430826], and over U₁₇ = [2/5, 23/50] ×
[429/1000, 43099/100000]

| quantity | certified enclosure (uniform over U₁₇) |
|---|---|
| fold surface κ_F | [5.192245168379, 5.192307502086] |
| dκ_F/dE_z | [0.003028341029, 0.061404848795] |
| separation κ_H − κ_F | [1.90222590·10⁻⁷, 6.25239279·10⁻⁵] |
| separation e_H − e_F | [1.93930037539·10⁻⁷, 6.37179069250·10⁻⁵] |
| e_F | [5.29128735507, 5.29352828121] |

Negative controls `negative_tests_union.py B12 B11 B10 B9 B8 B2 B3 B4 B13
B14 B15 B16 B17 B18 B19 B20 B21`: 102 corruptions, all rejected.

## 6zg. Theorem W22 (box B22)

B22 = [2/5, 23/50] × [43099/100000, 431/1000] = [2/5, 23/50] ×
[0.43099, 0.431], adjacent to B21 at the top of W (relative width ≈ 0.09
toward the Bautin width), κ-slab [K_LO, K_TOP] = [51923057/10⁷,
1622597/312500] = [5.1923057, 5.1923104], default chart top
D_EXT = 0.0721411248721, Hopf cell [0, 5·10⁻⁶] (half of the Hopf cell of
the earlier boxes). The classification table of §3 holds verbatim for every
width in B22 and every κ in this slab (WIDTHS.md §7zi).

| quantity | certified enclosure (uniform over B22) |
|---|---|
| fold surface κ_F(E_y, E_z) | [5.192307501714, 5.192307533511] |
| separation κ_H − κ_F | [1.58797509·10⁻⁷, 1.90593619·10⁻⁷] |
| separation e_H − e_F | [1.61893156739·10⁻⁷, 1.94309521146·10⁻⁷] |
| e_F, e_H | [5.29352792347, 5.29353921121], [5.29352810974, 5.29353937512] |
| dκ_F/dE_z | [0.002840265083, 0.003429297542] |
| de_F/dE_z | [1.10331007410, 1.10408487704] |
| de_H/dE_z | [1.10041447914, 1.10058875383] |
| d(e_H − e_F)/dE_z | [−0.00367039788129, −0.00272132028746] |
| fold scale δ_F | [6299/625000, 110159/10⁷] |
| e-slab at width E_z | lower end ∈ [5.29352608318, 5.29353734856], upper end ∈ [5.29353086645, 5.29354213183] |

Margins (uniform over B22, `box_B22/margins.json`, run cells only; label
inequalities as re-derived by the exact assembly, WIDTHS.md §7t): DEC slope
≤ −3.88·10⁻⁸; CONCAVE h″ ≤ −0.00249; INC slope ≥ 4.93·10⁻⁸; h″ ≥ 1.24·10⁻⁴
on the fold block (15 cells); h″ ∈ [−0.00791, −0.00500] on the Hopf cell;
run-end gain ≥ K_TOP + 1.77·10⁻⁷; fold value ≥ K_LO + 1.80·10⁻⁶;
det B̃ ≥ 0.2627; tr DP ≥ 0.1000, det DP ≤ 0.7991; OUTSIDE gains
≥ 5.1923104034 = K_TOP + 3.48·10⁻⁹. The fold enclosure fills 0.17–0.20 of
the separation.

| ledger | entries | outcome | cost |
|---|---|---|---|
| `box_B22/hopf_surface.json` | Arb | W_HOPF_SURFACE_PASS | < 1 s |
| `box_B22/cone_part{0,1}of2.jsonl` | 2 κ sub-slabs, 299 knots per side | all PASS, W_CONE_PARTS_PASS | 170 s wall in all |
| `box_B22/exterior_ledger.json` | 508 strips (165 OPEN records halved) | all EXCLUDED | 2.96 CPU-h (2669 s wall) |
| `box_B22/cells_ledger.json`, [Y_B, 7.927858875128] | 759 cells (582 OPEN records halved) | all EXCLUDED | 2.11 CPU-h (1914 s wall) |
| `box_B22/chart_ledger.json`, [0, 0.0721411248721] | 216 cells (53 OPEN records halved) | CONCAVE0 1, CONCAVE 3, DEC 63, CONVEX 15, INC 41, OUTSIDE 46, EXCLUDED 47 | 11.02 CPU-h (10045 s wall, 4 workers) |
| `box_B22/joins.json` | 168 joins | all certified | 1406 s wall |
| `box_B22/floquet.json` | 56 chart boxes | all tr > 0, det < 1 | 15 s |
| `box_B22/assembly.json` | exact assembly | W_ASSEMBLY_PASS | < 1 s |

Run: [0, 0.0247659], 120 cells, word H K³ D⁶³ C¹⁵ I³⁸; then one OUTSIDE
cell, three INC cells with gains above K_TOP, 45 OUTSIDE and 47 EXCLUDED
cells to D_EXT. Fold block [75/10⁴, 140/10⁴]; all 15 fold-block cells
of width 6.25·10⁻⁵. No label was withdrawn by the check of `FAILED.md` W20.
The OUTSIDE margin, 3.48·10⁻⁹, is that of the first cell after the run,
which starts just past the point where the branch gain crosses K_TOP.
Negative controls: 43 corruptions rejected, 2 soundness probes OK
(`box_B22/logs/negative_tests.log`).

## 6zh. Corollary W-U18 (union of eighteen boxes: the Proposition W box)

`wunion.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15 B16 B17 B18 B19 B20 B21 B22`
(`union/union_B12_B11_B10_B9_B8_B2_B3_B4_B13_B14_B15_B16_B17_B18_B19_B20_B21_B22.json`):
consecutive E_z ranges meet exactly in the faces of §6zf and 43099/100000,
the fold enclosures intersect at the new face 43099/100000 in
[5.192307501714, 5.192307502086], and over U₁₈ = [2/5, 23/50] ×
[429/1000, 431/1000] = W

| quantity | certified enclosure (uniform over W) |
|---|---|
| fold surface κ_F | [5.192245168379, 5.192307533511] |
| dκ_F/dE_z | [0.002840265083, 0.061404848795] |
| separation κ_H − κ_F | [1.58797509·10⁻⁷, 6.25239279·10⁻⁵] |
| separation e_H − e_F | [1.61893156739·10⁻⁷, 6.37179069250·10⁻⁵] |
| e_F | [5.29128735507, 5.29353921121] |

Negative controls `negative_tests_union.py B12 B11 B10 B9 B8 B2 B3 B4 B13
B14 B15 B16 B17 B18 B19 B20 B21 B22`: 108 corruptions, all rejected.

## 6zi. Theorem W23 (box B23)

B23 = [2/5, 23/50] × [431/1000, 86203/200000] = [2/5, 23/50] ×
[0.431, 0.431015], the first box above W (relative width ≈ 0.14 toward
the Bautin width), κ-slab [K_LO, K_TOP] = [25961529/5000000,
1622597/312500] = [5.1923058, 5.1923104], default chart top
D_EXT = 0.0721411248721, Hopf cell [0, 5·10⁻⁶]. The Hopf points over B23
are nondegenerate by Proposition W-ext (WIDTHS.md §7zk). The
classification table of §3 holds verbatim for every width in B23 and every
κ in this slab (WIDTHS.md §7zl).

| quantity | certified enclosure (uniform over B23) |
|---|---|
| fold surface κ_F(E_y, E_z) | [5.192307532971, 5.192307575244] |
| separation κ_H − κ_F | [1.17063722·10⁻⁷, 1.59336550·10⁻⁷] |
| separation e_H − e_F | [1.19346045633·10⁻⁷, 1.62443558194·10⁻⁷] |
| e_F, e_H | [5.29353890563, 5.29355580365], [5.29353906209, 5.29355593776] |
| dκ_F/dE_z | [0.002383746459, 0.003205061639] |
| de_F/dE_z | [1.10288829159, 1.10398701862] |
| de_H/dE_z | [1.10045810415, 1.10071948358] |
| d(e_H − e_F)/dE_z | [−0.00352891444530, −0.00216880803234] |
| fold scale δ_F | [46017/5000000, 106409/10⁷] |
| e-slab at width E_z | lower end ∈ [5.29353713239, 5.29355400806], upper end ∈ [5.29354181880, 5.29355869448] |

Margins (uniform over B23, `box_B23/margins.json`, run cells only; label
inequalities as re-derived by the exact assembly, WIDTHS.md §7t): DEC slope
≤ −3.21·10⁻⁸; CONCAVE h″ ≤ −0.00128; INC slope ≥ 3.45·10⁻⁸; h″ ≥ 1.88·10⁻⁴
on the fold block (36 cells); h″ ∈ [−0.00743, −0.00403] on the Hopf cell;
run-end gain ≥ K_TOP + 4.46·10⁻⁸; fold value ≥ K_LO + 1.73·10⁻⁶;
det B̃ ≥ 0.2627; tr DP ≥ 0.0992, det DP ≤ 0.8000; OUTSIDE gains
≥ 5.1923105538 = K_TOP + 1.53·10⁻⁷. The fold enclosure fills 0.27–0.36 of
the separation.

| ledger | entries | outcome | cost |
|---|---|---|---|
| `box_B23/hopf_surface.json` | Arb | W_HOPF_SURFACE_PASS | < 1 s |
| `box_B23/cone_part{0,1}of2.jsonl` | 2 κ sub-slabs, 299 knots per side | all PASS, W_CONE_PARTS_PASS | 180 s wall in all |
| `box_B23/exterior_ledger.json` | 513 strips (170 OPEN records halved) | all EXCLUDED | 2.63 CPU-h (2376 s wall) |
| `box_B23/cells_ledger.json`, [Y_B, 7.927858875128] | 774 cells (597 OPEN records halved) | all EXCLUDED | 2.13 CPU-h (1928 s wall) |
| `box_B23/chart_ledger.json`, [0, 0.0721411248721] | 239 cells (76 OPEN records halved) | CONCAVE0 1, CONCAVE 6, DEC 60, CONVEX 36, INC 42, OUTSIDE 47, EXCLUDED 47 | 14.32 CPU-h (about 3.6 h wall in two runs, 4 workers) |
| `box_B23/joins.json` | 191 joins | all certified | 1573 s wall |
| `box_B23/floquet.json` | 78 chart boxes | all tr > 0, det < 1 | 24 s |
| `box_B23/assembly.json` | exact assembly | W_ASSEMBLY_PASS | < 1 s |

Run: [0, 0.0242659], 142 cells, word H K⁶ D⁶⁰ C³⁶ I³⁹; then one INC, one
OUTSIDE and two INC cells with gains above K_TOP, 46 OUTSIDE and 47
EXCLUDED cells to D_EXT. The initial chart grid is that of B22 (its fold
block lies below 25/1000 and refines nothing, `FAILED.md` W24); the
halvings brought the 36 CONVEX cells to widths 6.25·10⁻⁵ (10 cells) and
3.125·10⁻⁵ (26 cells). No label was withdrawn by the check of `FAILED.md`
W20. The chart stage was interrupted by a restart of the computing
container at about 03:00 UTC and resumed from its 88 written records.
Negative controls: 43 corruptions rejected, 2 soundness probes OK
(`box_B23/logs/negative_tests.log`).

## 6zj. Corollary W-U19 (union of nineteen boxes: W and B23)

`wunion.py B12 B11 B10 B9 B8 B2 B3 B4 B13 B14 B15 B16 B17 B18 B19 B20 B21 B22 B23`
(`union/union_B12_B11_B10_B9_B8_B2_B3_B4_B13_B14_B15_B16_B17_B18_B19_B20_B21_B22_B23.json`):
the fold enclosures of B22 and B23 intersect at the face 431/1000 in
[5.192307532971, 5.192307533511], and over U₁₉ = [2/5, 23/50] ×
[429/1000, 86203/200000]

| quantity | certified enclosure (uniform over U₁₉) |
|---|---|
| fold surface κ_F | [5.192245168379, 5.192307575244] |
| dκ_F/dE_z | [0.002383746459, 0.061404848795] |
| separation κ_H − κ_F | [1.17063722·10⁻⁷, 6.25239279·10⁻⁵] |
| separation e_H − e_F | [1.19346045633·10⁻⁷, 6.37179069250·10⁻⁵] |
| e_F | [5.29128735507, 5.29355580365] |

Negative controls `negative_tests_union.py` on the same list: 114
corruptions, all rejected.

## 6zk. Theorem W24 (box B24)

B24 = [2/5, 23/50] × [86203/200000, 107757/250000] = [2/5, 23/50] ×
[0.431015, 0.431028] (relative width ≈ 0.14 toward the Bautin width),
κ-slab [K_LO, K_TOP] = [25961529/5000000, 1622597/312500] = [5.1923058,
5.1923104], default chart top D_EXT = 0.0721411248721, Hopf cell
[0, 5·10⁻⁶], initial chart grid refined from the B23 leaf widths
(`FAILED.md` W24). The classification table of §3 holds verbatim for every
width in B24 and every κ in this slab (WIDTHS.md §7zn).

| quantity | certified enclosure (uniform over B24) |
|---|---|
| fold surface κ_F(E_y, E_z) | [5.192307574959, 5.192307606296] |
| separation κ_H − κ_F | [8.60118909·10⁻⁸, 1.17348653·10⁻⁷] |
| separation e_H − e_F | [8.76890882869·10⁻⁸, 1.19637233658·10⁻⁷] |
| e_F, e_H | [5.29355546827, 5.29357013112], [5.29355559493, 5.29357022052] |
| dκ_F/dE_z | [0.002044756468, 0.002777209978] |
| de_F/dE_z | [1.10265775275, 1.10363104645] |
| de_H/dE_z | [1.10057315043, 1.10079969281] |
| d(e_H − e_F)/dE_z | [−0.00305789600046, −0.00185805996351] |
| fold scale δ_F | [85159/10⁷, 98909/10⁷] |
| e-slab at width E_z | lower end ∈ [5.29355366523, 5.29356829827], upper end ∈ [5.29355835164, 5.29357298469] |

Margins (uniform over B24, `box_B24/margins.json`, run cells only; label
inequalities as re-derived by the exact assembly, WIDTHS.md §7t): DEC slope
≤ −4.30·10⁻⁸; CONCAVE h″ ≤ −5.81·10⁻⁴; INC slope ≥ 4.17·10⁻⁷; h″ ≥
1.66·10⁻⁴ on the fold block (41 cells); h″ ∈ [−0.00653, −0.00330] on the
Hopf cell; run-end gain ≥ K_TOP + 2.82·10⁻⁷; fold value ≥ K_LO +
1.77·10⁻⁶; det B̃ ≥ 0.2627; tr DP ≥ 0.0483, det DP ≤ 0.8492; OUTSIDE gains
≥ 5.1923104693 = K_TOP + 6.93·10⁻⁸. The fold enclosure fills 0.27–0.36 of
the separation.

| ledger | entries | outcome | cost |
|---|---|---|---|
| `box_B24/hopf_surface.json` | Arb | W_HOPF_SURFACE_PASS | < 1 s |
| `box_B24/cone_part{0,1}of2.jsonl` | 2 κ sub-slabs, 299 knots per side | all PASS, W_CONE_PARTS_PASS | 181 s wall in all |
| `box_B24/exterior_ledger.json` | 517 strips (174 OPEN records halved) | all EXCLUDED | 3.19 CPU-h (2884 s wall) |
| `box_B24/cells_ledger.json`, [Y_B, 7.927858875128] | 823 cells (646 OPEN records halved) | all EXCLUDED | 2.44 CPU-h (2217 s wall) |
| `box_B24/chart_ledger.json`, [0, 0.0721411248721] | 251 cells (23 OPEN records halved) | CONCAVE0 1, CONCAVE 6, DEC 61, CONVEX 41, INC 47, OUTSIDE 47, EXCLUDED 48 | 12.18 CPU-h (11064 s wall, 4 workers) |
| `box_B24/joins.json` | 202 joins | all certified | 1742 s wall |
| `box_B24/floquet.json` | 88 chart boxes | all tr > 0, det < 1 | 26 s |
| `box_B24/assembly.json` | exact assembly | W_ASSEMBLY_PASS | < 1 s |

Run: [0, 0.0242659], 154 cells, word H K⁶ D⁶¹ C⁴¹ I⁴⁵; then one INC, one
OUTSIDE and one INC cell with gains above K_TOP, 46 OUTSIDE and 48 EXCLUDED
cells to D_EXT. One halving round: 23 OPEN initial cells, all 46 halves
certified; 38 of the 41 CONVEX cells have width 3.125·10⁻⁵. No label was
withdrawn by the check of `FAILED.md` W20. Negative controls: 43
corruptions rejected, 2 soundness probes OK
(`box_B24/logs/negative_tests.log`).

## 6zl. Corollary W-U20 (union of twenty boxes: W, B23 and B24)

`wunion.py B12 … B22 B23 B24`
(`union/union_B12_B11_B10_B9_B8_B2_B3_B4_B13_B14_B15_B16_B17_B18_B19_B20_B21_B22_B23_B24.json`):
the fold enclosures of B23 and B24 intersect at the face 86203/200000 in
[5.192307574959, 5.192307575244], and over U₂₀ = [2/5, 23/50] ×
[429/1000, 107757/250000]

| quantity | certified enclosure (uniform over U₂₀) |
|---|---|
| fold surface κ_F | [5.192245168379, 5.192307606296] |
| dκ_F/dE_z | [0.002044756468, 0.061404848795] |
| separation κ_H − κ_F | [8.60118909·10⁻⁸, 6.25239279·10⁻⁵] |
| separation e_H − e_F | [8.76890882869·10⁻⁸, 6.37179069250·10⁻⁵] |
| e_F | [5.29128735507, 5.29357013112] |

Negative controls `negative_tests_union.py` on the same list: 120
corruptions, all rejected.

## 6zm. Theorem W25 (box B25)

B25 = [2/5, 23/50] × [107757/250000, 431041/1000000] = [2/5, 23/50] ×
[0.431028, 0.431041] (relative width ≈ 0.17 toward the Bautin width),
κ-slab [K_LO, K_TOP] = [51923059/10⁷, 1622597/312500] = [5.1923059,
5.1923104], default chart top D_EXT = 0.0721411248721, Hopf cell
[0, 5·10⁻⁶], initial chart grid refined from the B24 leaf widths. The
classification table of §3 holds verbatim for every width in B25 and every
κ in this slab (WIDTHS.md §7zp).

| quantity | certified enclosure (uniform over B25) |
|---|---|
| fold surface κ_F(E_y, E_z) | [5.192307606099, 5.192307632572] |
| separation κ_H − κ_F | [5.97359072·10⁻⁸, 8.62085866·10⁻⁸] |
| separation e_H − e_F | [6.09008980856·10⁻⁸, 8.78900992785·10⁻⁸] |
| e_F, e_H | [5.29356981809, 5.29358446603], [5.29356990004, 5.29358453309] |
| dκ_F/dE_z | [0.001687318468, 0.002368261334] |
| de_F/dE_z | [1.10238398767, 1.10330478007] |
| de_H/dE_z | [1.10066378116, 1.10089033843] |
| d(e_H − e_F)/dE_z | [−0.00264099889048, −0.00149364926163] |
| fold scale δ_F | [308761/40000000, 91409/10⁷] |
| e-slab at width E_z | lower end ∈ [5.29356807465, 5.29358270025], upper end ∈ [5.29357265676, 5.29358728980] |

Margins (uniform over B25, `box_B25/margins.json`, run cells only; label
inequalities as re-derived by the exact assembly, WIDTHS.md §7t): DEC slope
≤ −7.20·10⁻⁹; CONCAVE h″ ≤ −3.81·10⁻⁵; INC slope ≥ 8.33·10⁻⁸; h″ ≥
4.95·10⁻⁶ on the fold block (47 cells); h″ ∈ [−0.00575, −0.00256] on the
Hopf cell; run-end gain ≥ K_TOP + 1.94·10⁻⁷; fold value ≥ K_LO +
1.70·10⁻⁶; det B̃ ≥ 0.2627; tr DP ≥ 0.0476, det DP ≤ 0.8499; OUTSIDE gains
≥ 5.1923107006 = K_TOP + 3.00·10⁻⁷. The fold enclosure fills 0.31–0.44 of
the separation.

| ledger | entries | outcome | cost |
|---|---|---|---|
| `box_B25/hopf_surface.json` | Arb | W_HOPF_SURFACE_PASS | < 1 s |
| `box_B25/cone_part{0,1}of2.jsonl` | 2 κ sub-slabs | all PASS, W_CONE_PARTS_PASS | 236 s wall in all |
| `box_B25/exterior_ledger.json` | 521 strips (178 OPEN records halved) | all EXCLUDED | 3.81 CPU-h (3444 s wall) |
| `box_B25/cells_ledger.json`, [Y_B, 7.927858875128] | 961 cells (784 OPEN records halved) | all EXCLUDED | 4.33 CPU-h (3925 s wall) |
| `box_B25/chart_ledger.json`, [0, 0.0721411248721] | 270 cells (16 OPEN records halved) | CONCAVE0 1, CONCAVE 6, DEC 67, CONVEX 47, INC 54, OUTSIDE 47, EXCLUDED 48 | 15.40 CPU-h (10503 s wall in two runs, 4 workers) |
| `box_B25/joins.json` | 221 joins | all certified | 2201 s wall |
| `box_B25/floquet.json` | 101 chart boxes, one on two δ-pieces (`FAILED.md` W25) | all tr > 0, det < 1 | 38 s |
| `box_B25/assembly.json` | exact assembly | W_ASSEMBLY_PASS | < 1 s |

Run: [0, 0.0237659], 172 cells, word H K⁶ D⁶⁷ C⁴⁷ I⁵¹; then two INC, one
OUTSIDE and one INC cell with gains above K_TOP, 46 OUTSIDE and 48 EXCLUDED
cells to D_EXT. The chart was interrupted by a restart of the computing
container after 66 records and resumed from them. One label was withdrawn
by the check of `FAILED.md` W20 and recovered by halving. The first
Floquet run failed on one box and was repeated with δ-pieces (`FAILED.md`
W25). Negative controls: 47 corruptions rejected (the 43 of every box and
four for the δ-pieces), 2 soundness probes OK
(`box_B25/logs/negative_tests.log`).

## 6zn. Corollary W-U21 (union of twenty-one boxes: W, B23, B24 and B25)

`wunion.py B12 … B22 B23 B24 B25`
(`union/union_B12_B11_B10_B9_B8_B2_B3_B4_B13_B14_B15_B16_B17_B18_B19_B20_B21_B22_B23_B24_B25.json`):
the fold enclosures of B24 and B25 intersect at the face 107757/250000 in
[5.192307606099, 5.192307606296], and over U₂₁ = [2/5, 23/50] ×
[429/1000, 431041/1000000]

| quantity | certified enclosure (uniform over U₂₁) |
|---|---|
| fold surface κ_F | [5.192245168379, 5.192307632572] |
| dκ_F/dE_z | [0.001687318468, 0.061404848795] |
| separation κ_H − κ_F | [5.97359072·10⁻⁸, 6.25239279·10⁻⁵] |
| separation e_H − e_F | [6.09008980856·10⁻⁸, 6.37179069250·10⁻⁵] |
| e_F | [5.29128735507, 5.29358446603] |

Negative controls `negative_tests_union.py` on the same list: 126
corruptions, all rejected.

## 7. The Proposition W box

Floating-point survey (WIDTHS.md §9, `survey/fold_survey.json`): fold below
Hopf at every sampled width of W, κ_H − κ_F ≈ 14.09 (E_B − E_z)²,
δ_F² ≈ 1.12 (E_B − E_z), E_B ≈ 0.4311067 (Bautin width). Bistability is
was therefore expected throughout W, with separation ≈ 1.6·10⁻⁷ at
E_z = 431/1000. It is certified on all of W: B12 ∪ B11 ∪ B10 ∪ B9 ∪ B8 ∪
B2 ∪ B3 ∪ B4 ∪ B13 ∪ B14 ∪ B15 ∪ B16 ∪ B17 ∪ B18 ∪ B19 ∪ B20 ∪ B21 ∪ B22 =
[2/5, 23/50] × [429/1000, 431/1000] (Corollary W-U18), with
κ_H − κ_F ≥ 1.58797509·10⁻⁷ and e_H − e_F ≥ 1.61893156739·10⁻⁷ uniformly;
the survey values at E_z = 0.431 lie above these bounds. Cost: eighteen
boxes, about 330 CPU-hours (WIDTHS.md §9; the earlier estimate of 14 boxes
and 200 CPU-hours at relative width 0.2 was low, because the boxes near E_B
needed relative widths 0.09–0.18 and finer fold-block cells).

Above W the certified region continues to E_z = 431041/1000000, about
6.6·10⁻⁵ below E_B: B23 ∪ B24 ∪ B25 = [2/5, 23/50] × [431/1000,
431041/1000000] (Theorems W23–W25, Corollary W-U21), with Hopf
nondegeneracy from Proposition W-ext and κ_H − κ_F ≥ 5.97359072·10⁻⁸,
e_H − e_F ≥ 6.09008980856·10⁻⁸ uniformly on U₂₁. Cost: about 21, 20 and
26 CPU-hours (WIDTHS.md §9). The relative widths were 0.14, 0.14 and 0.17;
the fold enclosure keeps its relative position in the separation, as the
self-similar scaling predicts, but in B25 the curvature margins of the
labels (CONCAVE h″ ≤ −3.81·10⁻⁵, fold block h″ ≥ 4.95·10⁻⁶) are of the order
of the enclosure widths at the present cell sizes.

## 8. Verification

* Exact assembly `wassemble.py`: W_ASSEMBLY_PASS on B1, B2, B3, B4 and
  B8–B25; exact composition `wunion.py`: W_UNION_PASS on B2 ∪ B3,
  B2 ∪ B3 ∪ B4 and the unions with B8, B9, B10, B11, B12, B13, B14, B15,
  B16, B17, B18, B19, B20, B21, B22, B23, B24 and B25 added in turn. The
  first assembly of B25 stopped on a Floquet bound of one chart box, which
  holds on two δ-pieces of that box (`FAILED.md` W25). The first assembly of B14 failed on a chart label the cell
  procedure had certified on a stronger bound than the one the assembly
  re-derives from the rounded record; the assembly's rejection was correct
  (`FAILED.md` W20).
* Negative controls `negative_tests_w.py`: 43 ledger corruptions, all
  rejected (41 at `4fd4bd4`, where this report miscounted them as 43; two
  controls for the CONCAVE label were added since), covering exterior, cells, chart labels, slopes and curvatures, Hopf cell,
  Hopf-surface file, run pattern and end, fold value, OUTSIDE gains, Floquet
  bounds and boxes, det B̃, joins inside and beyond the run, gaps, top,
  cone parts of other boxes or sub-slabs), and 2 soundness probes, on each
  box (`box_B1/logs/negative_tests.log`, `box_B2/logs/negative_tests.log`,
  `box_B3/logs/negative_tests.log`, `box_B4/…`, `box_B8/…`, `box_B9/…`,
  `box_B10/…`, `box_B11/…`, `box_B12/…`, `box_B13/…`, `box_B14/…`,
  `box_B15/…`, `box_B16/…`, `box_B17/…`, `box_B18/…`, `box_B19/…`, `box_B20/…`, `box_B21/…`, `box_B22/…`, `box_B23/…`, `box_B24/…`; for `box_B25/…` four more for its Floquet δ-pieces, 47 in all), and 11, 18, 24, 30, 36, 42, 48, 54, 60, 66, 72, 78, 84, 90, 96, 102, 108, 114, 120 and 126 corruptions of
  the unions
  (`union/negative_tests_*.log`).
  The fold-scale probe first used a fixed gain slab chosen below the B1 fold;
  over B2 the fold reaches into that slab and the chart correctly certified a
  cycle there, so the probe now takes its slab below each box's certified
  fold bound (`FAILED.md` W10).
* Self-tests at E_y = E_z = 43/100 (`selftest/`): the width chart reproduces
  two cells of the S2 ledgers (DEC and INC), centre gains agreeing to
  14–16 digits.
* Complete replays (`verify_w.py KIND --all`): run by the workflow
  `.github/workflows/width-box.yml` on every ledger of B1, B2, B3, B4 and
  B8–B25 (chart 6 shards, cells 2, exterior 3, every cone part, joins,
  Floquet, per box) and on the 17 EY43 cells; `nf_ext.json` (Proposition
  W-ext) is recomputed and compared byte for byte; the twenty unions are
  recomposed and compared byte for byte, and `audit_decimals.py` checks
  that every decimal bound quoted in WIDTHS.md, REPORT.md and README.md is
  rounded outward from the exact certificate values (`FAILED.md` W18). CI results are recorded in the pull request, tied to
  the exact head: on `830c4cc` (B1 and B2) the push run 51215761310 and the
  pull-request run 51215768877 passed all 27 jobs each; on `a612bf2` (B1,
  B2, B3 and the union B2 ∪ B3) the push run 51259989783 and the
  pull-request run 51259997813 passed all 39 jobs each; on `c38c449` (B1–B4
  and both unions) the push run 51320179056 and the pull-request run
  51320187807 passed all 51 jobs each; on `38240d3` (B1–B4, B8 and three
  unions) the push run 51422792673 and the pull-request run 51422804678
  passed all 63 jobs each; on `a519f66` (B1–B4, B8, B9 and four unions) the
  push run 51480808582 and the pull-request run 51480818476 passed all 75
  jobs each; on `5911e16` (B1–B4, B8–B10 and five unions) the push run
  51528166081 and the pull-request run 51528173885 passed all 87 jobs each;
  the runs on `c23acc3` were cancelled without a failed job once superseded
  (push run 51574762361: 80 of 99 jobs passed; pull-request run
  51574769801: 64 of 99); on `39b6c4b` (B1–B4, B8–B12 and seven unions) the
  push run 51613510906 and the pull-request run 51613520787 passed all 111
  jobs each; on `ea4cf14` (B1–B4, B8–B13 and eight unions) the B13 job
  failed in both runs at the cone replay step, which still assumed at least
  four cone parts per box (B13 has three; `FAILED.md` W19), after its
  manifest, assembly and negative-control steps had passed; every other
  completed job passed (push run 51660805754: 79 of 123 completed and
  passed; pull-request run 51660812034: 38 of 123), and both runs were
  cancelled at 01:06. The step now requires the number of part files to
  equal the configured number of cone parts. The runs on `53a1db1` (B1–B4,
  B8–B14 and nine unions) were cancelled at 05:57 without a failed job once
  `37af979` superseded that head (push run 51707005987: 97 of 135 jobs
  passed; pull-request run 51707010762: 59 of 135); on `37af979` (B1–B4,
  B8–B15 and ten unions) the push run 51735582047 passed all 147 jobs; its
  pull-request run 51735586869 was cancelled at 10:52 (78 of 147 passed,
  none failed) once `5e73b9c` superseded that head. On `5e73b9c` (B1–B4,
  B8–B16 and eleven unions) the push run 51773398058 passed all 159 jobs;
  its pull-request run 51773403669 was cancelled at 15:32 (41 of 159 passed,
  none failed) once `ce62ee9` superseded that head. On `ce62ee9` (B1–B4,
  B8–B17 and twelve unions) the push run 51807575364 passed all 171 jobs;
  its pull-request run 51807582320 was cancelled at 20:27 (42 of 171 passed,
  none failed) once `a290c2f` superseded that head. On `a290c2f` (B1–B4,
  B8–B18 and thirteen unions) the push run 51843355274 passed all 183
  jobs; its
  pull-request run 51843360608 was cancelled at 00:40 on 26 Dec (15 of 183
  passed, none failed) once `fed6055` superseded that head. On `fed6055`
  (B1–B4, B8–B19 and fourteen unions) the push run 51872240732 passed all
  195 jobs; its pull-request run 51872246651 was cancelled at 05:07 before
  any job had started, once `7b0555c` superseded that head. On `7b0555c`
  (B1–B4, B8–B20 and fifteen unions) the push run 51900766465 was cancelled
  at 10:02 with 25 of 207 jobs passed and none failed, and its
  pull-request run 51900774516 before any job had started, in favour of
  `ecad6d3`. The runs on `01dedfa` (Theorem W21) were cancelled before any
  job had started: its manifest line for the running box B22 did not match
  the committed file (`FAILED.md` W22), corrected in `ecad6d3`. On
  `ecad6d3` (B1–B4, B8–B21 and sixteen unions) the push run 51931881723 was
  started; its pull-request run 51931887168 was cancelled at 14:39 (36 of
  219 jobs passed, none failed) once `a5a0ad4` superseded that head. On
  `a5a0ad4` (B1–B4, B8–B22 and seventeen unions; 231 jobs) the push run
  51962307776 and the pull-request run 51962313585 were cancelled at 14:42
  before any job had started: the two commits after it recorded CI results
  in this report and in CHRONOLOGY.md without updating the manifest
  (`FAILED.md` W23). On `99eea34` (B1–B4, B8–B22 and seventeen unions),
  the commit after them, which carries the manifest of its own contents,
  the push run 51963111190 and the pull-request run 51963116159 passed all
  231 jobs each. The commits after `99eea34` up to the result commit
  `4ca5f94` (B23–B25) are checkpoints marked `[skip ci]`. The CI runs on
  `4ca5f94` (push run 52153787855, pull-request run 52153794073) were
  cancelled at 18:40 on 27 Dec, the Lean job having passed and no job
  having failed, because one CHRONOLOGY.md entry gave a wrong time; the
  commit after it corrects that entry and carries the manifest of its own
  contents, and its CI runs, on the final head, are recorded in the pull
  request.
  Before each push a seeded sample of every ledger kind was
  replayed locally (sampled revalidation, not a complete replay).
* Scope of the exact assembly: inclusions K(U) ⊂ int U and the first-return
  windows are decided in Arb inside the cell procedures and re-established by
  the complete replays; the assembly re-derives labels and bounds from the
  outward-rounded records (`AUDIT.md` A3).

## 9. Formal kernel check

`formal/WLedger.lean` is generated from the B1 ledgers by
`formal/gen_ledger_w.py` and checked by Lean 4.35.0 (core library only; no
`sorry`, `admit`, `axiom` or `native_decide`). Theorems: `ray_chain` (the 609
ray cells tile [Y_L, Y_STAR_W]), `ray_zo`, `tag4_out`, `rayLo_eq`,
`rayHi_eq`, `chart_chain` (the 169 chart cells tile [0, D_EXT]),
`chartHi_eq`, `chart_meets_ray`, `chart_first`, `chart_pat` (tag word
1+ 2+ 3+ (0|4)*), `chart_gOK` (27 tag-4 chart cells with exported gain
enclosures missing the slab). Axioms: at most `propext` and `Quot.sound`
(`box_B1/logs/lean_axioms.log`). `formal/WLedgerB2.lean` (namespace
`Slab.WB2`) states the same theorems for the B2 ledgers: 637 ray cells,
221 chart cells, tag word 1⁸⁷ 2⁶¹ 3³⁶ followed by tags 0 and 4 only
(the CONCAVE cells carry tag 1), 30 tag-4 chart cells; axioms at most
`propext` and `Quot.sound` (`box_B2/logs/lean_axioms.log`).
`formal/WLedgerB3.lean` (namespace `Slab.WB3`) does the same for B3: 669 ray
cells, 229 chart cells, tag word 1⁸² 2⁶⁷ 3³³ followed by tags 4 and 0 only,
34 tag-4 chart cells; axioms at most `propext` and `Quot.sound`
(`box_B3/logs/lean_axioms.log`). `formal/WLedgerB4.lean` (namespace
`Slab.WB4`): 727 ray cells, 228 chart cells, tag word 1⁷⁷ 2⁵⁷ 3³⁷ followed
by tags 4 and 0 only, 36 tag-4 chart cells; axioms at most `propext` and
`Quot.sound` (`box_B4/logs/lean_axioms.log`). `formal/WLedgerB8.lean`
(namespace `Slab.WB8`): 704 ray cells, 233 chart cells, tag word
1¹⁰³ 2⁵⁷ 3⁴⁵ followed by tags 4 and 0 only, 27 tag-4 chart cells; axioms at most
`propext` and `Quot.sound` (`box_B8/logs/lean_axioms.log`).
`formal/WLedgerB9.lean` (namespace `Slab.WB9`): 845 ray cells, 221 chart
cells, tag word 1⁹⁸ 2⁵⁴ 3⁴⁹ followed by tag 4 only, 20 tag-4 chart cells;
axioms at most `propext` and `Quot.sound` (`box_B9/logs/lean_axioms.log`).
`formal/WLedgerB10.lean` (namespace `Slab.WB10`): 890 ray cells, 231 chart
cells, tag word 1¹⁰² 2⁵³ 3⁵⁰ followed by tags 4 and 0 only, 23 tag-4 chart
cells; axioms at most `propext` and `Quot.sound`
(`box_B10/logs/lean_axioms.log`).
`formal/WLedgerB11.lean` (namespace `Slab.WB11`): 540 ray cells, 289 chart
cells, tag word 1¹⁰⁹ 2⁵⁰ 3⁵⁰ followed by tags 4 and 0 only, 19 tag-4 chart
cells; axioms at most `propext` and `Quot.sound`
(`box_B11/logs/lean_axioms.log`).
`formal/WLedgerB12.lean` (namespace `Slab.WB12`): 555 ray cells, 277 chart
cells, tag word 1¹²² 2²⁴ 3⁵⁴ followed by tags 4 and 0 only, 16 tag-4 chart
cells; axioms at most `propext` and `Quot.sound`
(`box_B12/logs/lean_axioms.log`).
`formal/WLedgerB13.lean` (namespace `Slab.WB13`): 783 ray cells, 213 chart
cells, tag word 1⁶⁹ 2⁴⁵ 3³⁴ followed by tags 4 and 0 only, 39 tag-4 chart
cells; axioms at most `propext` and `Quot.sound`
(`box_B13/logs/lean_axioms.log`).
`formal/WLedgerB14.lean` (namespace `Slab.WB14`): 806 ray cells, 214 chart
cells, tag word 1⁶⁷ 2⁴⁰ 3³⁵ followed by tags 4 and 0 only, 42 tag-4 chart
cells; axioms at most `propext` and `Quot.sound`
(`box_B14/logs/lean_axioms.log`).
`formal/WLedgerB15.lean` (namespace `Slab.WB15`): 843 ray cells, 210 chart
cells, tag word 1⁶⁶ 2⁴⁰ 3²⁷ followed by tags 4 and 0 only, 44 tag-4 chart
cells; axioms at most `propext` and `Quot.sound`
(`box_B15/logs/lean_axioms.log`).
`formal/WLedgerB16.lean` (namespace `Slab.WB16`): 911 ray cells, 212 chart
cells, tag word 1⁶⁵ 2³⁷ 3²⁸ followed by tags 4 and 0 only, 46 tag-4 chart
cells; axioms at most `propext` and `Quot.sound`
(`box_B16/logs/lean_axioms.log`).
`formal/WLedgerB17.lean` (namespace `Slab.WB17`): 986 ray cells, 221 chart
cells, tag word 1⁶⁶ 2⁴⁰ 3²⁹ followed by tags 4 and 0 only, 47 tag-4 chart
cells; axioms at most `propext` and `Quot.sound`
(`box_B17/logs/lean_axioms.log`).
`formal/WLedgerB18.lean` (namespace `Slab.WB18`): 1005 ray cells, 231
chart cells, tag word 1⁷¹ 2⁴² 3²⁹ followed by tags 4 and 0 only, 46 tag-4
chart cells; axioms at most `propext` and `Quot.sound`
(`box_B18/logs/lean_axioms.log`).
`formal/WLedgerB19.lean` (namespace `Slab.WB19`): 1039 ray cells, 229
chart cells, tag word 1⁷⁰ 2³⁶ 3³² followed by tags 4 and 0 only, 46 tag-4
chart cells; axioms at most `propext` and `Quot.sound`
(`box_B19/logs/lean_axioms.log`).
`formal/WLedgerB20.lean` (namespace `Slab.WB20`): 1139 ray cells, 234
chart cells, tag word 1⁶⁹ 2³⁸ 3³⁴ followed by tags 4 and 0 only, 48 tag-4
chart cells; axioms at most `propext` and `Quot.sound`
(`box_B20/logs/lean_axioms.log`).
`formal/WLedgerB21.lean` (namespace `Slab.WB21`): 1213 ray cells, 227
chart cells, tag word 1⁶⁶ 2³⁰ 3³⁷ followed by tags 4 and 0 only, 48 tag-4
chart cells; axioms at most `propext` and `Quot.sound`
(`box_B21/logs/lean_axioms.log`).
`formal/WLedgerB22.lean` (namespace `Slab.WB22`): 1267 ray cells, 216
chart cells, tag word 1⁶⁷ 2¹⁵ 3³⁸ followed by tags 4 and 0 only, 49 tag-4
chart cells; axioms at most `propext` and `Quot.sound`
(`box_B22/logs/lean_axioms.log`).
`formal/WLedgerB23.lean` (namespace `Slab.WB23`): 1287 ray cells, 239
chart cells, tag word 1⁶⁷ 2³⁶ 3³⁹ followed by tags 4 and 0 only, 50 tag-4
chart cells; `formal/WLedgerB24.lean` (namespace `Slab.WB24`): 1340 ray
cells, 251 chart cells, tag word 1⁶⁸ 2⁴¹ 3⁴⁵ followed by tags 4 and 0 only,
49 tag-4 chart cells; `formal/WLedgerB25.lean` (namespace `Slab.WB25`):
1482 ray cells, 270 chart cells, tag word 1⁷⁴ 2⁴⁷ 3⁵¹ followed by tags 4
and 0 only, 50 tag-4 chart cells; axioms at most `propext` and
`Quot.sound` (`box_B23/logs/lean_axioms.log`, `box_B24/…`, `box_B25/…`).
The union composition is checked in exact
Python arithmetic, not in Lean. Bookkeeping only; no statement about the
flow is formalised.

## 10. Remaining obligations

1. **Full Proposition W box (CLOSED, COMPUTER-ASSISTED CERTIFIED).**
   Corollary W-U18: the classification holds for every (E_y, E_z) ∈ W =
   [2/5, 23/50] × [429/1000, 431/1000] over the κ-slab of its box, with
   bistability at every width of W (§6zh). This closes the obligation for
   the κ-slabs, not for all gains (item 3).
2. **Widths above W (CLOSED up to 431041/1000000; OPEN above).**
   Corollary W-U21 certifies the classification for E_z ∈ (431/1000,
   431041/1000000] (§6zi–§6zn). Open: E_z ∈ (431041/1000000, E_B] up to
   the Bautin width E_B ≈ 0.4311067, where separation ∝ (E_B − E_z)², fold
   amplitude ∝ (E_B − E_z)^{1/2} and Hopf-cell curvature ∝ E_B − E_z all
   vanish (WIDTHS.md §9). Boxes can continue toward E_B at about 20–26
   CPU-hours each (B23–B25) and about 15 boxes per factor 10 in E_B − E_z
   at ρ ≈ 0.14, so no finite number of them reaches E_B; beyond
   43106/100000 they also need Proposition W-ext extended, and at E_B
   itself the chart fails, because l1 = 0 and the Hopf cell has no sign of
   h″. A two-parameter unfolding of the Bautin point with a rigorous
   remainder bound is needed there (item 4). E_y outside [2/5, 23/50] was
   not attempted.
3. **Gains outside the slabs (OPEN).** Each theorem is uniform only on its
   κ-slab. Below K_LO the absorbing box still applies (Lemma K-mono-W); above
   K_TOP it must be recomputed.
4. **Normal-form remainder (NOT EXECUTED).** The certified fold comes from
   the chart without truncation; a remainder bound for the truncated normal
   form was not attempted.
5. **Continuous dynamics in Lean (out of scope).**

**Strongest obstruction.** Dependency wrapping in the second-order chart
enclosures, now in two directions: the cell width in δ (as in S2) and the
box width in E_z. Tracking E_z as a state (a mean-value column) instead of
an untracked ball is what made B1 possible (`FAILED.md` W2); the remaining
cost is about 10–15 CPU-hours of chart cells per box (B22: 11.0, B25:
15.4), and the boxes must shrink toward the Bautin width, where the chart
method itself ends. In B25 the curvature margins of the labels near
δ = 0 and at the fold (3.81·10⁻⁵ and 4.95·10⁻⁶) have come down to the
widths of the enclosures, so each further box needs finer cells, and the
Bautin point itself needs an analytic reduction rather than more boxes.

## 11. Reproduction

See [README.md](README.md). Every long run resumes from its results file.
