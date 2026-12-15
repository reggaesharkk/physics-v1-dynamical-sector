# Global exclusion of periodic orbits on the lower section ray

This note states and proves the new results of the `global-closure` stage. Every statement carries one of the evidence classes of [ACCEPTANCE.json](ACCEPTANCE.json): PROVED (pen-and-paper argument), COMPUTER-ASSISTED CERTIFIED (pen-and-paper reduction plus a validated interval computation whose log is committed), KERNEL-VERIFIED (checked by the Lean kernel, exact proposition named), NUMERICALLY SUPPORTED, CONDITIONAL, OPEN.

## 0. System, target parameters and standing facts

In the normalization of [validate.py](../validate.py),

$$x'=z(1-x)-x,\qquad y'=H:=\tfrac12\bigl(x(10-y)-\tanh(y/E)\bigr),\qquad z'=e\tanh(z/E)\,H+1-z,$$

with $E=43/100$ and target gain $e_\ast=5292434/10^6$. The equilibrium is $p=(1/2,p_y,1)$ with $8\le p_y\le 8+10^{-14}$; in the independent code $p_y$ is bracketed to width below $10^{-50}$ by strict signs of $H(1/2,\cdot)$ ([rigorous_return.py](rigorous_return.py), `equilibrium_py`).

The following repository results are used and not reproved here.

* **(F1)** [global-dynamics.md](../global-dynamics.md): compact absorbing box; global attractor $\mathcal A$ = bounded complete orbits; unique equilibrium $p$; competitive structure in the signed coordinates $(x,-y,-z)$ on the physical domain $0<x<1$, $0<y<10$, $z>0$, with strictly positive backward variational matrix after positive time.
* **(F2)** [section-count.md](../section-count.md): distinct points of $\mathcal A$ are unordered; on $x=1/2$ every point of $\mathcal A$ with $y<p_y$ has $z>1$ and crosses upward, every point with $y>p_y$ crosses downward; every nonconstant periodic orbit meets the lower ray $R=\{x=1/2,\ y<p_y,\ z>1\}$ exactly once; distinct cycles are nested and the enclosing cycle has the smaller $y$ on $R$.
* **(F3)** [attractor-disk.md](../attractor-disk.md): $\mathcal A$ is a Lipschitz topological disk bounded by its outermost cycle (for gains with finitely many cycles).

Consequence of (F2) used throughout: if $\Gamma$ is a periodic orbit and $q=\Gamma\cap R$, the first upward return $P$ to $\{x=1/2\}$ satisfies $P(q)=q$, because every upward crossing of $\Gamma$ lies on $R$ and there is only one. Hence **excluding fixed points of $P$ on $\mathcal A\cap R$ excludes periodic orbits.**

## 1. Certified reference cycles (COMPUTER-ASSISTED CERTIFIED)

[references.py](references.py) recomputes, independently of `validate.py`, Krawczyk certificates for the two known cycles at $e_\ast$ in the (weak, strong) eigenframe of the section map, parallelograms $\{q_c+\alpha u+\beta s: |\alpha|\le10^{-8}, |\beta|\le10^{-10}\}$. Log: [logs/references.log](logs/references.log).

| cycle | Krawczyk image (α, β) | contraction | weak multiplier | period |
|---|---|---|---|---|
| saddle $C_s$, $y\approx7.98253351$ | ±1.98e-9, ±7.05e-14 | 0.320 | 1.00002 ± 6.2e-6 (>1) | 16.0233735 ± 5.4e-8 |
| attracting $C_a$, $y\approx7.95373387$ | ±2.64e-10, ±6.01e-14 | 0.042 | 0.99989 ± 5.5e-6 (<1) | 16.0468532 ± 4.0e-8 |

A second certificate on the inner box $(3\cdot10^{-9},10^{-13})$ encloses each fixed point in its image (saddle ±1.74e-10, ±6.2e-15; attracting ±2.34e-11, ±5.3e-15) and gives the multiplier enclosures above. The strong multiplier is below $e^{-T}$ by [orbit-stability.md](../orbit-stability.md); the sign of the weak multiplier minus one is certified here. Write $y_s^\ast,y_a^\ast$ for the exact crossing ordinates.

## 2. Comparison curves (Lemma PROVED; instances COMPUTER-ASSISTED CERTIFIED)

**Lemma 1.** Let $a\in\mathcal A\cap\{x=1/2\}$, $\sigma\in\{\pm1\}$, and let $\gamma(s)=a+(0,\sigma s,\zeta(s))$, $0\le s\le t$, be piecewise linear with tangent $v_j=(0,\sigma,\sigma m_j)$ on piece $j$. Suppose there is $\tau^\ast>0$ such that for every piece $j$ and every point $q$ of the piece (for every $a$ in a box known to contain the reference point): the backward orbit of $q$ stays in the physical domain on $[0,\tau^\ast]$, and for some $\tau_j\le\tau^\ast$ the vector $D\Phi_{-\tau_j}(q)v_j$ has sign pattern $(-,+,+)$. Then every $b\in\mathcal A\cap\{x=1/2\}$ with $y_b=y_a+\sigma t$ satisfies $z_b<z_a+\zeta(t)$. With pattern $(+,-,-)$ the conclusion is $z_b>z_a+\zeta(t)$.

*Proof.* By (F1) the backward variational matrix is strictly positive in the signed order along backward orbits in the domain, so a strictly signed vector at $\tau_j$ stays strictly signed of the same sign up to $\tau^\ast$. Integrating $\frac{d}{ds}\Phi_{-\tau^\ast}(\gamma(s))=D\Phi_{-\tau^\ast}(\gamma(s))\gamma'(s)$ gives that $\Phi_{-\tau^\ast}(\gamma(t))$ and $\Phi_{-\tau^\ast}(a)$ are strictly ordered. If $z_b\ge z_a+\zeta(t)$ then $b$ and $\gamma(t)$ are weakly ordered with $x,y$ equal, hence after backward time $\tau^\ast$ the point $\Phi_{-\tau^\ast}(b)$ is (weakly) beyond $\Phi_{-\tau^\ast}(\gamma(t))$, so strictly ordered with $\Phi_{-\tau^\ast}(a)$; both are in $\mathcal A$, contradicting (F2). The other pattern is symmetric. ∎

**Certified instances.** [cone.py](cone.py) builds, for four zones, upper and lower curves with slopes $k(y)\pm\varepsilon$ ($k$ a floating model of the attractor slope, [trace_model.json](trace_model.json); $\varepsilon\in\{10^{-3},2\cdot10^{-3}\}$), pieces of length $3\cdot10^{-5}$, $\tau^\ast=17/5$, and checks each piece by QR–Lohner interval integration of the backward variational equation.

| zone | reference | direction | extent $t$ | pieces | result |
|---|---|---|---|---|---|
| A+ | $C_a$ | $y$ increasing | 0.014600 | 974 (×2 bounds) | all PASS |
| S− | $C_s$ | $y$ decreasing | 0.014600 | 974 (×2) | all PASS |
| S+ | $C_s$ | $y$ increasing | 0.008933 | 596 (×2) | all PASS |
| P− | $p$ | $y$ decreasing | 0.008933 | 596 (×2) | all PASS |

3140/3140 pieces PASS ([cone_results.jsonl](cone_results.jsonl), [logs](logs/)). The reference boxes are the axis hulls of the inner Krawczyk images ($C_s$: $2\cdot10^{-10}\times10^{-10}$; $C_a$: $3\cdot10^{-11}\times2\cdot10^{-11}$), and $p$ is used with its $p_y$ bracket. The exclusion code re-derives these hulls from a fresh inner certificate before using them.

**Corollary 2 (strips).** For every $y$ in each zone, $\mathcal A\cap\{x=1/2\}$ meets the vertical line at ordinate $y$ in at most one point (F2), and that point lies between the two piecewise-linear curves; the strip has vertical thickness $\le 2\varepsilon t+$ reference radius. These curves are exact rational data.

## 3. Cell exclusion by a mean-value test (COMPUTER-ASSISTED CERTIFIED)

For a cell $[y_0,y_1]$ of a zone, let $B$ be the parallelogram over the cell bounded by the strip of Corollary 2 (computed exactly in rationals, padded by the reference radius). Every point of $\mathcal A\cap R$ with ordinate in the cell lies in $B$.

**Lemma 3.** Let $\ell$ be a fixed rational row vector. If the interval
$$G=\ell\cdot(P(c)-c)+\sum_j \ell\cdot\bigl((DP(B)-I)M_0\bigr)_{\cdot j}[-1,1]+\ell\cdot(DP(B)-I)r_0$$
does not contain 0, where $B=c+M_0[-1,1]^2+r_0$, then $P$ has no fixed point in $B$. *Proof.* Mean-value theorem applied to $q\mapsto\ell\cdot(P(q)-q)$ on the convex set $B$. ∎

**Lemma 4 (thinning).** Every fixed point in $B$ lies in $P(B)$; replacing the strip interval of $B$ by its intersection with the strip interval of the mean-value enclosure of $P(B)$ keeps all fixed points. ∎

$P(c)$ and $DP(B)$ come from [rigorous_return.py](rigorous_return.py): Taylor integration of order 24 with Lagrange remainder over a validated a-priori tube, QR–Lohner transport of $D\Phi$, verified crossing structure (one initial upward block, then only downward crossings, then a final upward block), return time by projection along $f$ in a validated window $[T-dt,T+dt]$, and
$$D\Phi_{T+\tau}=\bigl(I+\tau M\bigr)D\Phi_T,\quad M\in J(\text{tube})\bigl(I+\mathrm{pad}\,[-1,1]^{3\times3}\bigr),\ |\tau|\le dt,$$
which follows from $D\Phi_\tau-I=\int_0^\tau J(\Phi_\sigma)D\Phi_\sigma\,d\sigma$ and Gronwall's bound $\|D\Phi_\sigma-I\|\le e^{L|\sigma|}-1$. (This first-order form replaced the earlier bound $(I+\mathrm{pad}\,[-1,1])D\Phi_T$ and reduced the derivative width by a factor of about 5 near the cycles; both are rigorous.)

## 4. Cycle neighbourhoods (COMPUTER-ASSISTED CERTIFIED)

For $W=8\cdot10^{-9}$ and each side of each cycle, every point of $\mathcal A$ on $R$ with $0<\sigma(y-y_c^\ast)\le W$ lies, by the first comparison piece and the inner image, inside the Krawczyk parallelogram of $C_c$ (checked in frame coordinates: $|\alpha|\le 9.13\cdot10^{-9}<10^{-8}$, $|\beta|\le1.54\cdot10^{-11}<10^{-10}$). Its unique fixed point is $C_c\cap R$, so no other cycle crosses there. At $y=y_c^\ast$ itself, (F2) allows only one point of $\mathcal A$ on the vertical line.

## 5. Lyapunov ball at the equilibrium (COMPUTER-ASSISTED CERTIFIED)

[lyapunov_ball.py](lyapunov_ball.py). Let $P_0$ be an exact decimal approximation of the real Jordan basis of $J(p)$ (eigenvalues $-3.2499988$, $-6.0950\cdot10^{-7}\pm0.39223i$), $Q$ an enclosure of $P_0^{-1}$, and $w=Q(X-p)$. By the mean-value identity $f(p+P_0w)=\bar J(w)P_0w$, $\frac{d}{dt}|w|_2^2=w^\top(D+D^\top)w$ with $D\in Q\,J(p+[-\rho,\rho]^3)\,P_0$ for $|w|_2\le r$, $\rho=\|P_0\|_\infty r$. For $r=3\cdot10^{-8}$ every Gershgorin row of the interval matrix $D+D^\top$ is strictly negative. Hence $|w|^2$ strictly decreases on the ball except at $p$; the ball is positively invariant, every orbit entering it tends to $p$, and no periodic orbit meets it. Points of $R$ in zone P− with $0<p_y-y\le s_0=1.1414799\cdot10^{-8}$ lie in the ball (by the first comparison piece). This certificate is independent of [sink_ball.py](../sink_ball.py) (different coordinates and weights, Euclidean ball, own Jacobian code) and covers a larger radius.

Note the margin: the contraction rate at $p$ is only $6.1\cdot10^{-7}$, which is why a pointwise quadratic Lyapunov function reaches only radius $\sim3\cdot10^{-8}$.

## 6. Theorem A — inner exclusion

**Theorem A (COMPUTER-ASSISTED CERTIFIED).** At $e=e_\ast$, the only nonconstant periodic orbits meeting the lower ray $R$ at an ordinate $y\in[y_a^\ast,p_y)$ are $C_a$ (at $y_a^\ast$) and $C_s$ (at $y_s^\ast$). Equivalently, by (F2), every periodic orbit other than $C_s$ and $C_a$ encloses $C_a$.

*Proof.* $[y_a^\ast,p_y)$ is partitioned exactly ([exclusion_ledger.json](exclusion_ledger.json)) into: the two-sided cycle neighbourhoods of §4; the Lyapunov cell of §5; and rational cells of zones A+, S−, S+, P− tiling $[y_a+W,\,8-10^{-8}]$, each excluded by Lemma 3 (after at most two thinning rounds, Lemma 4); failed cells were split and retested. Final ledger: 7392 cells (A+ 585, S− 986, S+ 1966, P− 3855), all excluded, none unresolved; 44 min 43 s wall time for the final pass on 4 processes, after two checkpointed restarts ([logs](logs/)). [verify_ledger.py](verify_ledger.py) re-checks the plan and the coverage, and re-runs 60 random cells and 60 random comparison pieces ([log](logs/verify_ledger.log)). Exact tiling is checked in rational arithmetic and, independently, by the Lean kernel (§8). A periodic orbit meeting $R$ in this range gives a fixed point of $P$ in a cell, which is impossible except at the two certified cycle points. ∎

**Corollary A1 (PROVED from Theorem A, (F1)–(F3) and the competitive Poincaré–Bendixson theorem).** Let $D_a\subset\mathcal A$ be the closed disk of $\mathcal A$ bounded by $C_a$. Every orbit in $D_a$ converges to $p$, to $C_s$ or to $C_a$; the orbits converging to $C_s$ are exactly those of $C_s$; the open annulus between $C_s$ and $C_a$ consists of orbits converging to $C_a$ in forward time and to $C_s$ in backward time; the open disk inside $C_s$ minus $p$ consists of orbits converging to $p$ forward and to $C_s$ backward.
*Proof.* $D_a$ is invariant. By Theorem A it contains no cycle besides $C_s,C_a$. The restricted flow is conjugate to a planar flow on a disk (F3). In each open annulus the ω- and α-limit sets are, by planar Poincaré–Bendixson with the unique equilibrium $p$ a hyperbolic sink, either $p$ or one of the boundary cycles. The weak multiplier signs (§1) fix the directions: $C_s$ repels within $\mathcal A$, $C_a$ attracts. ∎

## 7. Theorem B — partial outer exclusion

**Theorem B (COMPUTER-ASSISTED CERTIFIED).** No periodic orbit meets $R$ at $y\in[y_a-7/100+10^{-9},\,y_a^\ast)$, where $y_a$ is the rational seed (within $3\cdot10^{-11}$ of $y_a^\ast$). 4668/4668 comparison pieces PASS; 1534 cells, all excluded; the cycle cell on the outer side of $C_a$ is certified as in §4 ([exclusion_outer_ledger.json](exclusion_outer_ledger.json), [verify log](logs/verify_outer.log)).
Zone A− ([cone_outer.py](cone_outer.py)) uses the same lemma with $\varepsilon=6\cdot10^{-3}$ (upper) and $3\cdot10^{-3}$ (lower) and $\tau^\ast=2.56$: backward orbits of curves farther out reach $x=0$, where the competitive sign structure of (F1) is lost, before the sign pattern appears (probes at $t=0.099$ fail the domain check at $\tau\approx2.5$–$2.8$). This is the quantitative obstruction to pushing the comparison method beyond $t\approx0.08$.

## 8. Conditional global count

**Corollary C (CONDITIONAL on (H): no periodic orbit meets $R$ at $y<y_a^\ast-t_{\rm out}$).** Under (H), at $e_\ast$ the periodic orbits are exactly $C_s$ and $C_a$; $\mathcal A=D_a$; every omega-limit set is $\{p\}$, $C_s$ or $C_a$; the basins of $p$ and $C_a$ are open and disjoint; their complement in the absorbing domain is $W^s(C_s)$, a two-dimensional injectively immersed manifold, which is the common boundary of the two basins.
*Proof sketch.* (F3) gives $\mathcal A=D_a$ since $C_a$ is then outermost. ω-limit sets lie in $\mathcal A$; by the Hirsch–Smith competitive Poincaré–Bendixson theorem a compact limit set without equilibria is a cycle, and a limit set containing the asymptotically stable $p$ is $\{p\}$. $C_s$ is hyperbolic with one multiplier above and one below one, so $W^s(C_s)$ is a two-dimensional manifold, and $W^u(C_s)\subset\mathcal A$ has one branch in each annulus of Corollary A1. Points near $W^s_{\rm loc}(C_s)$ on either side follow $W^u$ to $p$ or to $C_a$; flowing a neighbourhood of any point of $W^s(C_s)$ forward by a local diffeomorphism shows the point is in the closure of both basins. ∎

**Update (Stage II, [EXTERIOR.md](EXTERIOR.md)).** Hypothesis (H) is now established: Corollary K′1 (no point of $\mathcal A$ with $y<3.034966121$) and Theorem D (exterior ledger, $[Y_L,Y_B]$, COMPUTER-ASSISTED CERTIFIED). Corollary C is superseded by Theorems E and G of EXTERIOR.md. Their proof does not use (F3).

*Original Stage I text:* Hypothesis (H) was the remaining global obligation (OPEN). The comparison method above is limited by the loss of competitive structure at $x=0$ in backward time; an a-priori localisation of $\mathcal A$ farther out (forward image of the absorbing box, or a different section adapted to the outer region) is required.

## References

* M. W. Hirsch, H. L. Smith, *Monotone dynamical systems*, Handbook of Differential Equations: ODEs vol. 2 (2005) — competitive Poincaré–Bendixson theorem (Thm. 2.3 of the mini-review cited in [global-dynamics.md](../global-dynamics.md)).
* H. L. Smith, *Monotone Dynamical Systems*, AMS Math. Surveys Monogr. 41 (1995), Ch. 3.
* R. Krawczyk, Newton-Algorithmen zur Bestimmung von Nullstellen mit Fehlerschranken, *Computing* 4 (1969) 187–201.
* R. J. Lohner, Enclosing the solutions of ordinary initial and boundary value problems, in *Computer Arithmetic* (1987) 255–286 (QR variant).
* F. Johansson, Arb: efficient arbitrary-precision midpoint-radius interval arithmetic, *IEEE Trans. Comput.* 66 (2017) 1281–1292.
