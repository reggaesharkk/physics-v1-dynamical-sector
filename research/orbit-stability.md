# Periodic-orbit stability and uniqueness audit

Status: analytical research note; no Lean kernel theorem for the full Floquet argument. The ODE is unchanged.

## What is established for feedback gain above the Hopf threshold

Let $p$ be the unique equilibrium and $e_c$ the Routh–Hurwitz threshold defined in [global-dynamics.md](global-dynamics.md).

For $e>e_c$, the equilibrium is hyperbolic with one stable and two unstable dimensions. The signed coordinates $(\gamma,-H,-I)$ make the interior vector field competitive. The model-specific sign checks, absorbing set and persistence estimates put every positive forward orbit in a compact subset of the competitive domain. Smith's competitive Poincaré–Bendixson theorem then says that every initial condition outside $W^s(p)$ has an omega-limit which is a nontrivial periodic orbit. It does not select a unique orbit.

Zhu–Smith's analytic competitive-system theorem implies that at least one orbitally asymptotically stable periodic orbit exists, since this system is analytic, dissipative, irreducible competitive, has a unique unstable equilibrium, and $\det J(p)<0$. This is a theorem from the literature applied to the model; it is not a model-specific proof of uniqueness. Other periodic orbits could be unstable or nonhyperbolic.

## Floquet multiplier structure

On an interior periodic orbit with period $T$, the inverse monodromy matrix is strictly positive. Let its Perron eigenvalue be $\rho$. The tangent multiplier is $1$ and the remaining inverse multiplier is $\lambda_2$, with

$$
\rho>1,\qquad 0<\lambda_2<\rho.
$$

Thus the forward transverse multipliers are

$$
\mu_s=\rho^{-1},\qquad \mu_2=\lambda_2^{-1}>\rho^{-1}>0.
$$

If $P=\exp(\int_0^T\operatorname{div}F\,dt)$ is the product of the two transverse multipliers, then $\mu_2=\rho P$. Orbital asymptotic stability is equivalent to $\rho P<1$ (with the usual hyperbolicity qualification); the multiplier-product bound alone does not imply this. A classical flip or Neimark–Sacker bifurcation is excluded by positivity and reality, but a $+1$ crossing of $\mu_2$ remains allowed.

The accepted Lean root `floquet_bound` proves an abstract exponential bound assuming a scalar divergence inequality, while `tanh_cycle` composes the processing ODE with the previously proved surplus and feedback integrals. They do not construct the full 3×3 variational equation, prove Liouville's identity for this flow, or derive the full divergence inequality from all three ODEs. The positivity and Perron statements above are analytical, not kernel checked.

## Uniqueness and return maps

No strictly monotone Poincaré return map has been derived. Positivity of both transverse multipliers is a local statement at a cycle; it does not imply global monotonicity or uniqueness of fixed points of a return map. No rigorous proof of uniqueness, a saddle-node of cycles, or multiple cycles in this specific family is known here. The abstract positive-matrix example in [global-dynamics.md](global-dynamics.md) shows only that determinant contraction and positivity do not by themselves force both transverse multipliers below one; it is not a counterexample orbit of this ODE.

The next decisive tests would be a model-specific scalar return-map monotonicity theorem or a certified interval-arithmetic continuation finding two distinct cycles (with validated Floquet multipliers) at one common parameter. Ordinary numerical integration would be exploratory evidence only.

## Critical gain

At $e=e_c$, the linearization has a simple imaginary pair and one negative eigenvalue. The parameter-dependent first Lyapunov coefficient has not been derived as a rational/algebraic expression with a rigorous sign enclosure over the admissible parameter domain. The repository's high-precision calculations are tied to specified parameter choices and do not establish a uniform sign. The degenerate return-map proof candidate in `global-dynamics.md` is not accepted as a theorem pending independent proof review.

## Prior-art boundary

Competitive-system Poincaré–Bendixson theorems classify omega-limits without proving cycle uniqueness or stability; see [Grün's dissertation, Proposition 3.3](https://kluedo.ub.rptu.de/frontdoor/deliver/index/docId/641/file/gruen_202.pdf#page=5), which states this limitation explicitly. The stable-cycle existence implication is classical [Zhu and Smith (1994)](https://doi.org/10.1006/jdeq.1994.1063). The model-specific contributions here are the signed competitive coordinate check, the dissipativity/persistence estimates, equilibrium algebra, and the Floquet sign/product calculations. No worldwide originality claim is made.
