# Failed approaches and obstructions

Each entry records what was tried, the measured failure, and what replaced it. Probe scripts that are not part of any certificate are not committed, except [failed/near_p_probe.py](failed/near_p_probe.py).

1. **Fixed-basis interval transport of DΦ.** A Krawczyk box of radius 1e-8 around either cycle produced a section derivative of width about 3e-5, limiting uniqueness boxes to about 1e-9. Two causes were identified: wrapping in a fixed-basis interval matrix product, and loss of correlation when forming `V·(M0·U0)` instead of `(V·M0)·U0`. Replacing the first with a QR–Lohner representation `A + Q·E`, and fixing the order of the second, gave uniqueness boxes of 1e-8 ([rigorous_return.py](rigorous_return.py)).

2. **Orbital (x-as-time) final stage.** Integrating the last return arc with x as the independent variable, to avoid the return-time window, worked but gave a wider weak-direction derivative (0.0218 against 0.0112 for the time-window method). It was abandoned; the class remains in `rigorous_return.py` (unused).

3. **Tall section boxes.** Boxes covering the whole width of the attractor trace across a y-cell fail the crossing-structure tests ("return speed", "tangency") or blow up. This motivated the comparison-curve localisation ([cone.py](cone.py)).

4. **Comparison pieces of length 1e-4.** A-priori tube failures in backward integration. Pieces of 3e-5 pass everywhere in the inner zones.

5. **Slope offset 1e-3 for every bound.** Some bounds (A+ lower, S− upper, S+ lower) never reached the strict sign pattern by τ* = 3.4. An offset of 2e-3 for those bounds passes (sign at steps 146–148 of 170).

6. **Rescaled chart near the equilibrium.** In the chart q = p + δξ with δ ∈ [0, δ0], the mean-value test is dominated by the section projection: interval evaluation of f_i/f_x over the image box loses the exact homogeneity of the linear return map along rays. Measured for σ-cells of width 1/32 and c-cells of 1/16: G = 5.7e-6, radius 1.26e-3; for 1/512 × 1/16 the radius falls to 1.7e-6 (excluded), but δ0 = 1e-6 already adds radius 2.6e-4 from the δ-interval. The chart cell was replaced by a quadratic Lyapunov ball (§5 of [THEORY.md](THEORY.md)); the same projection effect forces physical cells of relative width about 1/200 near p.

7. **Return-window derivative bound (I + pad·[−1,1])·DΦ_T.** This bound multiplies the full monodromy by Lipschitz·dt. The first-order form DΦ_T + τ·J(tube)(I + pad·U)·DΦ_T, with |τ| ≤ dt, is also rigorous and reduced the cell-test radius by a factor of about 4.6 near p (3.63e-7 → 7.9e-8 for a 1e-5 cell at distance 1e-3).

8. **Floating return times at tiny amplitude.** `scipy` DOP853 with atol 1e-15 gives return times that are inaccurate at amplitudes below about 1e-7. The validated code never uses them as bounds, but they widen the return window. Near p, return times are extrapolated from amplitudes 1e-5 and 2e-5.

9. **Comparison curves far outside the attracting cycle.** For zone A− (y < y_a), backward orbits of curves at distance t ≳ 0.08 reach x = 0 before the strict sign pattern appears (domain failures at τ ≈ 2.5–2.8 for t = 0.099). Below x = 0 the coefficient ∂H/∂y changes sign and the competitive structure of the system is lost, so the comparison lemma cannot be applied there. Enlarging ε to 6e-3 and lowering τ* to 2.56 reaches t = 0.07. This is the quantitative obstruction recorded for the outer region.

10. **Initial cell widths in zone S−.** Cells of relative width 1/24 at 1e-4 to 4e-4 from the saddle failed (radius about 3× the displacement), and three thinning rounds did not rescue them. The driver now stops thinning when the radius exceeds three times the midpoint and splits into ⌈1.3·√(radius/|midpoint|)⌉ parts.

## Stage II (exact global cycle count)

11. **Cell escape across the exit-face ridge** ([failed/escape_cells.py](failed/escape_cells.py)). The first attempt at the exterior zone tried to show that every point of a (y, z)-cell on R leaves the attractor box K′ under the backward flow. On R the backward exit face switches along a curve z_s(y), from z < z_l (below) to x < x_l (above). Examples: z_s(7) ≈ 1.387, z_s(5) ≈ 1.977, and z_s → 15.66 near y = 3.035. A cell that straddles the ridge has points leaving through two different faces, and its validated enclosure stretches across both before either exit is certain. Every such cell failed (`FAIL:h`, step size below 1/800) at every width tried. This is the stretching obstruction. It was replaced by order fences on both sides of the ridge plus a validated first-return test on the thin ribbon between them (Lemma F and the ribbon test of [EXTERIOR.md](EXTERIOR.md)).

12. **Fixed step counts for tall ribbons.** With 320 steps per return, ribbons with z_h ≳ 3 failed with `tangency` at step 0, because the Picard tube cannot hold over one step at return speed about (z+1). The step count now scales as T·4(z_h + 1), and ribbons taller than 1/2 are pre-split.

13. **Escalating the step count on 'return window' failures.** Doubling up to 5792 steps did not help: the return-window failure comes from the y-width of the strip (the return-time spread), not from the integrator. Such strips are now bisected in y straight away.

14. **Fixed padding 2e-3 about the ridge near Y_B.** For y ∈ [7.85, 7.88] the L test failed with this pad, because the ribbon is wider than the return-map contraction can absorb. The pad now scales with the strip width (min(2e-3, width/8)). The strips of width 5e-5 next to Y_B then pass the C0 test.
