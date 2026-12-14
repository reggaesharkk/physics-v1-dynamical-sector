# Global dynamics for the soft-wall system: a competitive reduction

Analytical continuation of [the cycle estimates](periodic-orbit-bounds.md), not a Lean certificate. All parameters are constant and strictly positive. Write $k=aE$, $G=\gamma_{\max}$, $K=H_{\max}$, $r(H)=R\tanh(H/\varepsilon_H)$, $s(I)=\tanh(I/\varepsilon_I)$ and $I_*=fP/g$. The unchanged equations are

$$
\dot\gamma=kI(1-\gamma/G)-b\gamma,\quad
\dot H=c\gamma(K-H)-r(H),\quad
\dot I=e s(I)\dot H+g(I_*-I).
$$

**Update:** [Generalized Hopf certificate](bautin.md) supersedes the earlier open status for the second coefficient on the equal-width slice and establishes two local cycles below threshold.

## Absorption and persistence

The phase space is the closed nonnegative octant. The vector field is inward or tangent on its faces. While $\gamma\ge G$ one has $\dot\gamma\le-bG$, and while $H\ge K$ one has $\dot H\le-r(K)$. No finite escape occurs since $\dot I\le ecK\max(G,\gamma(0))+g I_*-gI$. Hence trajectories enter $\gamma\le G,H\le K$ in finite time, uniformly on bounded initial sets. There

$$
g I_*-(g+eR/\varepsilon_I)I\le\dot I\le g(M-I),\qquad
m=\frac{g I_*}{g+eR/\varepsilon_I},\quad M=I_*+ecGK/g .
$$

Thus $m/2\le I\le 2M$ eventually and thereafter. Define $u(x)=kx/(b+kx/G)$ and let $v(y)$ be the unique zero in $(0,K)$ of $cy(K-H)-r(H)$ for $y>0$. Both maps strictly increase. The scalar equations then trap $\gamma$ between $L=u(m/2)/2$ and $U=(G+u(2M))/2$, then $H$ between $v(L)/2$ and $(K+v(U))/2$. Each entrance is finite and uniform on bounded sets by strict face margins and monotonicity in the respective scalar state.

These final three intervals give a compact positively invariant absorbing box $B$. The nested intersection $\mathcal A=\bigcap_{t\ge0}\Phi_t(B)$ is compact, invariant and attracts bounded sets by compactness and nesting. It consists exactly of the bounded complete trajectories: invariance gives past extensions and uniform absorption puts every bounded complete trajectory in $B$ at every time. On this set the sharper bounds

$$
m\le I\le M,\qquad u(m)\le\gamma\le u(M),\qquad v(u(m))\le H\le v(u(M))
$$

follow by evaluating each coordinate at its extrema on $\mathcal A$ along complete trajectories. This gives uniform persistence for fixed parameters.

## Competitive structure and two real multipliers

In coordinates $(\gamma,-H,-I)$ the Jacobian on the convex open strip $0<\gamma<G,0<H<K,I>0$ is

$$
J=\begin{pmatrix}
-A&0&-P_0\\
-Q&-D&0\\
-e s Q&-e s D&e s'\dot H-g
\end{pmatrix},
\quad A=b+kI/G,\quad P_0=k(1-\gamma/G),\quad Q=c(K-H),\quad D=c\gamma+r'(H).
$$

All displayed off-diagonal nonzeros are negative. In backward time the variational equation is cooperative and irreducible. Its transition matrix is strictly positive for any positive elapsed backward time: on a finite interval add a scalar diagonal shift to make all entries nonnegative, then each directed path contributes a positive iterated integral; removing the shift preserves signs. The same applies to differences of two trajectories by integrating the Jacobian along their connecting segments.

Thus no distinct points of $\mathcal A$ are coordinatewise comparable in these coordinates. Otherwise the backward difference after choosing the sign is strictly positive at positive times, and its first component grows at least at rate $b$ times itself, contradicting boundedness. In particular projection parallel to any strictly positive vector onto a complementary plane is injective on $\mathcal A$, with Lipschitz inverse by compactness of the unit directions outside the two open order cones.

On a nonconstant periodic orbit the inverse monodromy is strictly positive. Its Perron eigenvalue $\rho$ exceeds one: its positive eigenvector grows in the first component by more than $\exp(bT)$ in one backward period. The trivial multiplier is one. Liouville gives positive determinant, so the remaining eigenvalue is real positive. Forward transverse multipliers are consequently **distinct positive real numbers**, the smaller being $1/\rho<\exp(-bT)$ by strict Perron dominance. Neither a classical flip nor a classical Neimark–Sacker bifurcation is possible in this interior positive-parameter family. The larger multiplier may still reach $+1$; its stability is not settled by the product.

## Periodic-orbit existence, stability, and omega limits

The unique equilibrium is $p=(u(I_*),v(u(I_*)),I_*)$. At this point put

$$
S=A+D+g,\qquad
 e_c=\frac{AD+g(A+D)-ADg/S}{s(I_*)P_0Q}.
$$

Its characteristic polynomial is

$$
(\lambda+A)(\lambda+D)(\lambda+g)-e s(I_*)P_0Q\lambda.
$$

Routh–Hurwitz gives a sink for $e<e_c$, a hyperbolic equilibrium with one stable and two unstable dimensions for $e>e_c$, and eigenvalues $-S,\pm i\sqrt{ADg/S}$ at $e=e_c$. The critical gain is a Hopf point. The v1.5 soft-wall first Lyapunov coefficient is not uniformly positive: the interval audit in [`critical_hopf_interval_audit.json`](critical_hopf_interval_audit.json) certifies opposite signs at two rational soft-wall widths and proves existence of an $l_1=0$ point on the intervening positive parameter path.

For $e>e_c$, the following application of established theory gives a global result. In the signed coordinates above the Jacobian at $p$ is irreducible competitive. Its stable eigendirection is strictly positive in the competitive order: $-J(p)$ is irreducible Metzler and its Perron eigenvector corresponds to the unique stable eigenvalue of $J(p)$. Persistence places every positive semi-orbit, after a finite transient, in a compact subset of the open convex competitive domain. The Smith competitive Poincaré–Bendixson theorem therefore applies: every initial point outside the equilibrium's one-dimensional stable manifold has an omega-limit set that is a nonconstant periodic orbit. Points on that stable manifold converge to the equilibrium. The assumptions and conclusion are stated, for example, as Proposition 3.3 in [Grün (2002), quoting Smith (1995)](https://kluedo.ub.rptu.de/frontdoor/deliver/index/docId/641/file/gruen_202.pdf#page=5). This is an application of known competitive-system theory, not a new general theorem.

A second classical result yields **at least one orbitally asymptotically stable periodic orbit** when $e>e_c$. Zhu and Smith prove that a dissipative, irreducible, three-dimensional analytic competitive system with a unique unstable equilibrium and negative equilibrium Jacobian determinant has such a cycle. Our vector field is analytic; the absorbing set gives dissipativity; the equilibrium is unique and unstable; and $\det J(p)=-ADg<0$. Thus the theorem applies. See [Zhu and Smith (1994), Theorem/abstract](https://doi.org/10.1006/jdeq.1994.1063). This does **not** establish uniqueness, nor that every periodic orbit is stable.

The two transverse Floquet multipliers are real, positive, and distinct. More precisely, let $\rho$ be the Perron multiplier of the inverse monodromy. Positivity of the reverse variational flow gives $\rho>e^{bT}$; its other multipliers are $1$ and $\lambda_2$ with $0<\lambda_2<\rho$. The forward transverse multipliers are $1/\rho$ and $1/\lambda_2$. Their positivity rules out a classical flip (period-doubling) bifurcation and a classical Neimark–Sacker bifurcation. The larger one may be below, equal to, or above $1$. It is below $1$ precisely when $\rho P<1$, where $P=\exp(\int_0^T\operatorname{div}F\,dt)$ is the transverse product. The existing contraction estimate bounds $P$ but not $\rho P$; no model-specific proof of this stronger inequality has been found. A $+1$ crossing, including a saddle-node of cycles, remains possible.

Competitive Poincaré–Bendixson theory supplies no uniqueness or stability information about cycles. It permits multiple cycles and connecting trajectories. Above threshold the cycle count remains open. The stable manifold of $p$ is the equilibrium basin for $e>e_c$; outside it, the theorem classifies each trajectory's omega-limit as some periodic orbit, but does not identify the cycle or the basin boundary when there are several cycles.

At $e=e_c$, the equilibrium is nonhyperbolic and the hyperbolic Smith theorem above does not apply. The interval audit now certifies a parameter slice with at least one $l_1=0$ point, but does not determine the second Lyapunov coefficient or the local branch structure there. The separate analytic return-map argument below remains a **review candidate only**: it has not been formally verified or independently accepted, and its all-parameter hypotheses need more scrutiny.

## Explicit regime of global convergence

Write $A_0=b+km/G$, $D_0=cu(m)+r'(K)$ and $P_1=k(1-u(m)/G)$, $Q_1=c(K-v(u(m)))$. A sufficient condition for $\mathcal A=\{p\}$ is

$$
e<e_c,\qquad eP_1Q_1\le A_0 D_0 .
$$

Indeed on a proposed nonconstant cycle let $X,Y,Z$ be the period $L^2$ norms of $\dot\gamma,\dot H,\dot I$. Differentiating the first two equations and testing with their respective velocities yields $A_0X\le P_1 Z$ and $D_0 Y\le Q_1 X$ by integration by parts and Cauchy–Schwarz. Testing the third with $\dot I$ yields $Z^2\le e\max s(I)YZ$ because the restoring term integrates to zero. Here $Z>0$ since constant processing forces a constant cycle, and $\max s(I)<1$. This contradicts the proposed inequality. Every orbit therefore approaches the sink. Local stability and compactness give uniform attraction of $B$ by a finite cover of entrance neighborhoods, proving the singleton claim. The regime is nonempty by continuity as $e\downarrow0$.

The degenerate threshold argument below is a separate review candidate. Open here: exact cycle counts and basins outside the singleton regime, and individual stability of every cycle. Statements about omega limits do not eliminate connecting trajectories or all other invariant subsets.

## Counterexamples and a reproducible parameter test

Set $k=b=G=c=g=I_*=\varepsilon_I=\varepsilon_H=1$, $K=2$, $R=1/(2\tanh 1)$. Then $p=(1/2,1,1)$,
$A=2$, $D=1/2+1/\sinh 2<1$, $P_0=1/2$, $Q=1$.
Since $\tanh 1>1/2$, the numerator of $e_c$ is less than 5 and the denominator exceeds 1/4. Hence **gain 20** gives a saddle and at least one periodic orbit by the argument above. This refutes universal equilibrium convergence and, via the equilibrium itself and its stable curve, universal cycle attraction. At **gain 1/100** the same model has a singleton attractor: $m>1/2$, $D_0>1/3$, $A_0>1$, $P_1Q_1<2$, and $e_c>1$. These are analytic examples, independent of numerical integration.

Even imposing reverse positivity and positive determinant does not itself imply stability: take the symmetric matrix with orthonormal eigenvectors proportional to $(1,1,1),(1,-1,0),(1,1,-2)$ and respective eigenvalues $10,1,1/2$. Every entry is positive by direct expansion. As an inverse monodromy it has tangent eigenvalue 1 and forward transverse pair $(1/10,2)$ with product $1/5$. This is a linear algebra counterexample only; it is not an orbit of this ODE.

## Additional references

* [Hirsch and Smith, mini-review, Theorem 2.3](https://escholarship.org/content/qt10c148th/qt10c148th.pdf) for the competitive Poincaré–Bendixson theorem.
* [Zhu and Smith (1994)](https://doi.org/10.1006/jdeq.1994.1063) for stable periodic orbits in dissipative analytic competitive systems.
* [Kuznetsov, Elements of Applied Bifurcation Theory, chapter 5](https://www.ma.ic.ac.uk/~dturaev/kuznetsov.pdf) for local center manifold reduction.

## Review candidate: degenerate critical gain: analytic return-map argument

At $e=e_c$ even a vanishing first Lyapunov coefficient does not prevent the omega-limit dichotomy. Here is an argument using analyticity; it does not identify the sign or order of the first nonzero displacement.

Choose linear coordinates $(x_1,x_2,z)$ at $p$ with the center block a rotation of speed $\omega>0$ and stable eigenvector strictly positive in signed coordinates. Put $(x_1,x_2)=r(\cos\theta,\sin\theta)$, $z=ru$. For bounded $u$, the equations have the form

$$
\dot r=r^2 a,\qquad \dot\theta=\omega+r b_0,\qquad \dot u=-S u+r d,
$$

with real analytic periodic coefficients in $(r,\theta,u)$ extending through $r=0$, by factoring the quadratic remainders. On $\mathcal A$ near $p$, $|u|$ is bounded by unorderedness. The one-turn map $(R,U)$ at angle zero is analytic near $(0,0)$ by analytic ODE dependence, with $R=r+O(r^2)$ and $U(0,u)=qu$, $q=\exp(-2\pi S/\omega)<1$. Solve $U(r,h(r))=h(r)$ analytically by the implicit function theorem. The function $L(r)=R(r,h(r))-r$ is either identically zero or has a first nonzero term $\alpha r^n$, $n\ge2$.

If $L$ vanishes identically, every small positive radius on this graph is fixed. With $d_0=u-h(r)$, one turn contracts $|d_0|$ by a uniform factor $q'<1$ locally, by continuity of the derivative in $u$ of $U-h(R)$. Also $|R-r|\le C r^2|d_0|$. Thus a sufficiently small initial radius stays within twice its value by summing the geometric bound (bootstrap while $r_j\le2r_0$). On $\mathcal A$ an arbitrary sufficiently small initial radius reaches this local section neighborhood in uniformly bounded time: $u$ is bounded and decays up to an $O(r)$ forcing, and $\dot r=O(r^2)$ controls finite-time changes. Between sections the same radial bound up to a constant applies. Hence $p$ is stable relative to $\mathcal A$ in this case. To infer stability in the full space, note the fixed graph sweeps a local two-dimensional disk of periodic orbits, tangent to the center plane: by angular parametrization each ray has radius $r+O(r^2)$ with derivative $1+O(r)$ and height $O(r^2)$ with radial derivative $O(r)$ and angular derivative $O(r^2)$. It is a locally invariant $C^1$ center manifold, stable on the disk. Equivalently, on any smooth local center manifold all these sufficiently small entire periodic orbits lie by the local center manifold theorem; they cover a neighborhood there by the ray parametrization. The center manifold stability reduction theorem therefore gives Lyapunov stability in the full space. An omega limit containing a Lyapunov stable equilibrium is that equilibrium.

Otherwise choose a local center manifold of class at least $C^{n+3}$, and write its section in blown-up coordinates as $u=k_0(r)=O(r)$, smooth to at least order $n+1$. Its displacement $D(r)=R(r,k_0(r))-r$ satisfies $U(r,k_0(r))-k_0(r)=k_0(r+D(r))-k_0(r)=O(|D(r)|)$. Since $U_u-1$ is bounded away from zero locally, $k_0-h=O(|D|)$, so $D-L=O(r^2|D|)$. Thus $D$ has the same leading term as $L$. Negative sign yields local attraction and stability by the center manifold reduction theorem.

For positive sign no nontrivial forward orbit in $\mathcal A$ stays sufficiently near $p$ forever. Otherwise it reaches the small section neighborhood as before. Writing $d_j=u_j-k_0(r_j)$, invariance and the same derivative estimate give $|d_j|\le(q')^j|d_0|$ while small, and bounded small radii ensure by induction that the section stays in that neighborhood. From $R=r+O(r^2)$ we have $r_j\ge r_0/(1+Cjr_0)$ by bounding reciprocal increments. Hence the radial error $O(r_j^2|d_j|)$ is eventually smaller than $\alpha r_j^n/4$, so $r_{j+1}-r_j\ge\alpha r_j^n/4$ eventually. This forces exit. The same compact entry-point argument as above precludes mixed omega limits.

This argument would imply an equilibrium-or-periodic-orbit omega-limit classification, including at a degenerate threshold, if its hypotheses and estimates are correct. It remains a review candidate, not an accepted theorem. The interval audit now confirms that a parameter with $l_1=0$ exists, but it does not verify this global return-map argument or classify the flow at that parameter.
