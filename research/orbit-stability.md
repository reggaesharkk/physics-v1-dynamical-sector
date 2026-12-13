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

## A weighted-norm sufficient test for the larger multiplier

There is a more selective cyclewise test than using the transverse product alone. In competitive coordinates write the forward Jacobian as $J(t)$ and the reverse-time Metzler matrix as $B(t)=-J(t)$. Along an interior cycle, define

$$
A=b+kI/G,\quad D=c\gamma+\frac{R}{\varepsilon_H}\operatorname{sech}^2(H/\varepsilon_H),\quad
P_0=k(1-\gamma/G),\quad Q=c(K-H),\quad s=\tanh(I/\varepsilon_I),\quad s'=\frac{1-s^2}{\varepsilon_I}.
$$

Then

$$
B(t)=\begin{pmatrix}
A&0&P_0\\
Q&D&0\\
e sQ&e sD&g-e s'\dot H
\end{pmatrix}.
$$

For any fixed positive weights $w=(w_1,w_2,w_3)$, the weighted infinity logarithmic norm of $B$ is

$$
q_w(t)=\max\!\left\{
A+P_0\frac{w_3}{w_1},\quad
D+Q\frac{w_1}{w_2},\quad
g-e s'\dot H+e sQ\frac{w_1}{w_3}+e sD\frac{w_2}{w_3}
\right\}.
$$

The standard induced-norm/Gronwall estimate gives $\rho\le\exp(\int_0^Tq_w(t)\,dt)$ for the Perron multiplier $\rho$ of the inverse monodromy. Liouville's determinant identity gives the transverse product $P=\exp(\int_0^T\operatorname{div}F\,dt)$, and $\mu_2=\rho P$. Consequently the strict inequality

$$
\int_0^T\left(q_w(t)+\operatorname{div}F(t)\right)dt<0
$$

is a sufficient, cyclewise condition for the larger transverse multiplier to be below $1$. This uses a standard matrix-norm estimate plus the model's explicit Jacobian; it is not a global return-map theorem and is not formalized in Lean.

A DOP853 exploration on the analytic $e=20$ parameter example found a numerical signal with period about $9.3023$. For the rational trial weights $(189/1000,7/125,1)$, the sampled mean of $q_w+\operatorname{div}F$ was about $-0.12605$, giving a sampled one-period bound $\exp(\int(q_w+\operatorname{div}F))\approx0.3096$. This is a candidate inequality only: neither the periodic orbit nor this integral has a rigorous enclosure, so this is **not** a proof that the observed signal is stable. The simpler trial $(1/5,1/20,1)$ gave a positive sampled mean ($0.03995$) and failed to certify contraction. Reproduce both trials with [`weighted_floquet_bound_scan.py`](weighted_floquet_bound_scan.py); raw settings and output are in [`weighted_floquet_bound_scan.json`](weighted_floquet_bound_scan.json).

## Uniqueness and return maps

No strictly monotone Poincaré return map has been derived. Positivity of both transverse multipliers is a local statement at a cycle; it does not imply global monotonicity or uniqueness of fixed points of a return map. No rigorous proof of uniqueness, a saddle-node of cycles, or multiple cycles in this specific family is known here. The abstract positive-matrix example in [global-dynamics.md](global-dynamics.md) shows only that determinant contraction and positivity do not by themselves force both transverse multipliers below one; it is not a counterexample orbit of this ODE.

The next decisive tests would be a model-specific scalar return-map monotonicity theorem or a certified interval-arithmetic continuation finding two distinct cycles (with validated Floquet multipliers) at one common parameter. Ordinary numerical integration would be exploratory evidence only.

## Critical gain

At $e=e_c$, the linearization has a simple imaginary pair and one negative eigenvalue. The parameter-dependent first Lyapunov coefficient has not been derived as a rational/algebraic expression with a rigorous sign enclosure over the admissible parameter domain. The repository's high-precision calculations are tied to specified parameter choices and do not establish a uniform sign. The degenerate return-map proof candidate in `global-dynamics.md` is not accepted as a theorem pending independent proof review.

## Prior-art boundary

Competitive-system Poincaré–Bendixson theorems classify omega-limits without proving cycle uniqueness or stability; see [Grün's dissertation, Proposition 3.3](https://kluedo.ub.rptu.de/frontdoor/deliver/index/docId/641/file/gruen_202.pdf#page=5), which states this limitation explicitly. The stable-cycle existence implication is classical [Zhu and Smith (1994)](https://doi.org/10.1006/jdeq.1994.1063). The model-specific contributions here are the signed competitive coordinate check, the dissipativity/persistence estimates, equilibrium algebra, and the Floquet sign/product calculations. No worldwide originality claim is made.

## Exploratory cycle scan (not validated)

A lightweight SciPy scan used $k=b=G=c=g=I_*=\varepsilon_I=\varepsilon_H=1$, $K=2$, $R=1/(2\tanh 1)$, for which $e_c\approx10.2843812881$. At gains $10.3,10.5,11,12,15,20,30,50$, DOP853 integrated from six fixed initial states to $t=500$; gamma peaks in $t>350$ were used to estimate periods. The equilibrium initial state stayed at the equilibrium, as expected for an exact equilibrium seed. The other five seeds produced one detected periodic signal at each gain; sampled periods were approximately $9.3$–$9.8$.

Reproduce with `python3 research/scan_periodic_cycles.py`. Inputs, solver tolerances, initial conditions, terminal states, peak counts and detected periods are recorded in [`periodic_cycle_scan.json`](periodic_cycle_scan.json). The scan did not detect two cycles from these seeds on this one parameter slice. It does not rule out additional unstable cycles, small-basin cycles, or cycles at other parameters; it is not uniqueness evidence.
