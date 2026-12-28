# Chronology (UTC)

Times are taken from commit timestamps, file modification times and run
logs of this directory.

**27 December 2026**

* 18:45 — parent `7f1460ecd69367816411b9e28aff9c8f07852b71` (Theorems W1–W25,
  Corollary W-U21; push run 52154615511 and pull-request run 52154622043,
  267/267 jobs each).

**28 December 2026**

* 10:43 — start of the Bautin phase; branch `research/bautin-unfolding-closure`
  from the parent.
* 11:18 — CAPD library built at the pinned commit
  99f53fd7a6fb9087c9f83f7e1ce15c2fbcc138bb.
* 11:36–11:38 — zone P− cone parts over the Bautin box (first records; see
  13:46).
* 11:38 — `bautin_locate.py`: the closed-form l1 over the E_y ball has one
  transversal zero in N, l2 < 0, regularity (commit `30ebb3a0`); exterior
  strips started.
* 11:44 — s-chart integrator `capd/schart.cpp` compiled.
* ~11:50 — first s-chart test cell: unique zero but useless enclosures
  (`FAILED.md` B2); mean-value form adopted.
* ~12:00 — δ-chart test cell [0, 1/2000] OPEN on a tangency; chain grid
  (`FAILED.md` B3).
* 12:28 — s-chart cell run started (one process, resumable).
* 12:29 — commit `8f634085`: symmetric s-chart, δ-chart driver, cone over
  the box.
* ~12:30–13:20 — δ-chart edge-cell tests near the link (`FAILED.md` B4, B6,
  B7).
* 13:03 — commit `ddbe263f`: point jets at the Bautin bracket, assembly and
  Floquet drivers, exact replay of s-cells.
* 13:19 — exterior strips done (W_EXTERIOR_PASS, 613 strips); physical ray
  cells started.
* 13:30 — clean rebuild of CAPD and the s-chart integrator from
  `capd/build.sh`: the binary is bit-identical (SHA-256 7b384663…ed18).
* 13:35 — commit `9fb04b8e`: E-joins, replays, assembly checks
  (`FAILED.md` B13–B16), hostile controls, Lean generator, union, workflow.
* 13:46 — the cone parts were found to have been computed with the
  registry of the full slab (`FAILED.md` B17); `run_widths.py` corrected,
  both parts recomputed (part 0 done 13:52).
* ~13:54 — physical ray cells stopped: the cells just below the chart top
  could not be certified (OPEN fraction 60 % → 79 % over four rounds,
  `FAILED.md` B18); chart extension 3/100 adopted for the Bautin box.
* 13:59 — cone part 1 done; cone composition check passed.
* 14:01 — physical ray cells done on the shortened ledger: 313 EXCLUDED
  leaves on [Y_B, Y_STAR_W], from the kept records (no new computation).
* 14:03 — δ-chart run started (135 cells, three processes); commit
  `935559db` (checkpoint).
* 14:11–14:12 — hostile controls for the Lean ledger
  (`formal/lean_negative.py`): eight corrupted copies of a generated test
  ledger, each rejected by the kernel; union and locator controls; commit
  `002412e0` (checkpoint).
* 14:14 — independent floating-point check that the s-chart zeros are
  periodic orbits of the original system (`check_orbits_float.py`, nine
  records, relative closing defects ≤ 7.4·10⁻¹¹).
* 14:15 — `bautin_locate.json` recomputed: identical except its run time;
  the CI comparison corrected (`FAILED.md` B19).
* 14:25–14:27 — determinism check of the CI step with the alternative libm
  code path: `GLIBC_TUNABLES=glibc.cpu.hwcaps=-AVX2,-FMA` clears the FMA and
  AVX2 bits of the active CPU features (`ld.so --list-diagnostics`), and two
  recorded s-cells replay identically under it. CAPD's interval exp is its
  own Taylor enclosure with directed rounding; the C library enters only the
  step-size control.
* 14:29–14:39 — Proposition G: the invariant formula for l1 on the Hopf
  surface, written in the slope a and curvature b of the z-gate
  (`l1_structure.py`, Arb; `l1_structure_sym.py`, SymPy). The first two
  evaluations did not certify (`FAILED.md` B20); the mean value form in the
  E_y data and monotone bounds in u certify the global sign. Exact
  idealized coefficients 78√26/1498181485·(1957236, −958723, 80652,
  721215). Commit `e33d0b9e` (checkpoint).
* ~14:47 — G0 added: ω, third eigenvalue and crossing rate on the whole
  E_y range (the crossing rate in closed form, a₂₁(3 − a₂₂)/(4(ω² + (3 − a₂₂)²))).
* 14:51 — the container stopped (the δ-chart at 69 of 135 cells, the
  single-process s-chart at 215 records); both results files intact.
* 15:32 — container restarted; δ-chart (three processes) and s-chart cells
  (one process) resumed from their results files; earlier logs kept as
  `box_BA/logs/bchart_part1.log` and `box_BA/logs/schart_cells_1proc.log`.
* 15:36–15:39 — G5: the idealized Bautin width E_B* (interval Newton on the
  integer equation) and the bound |E_B(E_y) − E_B*| ≤ 5.3·10⁻¹⁵ on
  (0, 23/50]; the remark that the zero set of l1 does not depend on p_y.
* 15:43–15:45 — exact algebra of the idealized Hopf data in Lean
  (`formal/HopfIdeal.lean`: characteristic polynomial, Hopf gain, crossing
  rate) with two corruptions rejected by the kernel.
* 15:45–15:49 — Corollary G (`bautin_curve.py`): l2 ≤ −1.0096749 and
  dl1/dE_z ≤ −3.3225141 along the whole Bautin curve, E_y ∈ (0, 23/50]; the
  first version of its hostile bracket control was not rejected (the plain
  ball enclosure of l1 on a bracket of width 10⁻⁹ contains 0); the check now
  uses the mean value form of l1, and both controls are rejected; commit
  `3c673839` (checkpoint; this entry's times were first written wrongly as
  15:46–15:48 and 15:50–15:56 and corrected from the commit and file times).
* 15:52–15:56 — mechanism figure of Proposition G (`fig_bautin_mechanism.png`),
  with the rigorous bound 2.7·10⁻¹² on the deviation of the system's l1 from
  the plotted closed form; acceptance entries for Proposition G, Corollary G
  and the Lean Hopf algebra.
* 15:57–16:02 — Theorem BA-G (BAUTIN.md §11a): the global-attractor and basin
  classification of Stage II (Theorem G) transferred to the whole Bautin box,
  using that (F1) and (F2) hold for all positive parameters and the counts,
  Floquet types and equilibrium type of Theorem BA; new argument for the
  one-cycle regime above the Hopf surface (invariance of domain on W^u(p)
  and the Butler–McGehee lemma); the Hopf surface below the Bautin curve is
  excluded; commit `f4c74d10` (checkpoint; the end time was first written
  ahead of the clock as 16:10 and corrected from the commit time).
* 16:05–16:08 — Theorem BA-G item 3 extended to the Hopf surface below the
  Bautin curve: Lemma P (topological normal form at p from the
  Hartman–Grobman theorem, resp. the reduction principle with l1 > 0) and an
  entry-face argument in its coordinates replace the hyperbolic
  Butler–McGehee lemma; only the fold surface keeps a limit-set statement.

