# Exterior exclusion and the exact global cycle count

Stage II of the global-closure research. Notation, standing facts (F1)–(F3), Theorems A and B and the evidence classes are those of [THEORY.md](THEORY.md). Target: $E=43/100$, $e_\ast=5292434/10^6$, system

$$x'=z(1-x)-x,\qquad y'=H=\tfrac12\bigl(x(10-y)-\tanh(y/E)\bigr),\qquad z'=e\tanh(z/E)H+1-z .$$

$R=\{x=1/2,\ y<p_y,\ z>1\}$ is the lower section ray, $P$ the first upward return to $\{x=1/2\}$, $C_s,C_a$ the certified saddle and attracting cycles, with exact crossing ordinates $y_a^\ast<y_s^\ast$ on $R$ (THEORY.md §1). $y_a$ denotes the rational seed of $C_a$ (within $3\cdot10^{-11}$ of $y_a^\ast$) and

$$Y_B=y_a-\tfrac{7}{100}+10^{-9}\approx 7.883733875128,$$

the lower end of Theorem B (exactly the `y0` of [exclusion_outer_ledger.json](exclusion_outer_ledger.json); checked by [verify_exterior.py](verify_exterior.py)).

## 1. Lemma K′ — an iterated a-priori box for the attractor (PROVED; bounds COMPUTER-ASSISTED CERTIFIED)

**Lemma K′.** Let $\mathcal A$ be the global attractor. Define $K_0=[0,1]\times[0,10]\times[0,10^6]$ and, for a box $K_n\supset\mathcal A$ with $H\in[H_l,H_h]$ on $K_n$ ($H_l<0<H_h$),

* $z_{\min}\ge\zeta_l$, the root of $z-1-e\tanh(z/E)H_l$ (strictly increasing in $z$);
* $z_{\max}\le\zeta_h$, the root above $1$ of $z-1-e\tanh(z/E)H_h$;
* $x\in[u(\zeta_l),u(\zeta_h)]$ with $u(s)=s/(1+s)$;
* $y\in[v(u(\zeta_l)),v(u(\zeta_h))]$, $v(x)$ the unique root of $x(10-y)=\tanh(y/E)$, increasing in $x$.

Then $K_{n+1}$ (these bounds intersected with $K_n$) contains $\mathcal A$.

*Proof.* $\mathcal A$ is nonempty, compact and invariant and lies in $[0,1]\times[0,10]\times[0,\infty)$ (F1). If a coordinate attains its extremum over $\mathcal A$ at $q$, the orbit of $q$ stays in $\mathcal A$, so that coordinate has zero derivative at $q$. $x'=0$ gives $x=u(z)$; $y'=0$ gives $y=v(x)$; $z'=0$ gives $z-1=e\tanh(z/E)H(q)$ with $H(q)\in[H_l,H_h]$, and since $\tanh(z/E)\ge0$ the two monotone comparisons give the stated root bounds. Monotonicity of $u$ and $v$ transfers the bounds. ∎

[kbox.py](kbox.py) runs 40 iterations in Arb (200 bits); every bound is a rational certified by a strict sign of the defining function, so each iterate is a rigorous enclosure. Result (rational, outward):

| | lower | upper |
|---|---|---|
| $x$ | 0.143574107 | 0.940047203 |
| $y$ | 3.034966121 | 8.936223632 |
| $z$ | 0.167643353 | 15.67978851 |

First iterate: $y\ge2.0679$, $z\le27.4622$ (this is the one-step box of [global-dynamics.md](../global-dynamics.md), whose $y$-bound $v(u(m))\approx1.849$ is the endpoint 1.84 quoted by the NEON-01 archive).

**Corollary K′1.** No point of $\mathcal A$ lies on $\{x=1/2\}$ with $y<Y_L:=3.034966121$. In particular the interval $[1.84,3.0349)$ needs no computation.

## 2. Lemma F — order fences (PROVED)

On the open convex set $D=(0,1)\times(0,10)\times(0,\infty)$ the Jacobian

$$J=\begin{pmatrix}-(1+z)&0&1-x\\ \tfrac{10-y}2&-\tfrac{x+\operatorname{sech}^2(y/E)/E}2&0\\ e\tanh(z/E)\tfrac{10-y}2&-e\tanh(z/E)\tfrac{x+\operatorname{sech}^2(y/E)/E}2&\tfrac{e\operatorname{sech}^2(z/E)}EH-1\end{pmatrix}$$

has, after conjugation by $S=\operatorname{diag}(1,-1,-1)$, off-diagonal entries $-(1-x)$, $-\tfrac{10-y}2$, $-e\tanh(z/E)\tfrac{10-y}2$, $-e\tanh(z/E)\tfrac{x+\operatorname{sech}^2(y/E)/E}2$ and zeros, all $\le0$. The time-reversed system is therefore cooperative on $D$ in the order $q\le_K a\iff x_q\le x_a,\ y_q\ge y_a,\ z_q\ge z_a$, and by Kamke's theorem (Smith 1995, Prop. 3.1.1) the backward flow preserves $\le_K$ as long as both backward orbits remain in $D$.

**Lemma F.** Let $K\supset\mathcal A$ be a box inside $D$.
(a) *Upper fence.* If the backward orbit of $a=(1/2,y_0,z_h)$ stays in $D$ on $[0,\tau]$ and $\Phi_{-\tau}(a)$ has $x<x_l$, $y>y_u$ or $z>z_u$, then $\mathcal A\cap\{x=1/2,\ y\ge y_0,\ z\ge z_h\}=\emptyset$.
(b) *Lower fence.* If the backward orbit of $b=(1/2,y_1,z_l)$ stays in $D$ on $[0,\tau]$ and $\Phi_{-\tau}(b)$ has $x>x_u$, $y<y_l$ or $z<z_l$, then $\mathcal A\cap\{x=1/2,\ y\le y_1,\ z\le z_l\}=\emptyset$.

*Proof of (a).* If $q\in\mathcal A$ is in the quadrant then $q\le_K a$, and the backward orbit of $q$ stays in $\mathcal A\subset K\subset D$. By Kamke, $\Phi_{-\tau}(q)\le_K\Phi_{-\tau}(a)$, so $\Phi_{-\tau}(q)$ violates the same face inequality and is not in $K$, contradicting invariance of $\mathcal A$. (b) is symmetric. ∎

This is the fence used by the NEON-01 archive (§6); it is re-implemented here independently with the box $K'$ of Lemma K′.

**Ribbon test.** For a strip $[y_0,y_1]$ with an upper fence at $(y_0,z_h)$ and a lower fence at $(y_1,z_l)$, $z_l<z_h$, every point of $\mathcal A$ on $\{x=1/2\}$ with $y\in[y_0,y_1]$ lies in the box $\{1/2\}\times[y_0,y_1]\times(z_l,z_h)$. A periodic orbit meeting $R$ there gives a fixed point of $P$ there ((F2), THEORY.md §0). It is excluded if the validated $y$-enclosure of $P$(box) is disjoint from $[y_0,y_1]$ (test C0) or if the mean-value enclosure of $\ell\cdot(P(q)-q)$ excludes 0 (test L, Lemma 3 of THEORY.md). If a single lower fence at $(y_1,z_u)$ succeeds, the whole strip is excluded without a ribbon.

## 3. Obstruction found on the way: cells cannot escape across the ridge (failed approach)

The first attempt ([failed/escape_cells.py](failed/escape_cells.py)) used only Lemma E: *if $\Phi_{-\tau}(C)\cap K=\emptyset$ for a cell $C$, then $C\cap\mathcal A=\emptyset$.* It needs no competitive structure and works for cells away from a curve $z=z_s(y)$ (the *ridge*). On one side of the ridge backward orbits leave $K'$ through $z<z_l$, on the other through $x<x_l$ (followed by backward blow-up); escape times peak at about 2.6 on the ridge. A cell straddling the ridge has a backward image stretched across both exit faces (radius growth by about $1.5\cdot10^2$ within $\tau\approx1.4$ for a $5\cdot10^{-3}$ cell), so its interval hull meets $K'$ at every time. The ridge is the common boundary of the two order-convex escape sets, hence $z_s$ is decreasing in $y$, and Lemma F alone leaves a ribbon of height $\approx|z_s'|\,(y_1-y_0)$. This is why the ribbon needs the forward return.

## 4. Theorem D — exterior exclusion (COMPUTER-ASSISTED CERTIFIED)

**Theorem D.** At $e=e_\ast$ no periodic orbit meets $R$ at an ordinate $y\in[Y_L,Y_B]$. Moreover $\mathcal A$ has no point on $\{x=1/2\}$ in the fence quadrants recorded in the ledger.

*Proof.* [exterior.py](exterior.py) partitions $[Y_L,Y_B]$ into 374 rational strips, of widths $2.5\cdot10^{-4}$ to $5\cdot10^{-2}$; [verify_exterior.py](verify_exterior.py) checks the exact tiling. Each strip has an upper fence at $(y_0,z_h)$ and a lower fence at $(y_1,z_l)$, both certified, and a ribbon $[z_l,z_h]$ (heights $1.7\cdot10^{-4}$ to $7.27$). The ribbon is cut into 701 boxes whose $z$-ranges tile it exactly. 594 boxes pass C0: the validated $y$-hull of $P(\text{box})$ misses the strip, by at least $2.2\cdot10^{-7}$. 107 pass L: the mean-value enclosure of $\ell\cdot(P(q)-q)$ stays at least $1.97\cdot10^{-4}$ away from 0.

Fences are single points integrated backward by the Taylor/QR–Lohner integrator of [rigorous_return.py](rigorous_return.py) (order 12, Arb at 160 bits), with a validated tube in $D$ at every step, until a face inequality of Lemma F holds on the enclosure at a step boundary. All exits occur by $\tau\le3.42$, mostly with step $1/50$. Ribbon returns use `first_return`, which certifies the crossing structure, transversality and return window, with a first-order derivative enclosure over the window. Floating-point computations only choose fence heights, return times and functionals. A periodic orbit meeting $R$ in a strip would give a fixed point of $P$ in one of the boxes, which C0 or L rules out. ∎

*Remark (exit time).* Lemma F needs one certified time at which the fence orbit violates a face inequality while staying in $D$. That time need not be the first exit from $K'$. A fence moved to a height where the first exit uses the other face set can therefore still be valid. The negative controls use instead fences whose quadrants contain the certified point $C_a\cap R$; these must fail, and do ([negative_tests_ii.py](negative_tests_ii.py)).

**Run.** 343 initial strips, then 31 bisected once (return-window or L failures on the ribbon only, never a fence failure). 374 leaves, 0 unresolved. The resumed final invocation took 1061.6 s wall and 3714 s CPU on 4 processes, with peak memory 87.5 MB ([logs/exterior_run.log](logs/exterior_run.log)). Independent complete replay of every leaf: §7.

## 5. Theorem E — exactly two cycles; Theorem G — global classification

**Theorem E (COMPUTER-ASSISTED CERTIFIED, from Theorems A, B, D, Corollary K′1 and (F1), (F2)).** At $E=43/100$, $e=5292434/10^6$ the system has exactly two nonconstant periodic orbits in the admissible domain, the closed nonnegative octant $\Omega$ (absorbing by (F1)): $C_s$ and $C_a$. It has exactly one equilibrium in $\mathbb R^3$, $p=(1/2,p_y,1)$, $8\le p_y\le8+10^{-14}$, which is a hyperbolic sink.

*Proof.* Every periodic orbit lies in $\mathcal A$ and meets $R$ exactly once, at a fixed point of $P$ (F2). Its ordinate is $\ge Y_L$ (K′1). $[Y_L,Y_B]$ is excluded by Theorem D, $[Y_B,y_a^\ast)$ by Theorem B, and in $[y_a^\ast,p_y)$ only $C_a$ and $C_s$ remain (Theorem A). The exact composition of these pieces, with every endpoint checked in rational arithmetic, is [combined_coverage_ledger.json](combined_coverage_ledger.json), written by [combined_ledger.py](combined_ledger.py): ten rows from $y=0$ to $p_y$; 9304 cells and strips; two cycle neighbourhoods; one sink neighbourhood; nothing unresolved. Equilibria: $z'=0$ and $H=y'=0$ give $z=1$, then $x'=0$ gives $x=1/2$, and $h(y)=(10-y)/2-\tanh(y/E)$ is strictly decreasing on $\mathbb R$, so the equilibrium is unique in $\mathbb R^3$; its eigenvalues are certified in [lyapunov_ball.py](lyapunov_ball.py) and [sink_ball.py](../sink_ball.py). ∎

Write $\pi(x,y,z)=(x,y)$; by (F2) $\pi|_{\mathcal A}$ is injective, hence a homeomorphism onto its image, and $J_s=\pi(C_s)$, $J_a=\pi(C_a)$ are Jordan curves with $p$ inside $J_s$ inside $J_a$.

**Theorem G (COMPUTER-ASSISTED CERTIFIED: Theorem E plus the classical results cited).** At $e_\ast$:
1. $\mathcal A=D_a$, the closed disk of $\mathcal A$ bounded by $C_a$; $\pi(\mathcal A)$ is the closed Jordan disk of $J_a$. $\mathcal A$ is the union of $p$, $C_s$, $C_a$, the inner branch of $W^u(C_s)$ (orbits from $C_s$ to $p$, filling the open disk of $J_s$ minus $p$) and the outer branch (orbits from $C_s$ to $C_a$, filling the open annulus).
2. Every forward orbit in the closed nonnegative octant $\Omega$ has $\omega$-limit $\{p\}$, $C_s$ or $C_a$.
3. The basins $B(p)$ and $B(C_a)$ are open and disjoint, and in the open octant $\Omega^\circ$ their complement is $W^s(C_s)$, a two-dimensional injectively immersed $C^1$ manifold; $W^s(C_s)\cap\Omega^\circ$ is the common boundary of $B(p)\cap\Omega^\circ$ and $B(C_a)\cap\Omega^\circ$.
4. $\mathcal A$ is the global attractor (compact, invariant, attracting bounded sets of $\Omega$). Among invariant sets that are $\omega$-limit sets of open sets of initial points, only $\{p\}$ (basin $B(p)$) and $C_a$ (basin $B(C_a)$) occur; $C_s$ attracts only the nowhere-dense set $W^s(C_s)$.

This proof does **not** use the disk theorem (F3) of [attractor-disk.md](../attractor-disk.md), which the repository lists for review.

*Proof.* (i) *Limit sets.* The system is competitive on the convex open $D$ and $\mathcal A\subset K'\subset D$. By the Poincaré–Bendixson theorem for three-dimensional competitive and cooperative systems (Hirsch 1988, 1990; Smith 1995, Thm. 3.4.1), a compact $\omega$- or $\alpha$-limit set in $D$ without equilibria is a periodic orbit. A limit set containing the asymptotically stable $p$ is $\{p\}$ for $\omega$; for $\alpha$ it forces the orbit to be $p$ (arbitrarily early visits to arbitrarily small positively invariant neighbourhoods of $p$). By Theorem E, every $\omega$-limit is $\{p\}$, $C_s$ or $C_a$, and every $\alpha$-limit of a point of $\mathcal A\setminus\{p\}$ is $C_s$ or $C_a$. Since $\omega(q)\subset\mathcal A$ for $q\in\Omega$, item 2 follows.

(ii) *Monotone crossings.* For $q\in\mathcal A$ not periodic, the projected orbit is an injective curve crossing the vertical line $x=1/2$ below $p_y$ only rightwards and transversally (F2). The classical Jordan-curve argument (successive crossings of a transversal are monotone along it) applies to this single curve. If $\alpha(q)$ and $\omega(q)$ were the same cycle $C$, the crossings near $C\cap R$ would form a strictly monotone two-sided sequence converging to the same point at both ends, which is impossible.

(iii) *Nothing outside $J_a$.* Let $q\in\mathcal A$ with $\pi(q)$ outside $J_a$. Its projected orbit stays in the unbounded component, which does not contain $p$ or $J_s$ in its closure, so $\alpha(q)=\omega(q)=C_a$. If $q$ is periodic it is a third cycle (Theorem E). Otherwise (ii) applies. Contradiction.

(iv) *Filling.* $C_s$ is hyperbolic with real multipliers $0<\mu_{\rm str}<1<\mu_{\rm weak}$ (THEORY.md §1), so $W^u(C_s)$ is an injectively immersed 2-manifold, a local annulus split by $C_s$ into two half-annuli. It lies in $\mathcal A$ (bounded complete orbits). By invariance of domain $\pi$ is open on it, so the two half-annuli project to the two sides of $J_s$. Let $W_{\rm in}$ be the branch inside. $U=\pi(W_{\rm in})$ is open in $\operatorname{int}J_s\setminus\{p\}$. It is also relatively closed: a limit point $w=\pi(u)$, $u\in\mathcal A$ (compactness), has $\alpha(u)=C_s$ by (i) and position, hence $u\in W^u(C_s)$ (for a hyperbolic cycle the unstable set is the unstable manifold) and $u\in W_{\rm in}$. By connectedness $U=\operatorname{int}J_s\setminus\{p\}$. For the open annulus $\mathrm{Ann}$ between $J_s$ and $J_a$ the same argument holds with $W_{\rm out}$: a limit point $u$ has $\alpha(u)\in\{C_s,C_a\}$, and $\alpha(u)=C_a$ would put $u$ in $W^u(C_a)=C_a$, since both nontrivial multipliers of $C_a$ are below one. Hence $\pi(W_{\rm out})=\mathrm{Ann}$. With (iii), $\pi(\mathcal A)$ is the closed disk of $J_a$, which proves item 1; $\omega$ on $W_{\rm in}$ is $p$ and on $W_{\rm out}$ is $C_a$ by (i)–(ii).

(v) *Basins.* $B(p)$ is open (hyperbolic sink); $B(C_a)$ is open ($C_a$ hyperbolic, both transverse multipliers $<1$, orbitally asymptotically stable with asymptotic phase). By item 2 their complement in $\Omega$ is $\{q:\omega(q)=C_s\}=W^s(C_s)$, a 2-dimensional immersed manifold by the stable manifold theorem. Let $w\in W^s_{\rm loc}(C_s)$. In the 2-dimensional Poincaré section at $C_s$ the return map is a hyperbolic saddle, locally conjugate to $(u,s)\mapsto(\mu_{\rm weak}u,\mu_{\rm str}s)$ (Hartman–Grobman). Points with $u\neq0$ near $w$ leave along the branch of $W^u_{\rm loc}$ selected by the sign of $u$. These branches lie in the open sets $B(p)$ and $B(C_a)$ respectively by (iv), so $w\in\overline{B(p)}\cap\overline{B(C_a)}$. For general $w\in W^s(C_s)\cap\Omega^\circ$, $\Phi_t(w)\in W^s_{\rm loc}$ for large $t$, and $\Phi_t$ is a local diffeomorphism preserving both basins. Conversely, a boundary point of the open set $B(p)$ is in neither open basin, so it is in $W^s(C_s)$; the same holds for $B(C_a)$. ∎

## 6. Audit and replay of the NEON-01 archive (Phase 1)

The archive `PHYSICS_NEON_01_GLOBAL_DYNAMICS_ATTACK.zip` was supplied by the research owner (SHA-256 `24bf577fb7c88d889c2c6ad84359b515e75d101e2da7ee04f6cc7a6b76ae5d23`, verified). Its exclusion prover and ledger are archived verbatim in [neon01/](neon01/); the full audit is in [neon01/README.md](neon01/README.md). Summary:

* **Equations and parameters agree.** Field, Jacobian, $\tanh$ jets and $e$-variational equation match; $E=43/(100)$ and $e=5292434/10^6$ enter as outward-rounded quotients; the section, ray and first-return conventions are those of (F2) (upward crossings of $x=1/2$, $z>1$).
* **Arithmetic.** `iv.hpp` implements outward rounding through persistent `FE_UPWARD` with the $(-\mathrm{lo},\mathrm{hi})$ representation, `volatile` operands and `-frounding-math -ffp-contract=off`. `exp` uses range reduction and a degree-16 Taylor sum with remainder $\le1.5\cdot10^{-30}$ (budget $10^{-28}$); `tanh` is derived from it; no libm rounding is relied on.
* **Integrator.** It uses a Picard a-priori tube, a Lagrange-type remainder via tube jets, a variational remainder under $e^{\|J\|h}<2$, and Lohner parallelepiped transport; backward steps ($h<0$) are consistent.
* **Fences.** These implement Lemma F; the exit thresholds $0.122,\ 8.97,\ 27.47,\ 0.965,\ 1.84,\ 0.139$ lie outside $K$ and $K'$ (checked in ball arithmetic by [neon01/audit_neon01.py](neon01/audit_neon01.py)).
* **Defect D1 (rigour gap, repaired).** `certify_forward_mvt_disjoint` skipped the crossing-sign checks during the last two integration steps (`k < M_steps - 2`). That window can be longer than the landing window, so an up–down–up crossing there would go unnoticed and the tested map might not be the first return. The one-line patch [neon01/check_every_step.patch](neon01/check_every_step.patch) checks every step. **Patched replay: all 6229 leaves certified, with endpoints, faces and certificate intervals bit-identical to the archive.**
* **Defect D2 (coverage arithmetic).** Zone endpoints are computed in floating point. Exact-rational audit: the leaves tile exactly $[7,7.951]\cup[7.962,7.974]\cup[7.989,7.993]$ (binary64 values of the decimal literals), with no gap or overlap.
* **Continuation prover (Attack A).** Parametric Krawczyk in $(z,T,e)$ over $y$; existence, uniqueness, primitive periodicity and branch connection logic verified by reading. Defect D3: the midpoint Floquet multiplier uses an unverified fallback enclosure `ball(s, 1e-8)` when its a-posteriori square-root check fails; this affects stability labels only. Complete replay: identical ledger (11361 segments, canonical digest equal to the archive's), and $C_a$, $C_s$ lie in the uniqueness tubes of the first and last segments, so **one Krawczyk-certified branch of periodic orbits joins $C_a$ to $C_s$ through the fold** ([neon01/CONTINUATION_AUDIT.md](neon01/CONTINUATION_AUDIT.md)).

The archive's exterior coverage $[7,7.951]$ overlaps Theorem D on $[7,Y_B]$ and Theorem B on $[Y_B,7.951]$. It was produced by different code (C++ binary64 with directed rounding, fixed-basis Lohner, $\alpha$-functional) and serves as an independent cross-check there. Theorem E does not depend on it.

## 7. Computations

See [REPORT_II.md](REPORT_II.md) for commands, timings and margins.

## References

* M. W. Hirsch, Systems of differential equations which are competitive or cooperative. III: Competing species, *Nonlinearity* 1 (1988) 51–71.
* M. W. Hirsch, Systems of differential equations that are competitive or cooperative. IV: Structural stability in three-dimensional systems, *SIAM J. Math. Anal.* 21 (1990) 1225–1234.
* H. L. Smith, *Monotone Dynamical Systems*, AMS Math. Surveys Monogr. 41 (1995): Prop. 3.1.1 (Kamke), Thm. 3.4.1 (Poincaré–Bendixson for 3D competitive/cooperative systems).
* E. Kamke, Zur Theorie der Systeme gewöhnlicher Differentialgleichungen II, *Acta Math.* 58 (1932) 57–85.
* P. Hartman, *Ordinary Differential Equations*, 2nd ed., SIAM (2002): Hartman–Grobman theorem, stable manifolds of hyperbolic periodic orbits.
* J. Palis, W. de Melo, *Geometric Theory of Dynamical Systems*, Springer (1982): λ-lemma, invariant manifolds.
* L. E. J. Brouwer, Beweis der Invarianz des n-dimensionalen Gebiets, *Math. Ann.* 71 (1912) 305–313.
