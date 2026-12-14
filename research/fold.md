# A physical fold of cycles at common width 43/100

Computer-assisted local result, pending independent review. At gain
5.29242459657590115242906477119 (absolute error below 2 × 10⁻²⁸)
there is a nondegenerate saddle-node of periodic orbits with period
16.03512641982357050861335871059 (same error). This establishes a local fold, not a continuation proof connecting it to the previously enclosed pair.

Run python3 research/fold_check.py with python-flint 0.9.0. See [log](fold.log). The separate fold.py main routine only finds seeds. The verifier uses the [existing validated flow](two-cycle.md) with 40 Taylor terms, 320 steps, 192 bits and the same rational width. The copied step loop records each tube and adapted transition. The four unknowns in order are section y,z, time T and gain e. Write R for final state minus initial state (1/2,y,z), A for its first three derivative columns and G=(R,det A). The time column is the final velocity. The code evaluates G at the indicated dyadic center and eight nearby points. All norms below are maximum or induced row sum unless stated otherwise.

## Error budget for the numerical derivative

Here are explicit analytical bounds justifying the 10⁻⁸ inflation in fold_check.py. Rescale time to the fixed center interval [0,T0], multiplying the field by T/T0. Work on the complex polydisc of radius 10⁻⁹ in the four inputs. The real center orbit stays within (.02,.05,.08) of (.5,8,1). Its linear transition between arbitrary ordered times has norm below 16: the code checks every grid product below 4 in physical coordinates, and partial steps cost less than 2 each by the tube Jacobian test.

Within complex distance 10⁻⁵ of this orbit the unscaled field has norm below 2, gain derivative below 1, state Jacobian below 15, state Hessian bilinear norm below 100, and mixed state-gain derivative below 3. To check, use
$u=\exp(-2z/0.43)$ or the same with y. Then $|u|<0.015$, $|\tanh|<1.031$, and the first two gate derivatives have moduli below 0.15 and 0.73 from $4|u|/(0.43(1-|u|)^2)$ and $2|\tanh||\tanh'|/0.43$. For y use $|u|<10^{-15}$. The entropy velocity has modulus below .04 by expanding about (.5,8), gradient row sum below 1.4 and Hessian norm below 1.01. Product differentiation gives the stated loose bounds.

Variation of constants relative to the real center linearization now bounds the displacement up to any first exit by
$16[10^{-9}+17(2\cdot10^{-9}+50\cdot10^{-10})]< 2\cdot10^{-6}$.
Here the forcing includes time scaling and gain change at the perturbed state. This closes the tube and gives holomorphic dependence throughout the disc by local analytic ODE dependence and continuation. The rescaled Jacobian perturbation is below .000201. Duhamel and Gronwall give transition norm at most $16\exp(16\cdot17\cdot .000201)<17$. Hence each entry of A is below 18 and every component of G below 40000 by determinant expansion.

Cauchy bounds each multivariate Taylor coefficient of degree n by $40000/(10^{-9})^n$. The centered quotient with h=10⁻²⁴ has entrywise error at most $4\cdot10^{13}(10^{-15})^2/(1-10^{-30})$. On the target cube of radius 10⁻²⁸ derivative drift is at most
$4\cdot10^{13}[(1-10^{-19})^{-5}-1]<0.000021$.
This coarse bound alone is insufficient. Sharpen it as follows: each component of R varies by less than 0.000003. The transition difference from the center is below $16\cdot17\cdot17\cdot .000201<0.94$. At the final grid point the center transition norm is below 4, so the first two columns have entries below 6. The velocity column has entries below .04 by the center time quotient (below .035, with coarse Cauchy error below 10⁻¹⁶) and the displacement bound (velocity change below .000031). Thus $|\det A|<6\cdot36\cdot .04<9$. Replacing 40000 by 9 gives derivative drift below $4.51\cdot10^{-9}$. Both errors together fit the inflation. No rounded finite difference is treated as exact.

## Inclusion and geometry

The interval image of the preconditioned iteration lies within 1.54 × 10⁻³¹ in each coordinate, strictly inside the cube; the row sums are below one. Thus G has a unique zero there. The same displacement argument with radius 10⁻²⁸ and a trial tube 10⁻²³ bounds real displacement below 10⁻²⁵. For a direct primitive-period check, the real orbit has positive initial section speed and the center log shows possible upward hits only in the first four and last three steps. Every one of those seven tubes meets the section and has positive speed even after padding by 10⁻²⁰. All other padded tubes meeting the section have negative speed. Strict increase on each end block precludes an intermediate upward return. The slab remains interior.

Let M be the minor with columns z,T,e of DR. It is positive. By implicit differentiation along the periodic branch parameterized by y, det A = −M e'(y). At the zero, expanding DG after adding the dependent-column derivatives to column one yields det DG = M² e''(y). Hence the gain has a strict quadratic minimum with curvature between .105 and .107. Eliminating T by transversality gives det A equal to positive section speed times det(DΠ−Id). The other transverse multiplier is strictly below one by reverse positivity. Thus the larger multiplier is simple and equal to one at the fold; on the smaller-y branch it is below one and on the larger-y branch above one. Locally there are two cycles just above this gain and none just below. The sink persists by the earlier threshold bound. No global cycle count follows.
