// Counting the oscillations of a soft-wall feedback system.
// Compile with:  typst compile paper.typ   (Typst 0.13 or later)
#set document(title: "Counting the oscillations of a soft-wall feedback system", author: "Prince Upadhyay")
#set page(paper: "a4", margin: (x: 25mm, y: 24mm), numbering: "1",
  header: context { if counter(page).get().first() > 1 [
    #set text(size: 8pt, fill: rgb("355566"))
    PRINCE UPADHYAY #h(1fr) DYNAMICAL SYSTEMS / PREPRINT ] })
#set text(size: 10.5pt, lang: "en")
#set par(justify: true, leading: .62em, spacing: 1.05em)
#set heading(numbering: "1.1")
#show heading: set text(fill: rgb("15465b"))
#show heading.where(level: 1): it => { v(.5em); it; v(.2em) }
#set math.equation(numbering: "(1)")
#show figure.caption: set text(size: 9pt)
#set figure(gap: .7em)

#let repo = "https://github.com/reggaesharkk/physics-v1-dynamical-sector"
#let blue = rgb("15465b")
#let thm(name, cls, body) = block(fill: rgb("f2f6f8"), stroke: (left: 2pt + blue), inset: 9pt, width: 100%, breakable: true)[
  *#name* #text(fill: blue)[(#cls).] #body]
#let plain(body) = block(fill: rgb("eef5f4"), inset: 9pt, width: 100%, radius: 2pt)[*In plain words.* #body]

#align(center)[
  #text(size: 17pt, weight: "bold", fill: blue)[Counting the oscillations of a soft-wall feedback system: \ exact cycle numbers from one parameter value to the Bautin point]
  #v(5pt)
  Prince Upadhyay · Independent Researcher, India \
  #text(size: 9.5pt)[Preprint, December 2026 · Repository: #link(repo)[github.com/reggaesharkk/physics-v1-dynamical-sector]]
]
#v(4pt)

#block(inset: (x: 12pt))[
#set text(size: 9.8pt)
*Abstract.* We study a three-dimensional feedback system with two smooth saturating "gates" and one feedback gain. For some settings it has a stable steady state and a stable oscillation at the same time, and an unstable oscillation separates the two. Local bifurcation theory predicts this picture near a degenerate Hopf point (a Bautin point). It does not say how large the region is, and it does not exclude other oscillations. We give computer-assisted proofs of the _exact_ number of periodic orbits in explicit parameter regions. The proofs combine three model-specific facts (the system is competitive, every cycle crosses a fixed half-line exactly once, and the Floquet multipliers are positive) with interval arithmetic and exact rational bookkeeping. At gate widths 0.43 the number of cycles is 0, 1, 2 and 1 as the gain passes a fold and then a Hopf threshold. The same count holds uniformly over a box of two gate widths up to the Bautin curve, where the fold and Hopf surfaces meet. The box reaches across that curve, and beyond it the count is 0 and then 1. We locate the Bautin curve within an interval of width $6 times 10^(-13)$, explain with an exact formula why the first Lyapunov coefficient changes sign exactly once, and prove that the gap between the fold and the Hopf threshold shrinks like the square of the distance to the Bautin width, with limiting constant between 14.1396 and 14.1410. We also describe the global attractor and the basins of attraction. Every certificate is replayed by continuous integration, and the finite bookkeeping is checked by the Lean proof assistant.

*Keywords:* periodic orbits; competitive systems; Hopf and Bautin bifurcation; computer-assisted proof; interval arithmetic; bistability.
]

= Introduction

Many feedback systems can behave in two different ways under the same settings. A pendulum clock may run or stop; a chemical reactor may stay quiet or oscillate. Mathematically, this means that a stable equilibrium and a stable periodic orbit (a stable _cycle_) coexist. Their basins of attraction are then separated by some boundary, often the stable manifold of an unstable cycle.

Proving such statements is hard. Existence of _one_ cycle can often be shown with topological tools. Showing that there are _exactly_ two cycles, and no third one anywhere in phase space, is much harder. In the plane this is the subject of Hilbert's sixteenth problem @ilyashenko. In three dimensions there are fewer general tools. Local bifurcation theory helps only near special parameter values. The Hopf theorem describes small cycles that are born at an equilibrium. The Bautin theorem describes the point where the first Lyapunov coefficient $l_1$ vanishes and a fold of cycles appears @kuznetsov @guckenheimer. These theorems are local: they hold in some neighbourhood of the special point, but they give no size for that neighbourhood.

This paper closes that gap for one concrete system, the soft-wall feedback system of @eq-model below. The model comes from the dynamical sector of the author's Physics v1 programme @upadhyay-osf @upadhyay-zenodo @repo; here we study it only as a system of ordinary differential equations. Our results are of three kinds.

+ *Exact counts at fixed widths.* At equal gate widths 0.43 we classify all periodic orbits for every gain in an interval around the fold and the Hopf threshold (Theorem 3). There are none below the fold, one at the fold, two between the fold and the Hopf threshold, and one at and above the Hopf threshold. No other cycle exists anywhere in the admissible domain.
+ *Exact counts over two gate widths, across the Bautin curve.* The same classification holds uniformly over the box $[2\/5, 23\/50] times [429\/1000, 4312\/10^4]$ of the two widths (Theorems 4 and 9, Corollary 11). This box contains a piece of the Bautin curve. Above that curve the fold disappears and only one cycle remains.
+ *The mechanism and the scaling laws.* We explain why the classical cycle chart degenerates at the Bautin point and how a symmetric chart in the squared amplitude repairs it (@sec-bautin). We give an exact formula that shows why $l_1$ changes sign exactly once (Proposition 8). We also prove that the fold–Hopf gap is quadratic in the distance to the Bautin width, with explicit uniform constants (Theorem 10).

Validated continuation near Hopf and degenerate Hopf points has been developed in general settings @vandenberg @church. Our construction is specific to this system, and we do not claim it is new in general. The proofs are _computer-assisted_. Every numerical step uses interval arithmetic with outward rounding, so each computed number is replaced by an interval that is guaranteed to contain the true value. The many local checks are then combined in exact rational arithmetic. A small number of analytical lemmas turn the finite checks into statements about all orbits.

*How to read the evidence.* We label each result. _Proved_ means a pen-and-paper proof. _Computer-assisted_ means a proof that uses validated (interval) computation for some of its inequalities. _Kernel-verified_ means that a statement about finite rational data was checked by the Lean 4 proof assistant @lean4. Lean does not check the integration of the differential equations. _Numerical_ means floating-point evidence without proof value. Figures say in their captions which parts are certified and which are only illustrations.

= The model and its structure <sec-model>

== Equations

Write $(x, y, z)$ for the three state variables, $E_y, E_z > 0$ for the two gate widths and $e > 0$ for the feedback gain. We study
$ dot(x) = z(1-x) - x, quad dot(y) = H := 1/2 (x(10-y) - tanh(y/E_y)), quad dot(z) = e tanh(z/E_z) H + 1 - z. $ <eq-model>
This is the soft-wall model $dot(gamma) = a cal(E) I (1-gamma\/G) - b gamma$, $dot(H) = c gamma (K-H) - R tanh(H\/epsilon_H)$, $dot(I) = e tanh(I\/epsilon_I) dot(H) + g(I_* - I)$ with $a = c = 1\/2$, available energy $cal(E) = 2$, erasure rate $R = 1\/2$, upper scales $G = 1$ and $K = 10$, $b = g = I_* = 1$, and $(x,y,z) = (gamma, H, I)$, $E_y = epsilon_H$, $E_z = epsilon_I$. When the two widths are equal we write $E$ for their common value. The word "soft wall" refers to the hyperbolic tangents: they act like walls that switch the feedback off smoothly. The admissible domain is the closed nonnegative octant $Omega$.

The equilibrium values do not depend on $E_z$ once we use the _reduced gain_
$ kappa = e tanh(1\/E_z). $
At fixed widths, $e |-> kappa$ is an increasing linear map, so a statement for all $kappa$ in an interval is a statement for all $e$ in a corresponding interval.

#thm[Lemma 1][proved][
For all $E_y, E_z > 0$ the system has exactly one equilibrium, $p = (1\/2, p_y, 1)$, where $(10 - p_y)\/2 = tanh(p_y\/E_y)$. Put $C = op("sech")^2(p_y\/E_y)$, $T = tanh(p_y\/E_y)$ and $m = 1\/4 + C\/(2E_y)$. Then $p$ is a hyperbolic sink for $kappa < kappa_H (E_y)$ and has a two-dimensional unstable manifold for $kappa > kappa_H (E_y)$, where
$ kappa_H (E_y) = 2/T (2 + 3m - (2m)/(3+m)). $
The Hopf threshold $kappa_H$ does not depend on $E_z$. For $E_y in [2\/5, 23\/50]$ one has $p_y in [8, 8 + 10^(-13)]$ and $135\/26 <= kappa_H <= 135\/26 + 3.6 times 10^(-14)$.]

_Proof sketch._ At an equilibrium $dot(z) = 0$ and $H = 0$ force $z = 1$, then $dot(x) = 0$ gives $x = 1\/2$, and $y |-> (10-y)\/2 - tanh(y\/E_y)$ is strictly decreasing. The characteristic polynomial is $(lambda + 2)(lambda + m)(lambda + 1) - kappa T lambda \/ 2$, and the Routh–Hurwitz condition gives $kappa_H$. The numerical bounds are interval evaluations. #h(1fr) $square$

At the "idealized" values $p_y = 8$, $C = 0$ (the $y$-gate is fully saturated) we get $m = 1\/4$, $kappa_H = 135\/26$, and the characteristic polynomial at $kappa_H$ factors exactly as $(lambda + 13\/4)(lambda^2 + 2\/13)$. Lean checks this factorization.

== Three structural facts

The following facts hold for every positive choice of the parameters. They are the analytical backbone of all counts in this paper.

#thm[Lemma 2][proved][
(i) _Absorbing box and competition._ $Omega$ is forward invariant. All orbits enter a compact box inside $D = {0 < x < 1, 0 < y < 10, z > 0}$. On $D$ the system is _competitive_: after the change of signs $(x, -y, -z)$ every off-diagonal entry of the Jacobian is $<= 0$.
(ii) _One crossing._ Every nonconstant periodic orbit crosses the half-line $R = {x = 1\/2, y < p_y, z > 1}$ exactly once per period, transversally. The projections of distinct cycles to the $(x,y)$-plane are nested Jordan curves around the projection of $p$.
(iii) _Positive multipliers._ The two nontrivial Floquet multipliers of every nonconstant periodic orbit are real, positive and distinct.]

Part (i) follows from sign conditions on the vector field and from the theory of monotone systems @smith @hirsch @hirsch90. Part (ii) uses (i): for a competitive system the global attractor projects one-to-one to the $(x,y)$-plane, and a winding argument in that plane gives one crossing. Part (iii) follows from a Perron–Frobenius argument for the variational equation in reverse time.

#plain[Part (ii) turns the search for cycles into a search for fixed points of one map: the first return to the half-line $R$, which is one-dimensional in the $y$-coordinate. To count cycles, we cut $R$ into small pieces and check each piece. Part (iii) rules out period-doubling and torus bifurcations, so cycles can only appear or disappear in folds or at the equilibrium.]

By the Poincaré–Bendixson theorem for three-dimensional competitive systems @hirsch @hirsch90 @smith, every limit set in $D$ that contains no equilibrium is a periodic orbit. So once the cycles are counted, the long-time behaviour of every orbit is known.

#figure(image("figs/phase.png", width: 55%),
  caption: [The two cycles at $E_y = E_z = 0.43$ and $e = 5.292434$, projected to the $(x,y)$-plane. _Numerical illustration_ (floating point). The saddle cycle $C_s$ lies inside the attracting cycle $C_a$, both around the stable focus $p$. The dashed line is the half-line $R$ on which every cycle has exactly one crossing.]) <fig-phase>

= Method in brief <sec-method>

*Validated integration.* We integrate @eq-model with Taylor methods in interval arithmetic. The Taylor remainder is bounded on a box that is shown to contain the whole trajectory piece. We use the Arb library @arb (through python-flint) and the CAPD library @capd @lohner. All intervals are rounded outward, so they always contain the true solution.

*Existence and uniqueness of cycles.* A cycle corresponds to a zero of a shooting map, for example "end point of the flow minus start point". The Krawczyk test @krawczyk @moore proves that a box contains exactly one such zero. It also gives enclosures of derivatives, from which we read off stability.

*Exclusion.* A piece of $R$ is _excluded_ when no fixed point of the return map can lie in it. Typical reasons: the return map moves every point of the piece in the same direction; reverse-time comparison shows that no point of the attractor lies there; or a Lyapunov function proves that every point near $p$ falls into $p$.

*Blow-up charts.* Near the equilibrium the cycles become very small, and ordinary shooting loses all accuracy. We therefore factor out the amplitude. In the _$delta$-chart_ a cycle crossing $R$ at distance $delta$ from $p$ is written as $p + delta (0, -1, c)$ and the shooting residual is divided by $delta$ @vandenberg. In the _$s$-chart_ (@sec-bautin) we use the squared amplitude $s = rho^2$ instead. Both charts extend analytically to the equilibrium itself.

*Exact assembly and checks.* The results of all local checks are written to ledgers with exact rational end points. A separate program checks in exact arithmetic that the pieces cover everything, in the right order and with compatible labels. Lean re-checks the coverage and label rules. We also run _negative controls_: we deliberately corrupt bounds, labels, parameter values and coverage intervals, and require that every corruption is rejected. All certificates are replayed on several CPU types by continuous integration, with the floating-point libraries pinned so that the starting guesses are reproducible.

= Exactly two cycles at one parameter point <sec-point>

We first fix $E_y = E_z = 43\/100$ and $e = 5.292434$. This point lies between the fold and the Hopf threshold. The gain is about $8.19 times 10^(-6)$ below the Hopf threshold. Theorem 1 and the coexistence picture at this point first appeared in the author's earlier manuscript @upadhyay-bistability; here they are the starting point of the classification.

#thm[Theorem 1][computer-assisted][
Let $E_y = E_z = 43\/100$ and $|e - 5.292434| <= 10^(-21)$. Then the interior of the octant contains a hyperbolic sink and two distinct periodic orbits. Their primitive periods $T$ and larger multipliers $mu_+$ satisfy
#align(center)[#table(columns: 3, stroke: none, inset: 4pt, align: left,
  table.hline(), [*cycle*], [*period* $T$], [*larger multiplier* $mu_+$], table.hline(),
  [saddle $C_s$], [$16.023373545604 plus.minus 7.17 times 10^(-13)$], [$1.0000165 plus.minus 2.31 times 10^(-8)$],
  [attracting $C_a$], [$16.046853228080 plus.minus 6.52 times 10^(-13)$], [$0.99989330 plus.minus 7.61 times 10^(-9)$],
  table.hline())]
The smaller multiplier of each cycle lies in $(0, 1.2 times 10^(-7))$.]

The two periods differ by only 0.15 %, and the saddle multiplier exceeds 1 by only $1.65 times 10^(-5)$. Ordinary floating-point computation cannot separate these numbers with certainty. The bound on the small multiplier comes from the reverse-time positivity argument behind Lemma 2(iii), not from a direct computation.

#thm[Theorem 2][computer-assisted][
At $E_y = E_z = 43\/100$, $e = 5.292434$, the closed nonnegative octant contains exactly two nonconstant periodic orbits, $C_s$ and $C_a$, and exactly one equilibrium.]

_Proof idea._ By Lemma 2(ii), each cycle is a fixed point of the return map on $R$. We cover $R$ completely (@fig-coverage). Below $y = 3.034966121$ an a-priori bound on the attractor shows that there is nothing to check. The long exterior piece is excluded by reverse-time comparison and return tests in 374 strips. Closer to $p$, about 9,000 further cells are excluded by comparison and displacement tests, except two short neighbourhoods around the two known cycles: on each side of each cycle the remaining points of the attractor lie in the cycle's Krawczyk parallelogram, where the Krawczyk test proves uniqueness. A Lyapunov ball covers the last piece next to $p$. The exact composition has 9,304 cells and strips and leaves nothing unresolved. #h(1fr) $square$

#figure(image("figs/coverage.png", width: 88%),
  caption: [Top: the complete certified partition of the half-line $R$ at $e = 5.292434$ ($y$ from 0 to $p_y approx 8$). Grey: no point of the attractor (a-priori bound). Dots: the two cycle boxes; square: the Lyapunov ball at $p$. Blue, purple and green: excluded strips and cells (exterior strips, outer band, inner bands). Bottom: the fence quadrants and ribbon boxes in the $(y, z)$-plane on $x = 1\/2$ used in the exterior exclusion. _Certified_ (every coloured cell is an interval certificate).]) <fig-coverage>

= The fold and the Hopf point at fixed widths <sec-gain>

Theorem 2 counts cycles at one gain. We now let the gain move. Two special gains matter. The _fold_ $f$ is the gain at which the two cycles meet and disappear. The _Hopf threshold_ $e_H$ is the gain at which the equilibrium loses stability. At $E = 43\/100$,
$ f &= 5.29242459657590115242906477119 plus.minus 2 times 10^(-28), \ e_H &= 5.29244219387243970683187013872 plus.minus 3 times 10^(-30), $
so the window of bistability has width $e_H - f approx 1.76 times 10^(-5)$.

#thm[Theorem 3][computer-assisted][
Let $E_y = E_z = 43\/100$ and $e in [e_-, e_"top"] = [5.2924245, 5.292445]$. The equilibrium $p$ is unique. The nonconstant periodic orbits in the closed octant are:
- none for $e_- <= e < f$;
- exactly one for $e = f$; it is non-hyperbolic, with multipliers $1$ and $mu in (0,1)$, and the fold is quadratic;
- exactly two for $f < e < e_H$: a hyperbolic saddle cycle inside a hyperbolic attracting cycle;
- exactly one for $e_H <= e <= e_"top"$, hyperbolic and attracting.

All these cycles lie on one smooth branch. As $e$ increases to $e_H$, the saddle cycle shrinks into $p$. The attracting cycle continues through $e_H$. There are no other cycles, no isolated families and no secondary bifurcations for gains in $[e_-, e_"top"]$.]

This theorem combines a classification on the slab $[e_-, 5.292434]$, which contains the fold, with a second classification on $[5.292434, e_"top"]$, which contains the Hopf point. On the first slab the half-line $R$ is cut into 2,093 cells. Each cell either is excluded or carries a piece of the cycle branch on which the gain is monotone or strictly convex; the four strictly convex cells contain the fold. On the second slab, the $delta$-chart follows the branch from the Hopf point ($delta = 0$) out to the large attracting cycles, in 122 cells joined by 121 certified overlaps; cells whose gain lies below $5.292434$ belong to the first slab. Along this chart the gain $h(delta)$ satisfies $h(0) = e_H$, $h'(0) = 0$ and $h''(0) = -0.0655465...$, so the small cycles near $e_H$ exist for $e < e_H$ and the Hopf bifurcation is subcritical.

#figure(image("figs/fold_hopf.png", width: 78%),
  caption: [Cycles at $E = 43\/100$ from the fold through the Hopf point. Horizontal axis: gain minus $e_H$, in units of $10^(-6)$. Vertical axis: distance of the crossing from the equilibrium. Coloured boxes are _certified_ enclosures of the attracting branch (blue), the fold cells (orange) and the saddle branch (green). The dashed curve is the quadratic jet at the Hopf point, shown as an illustration only.]) <fig-foldhopf>

#plain[As the gain grows, nothing happens until the fold. There two cycles are born together. The inner one is unstable and shrinks until it disappears into the equilibrium at the Hopf threshold. The outer one is stable and survives. Between these two gains, starting points inside the unstable cycle go to rest, and starting points outside it go to the stable oscillation.]

= Two gate widths <sec-widths>

The widths $E_y$ and $E_z$ are model parameters too. Do the counts survive when they change? By Lemma 1 the Hopf threshold, measured in $kappa$, depends only on $E_y$, and very weakly: over $E_y in [2\/5, 23\/50]$ it varies by less than $4 times 10^(-14)$. The fold depends on $E_z$ strongly. The first Lyapunov coefficient $l_1$ is positive at $E = 0.43$ (subcritical Hopf point) and becomes zero at a slightly larger width $E_B approx 0.43110601$. That point is the Bautin point. Near it the fold approaches the Hopf threshold.

We cover the width region $U_(21) = [2\/5, 23\/50] times [429\/1000, 431041\/10^6]$ by 21 adjacent boxes. Each box has its own gain slab, which contains the fold and the Hopf threshold for every width in that box. All validated integrations treat the two widths and the gain as intervals, so each certificate holds for the whole box at once.

#thm[Theorem 4][computer-assisted][
For every $(E_y, E_z) in U_(21)$ and every $kappa$ in the gain slab of its box, the classification of Theorem 3 holds with fold gain $kappa_F (E_y, E_z) < kappa_H (E_y)$: no cycle below the fold, one at it, two between (saddle inside attracting) and one attracting cycle at and above $kappa_H$. The fold surface $kappa_F$ is continuously differentiable across all box faces, and
$ kappa_F in [5.192245168379, 5.192307632572], quad kappa_H - kappa_F in [5.973 times 10^(-8), 6.253 times 10^(-5)], $
$ e_H - e_F in [6.090 times 10^(-8), 6.372 times 10^(-5)]. $]

The proof follows the plan of Theorem 3 for each box. Inside each box the $delta$-chart labels each cell by the sign of $h''$ or $h'$: concave at $delta = 0$, then decreasing, then convex (the fold), then increasing. A short analytical lemma shows that this label pattern forces a gain function with exactly one minimum. The global part (no cycles far from $p$) is repeated over each box with the widths as intervals.

#figure(image("figs/widths.png", width: 100%),
  caption: [Left: certified fold enclosures (coloured boxes, one per width box) and the certified Hopf surface (black line) as functions of $E_z$; gain axis $kappa - 135\/26$ in units of $10^(-6)$. The dash-dotted curve is a floating-point survey, shown for orientation only. Right: the certified chart branch over one box, coloured by the label of each cell (saddle half, fold block, attracting half).]) <fig-widths>

The boxes become smaller and smaller as $E_z$ approaches $E_B$. The last box ends $6.5 times 10^(-5)$ below $E_B$. The next section explains why this approach cannot reach $E_B$, and what replaces it.

= The Bautin point <sec-bautin>

== Why the $delta$-chart must fail

Let $K(s; E)$ be the gain on the cycle branch as a function of the squared amplitude $s$, and let $h(delta)$ be the gain as a function of the crossing distance $delta$. Since $s = delta^2 + O(delta^3)$, a short expansion gives the following.

#thm[Proposition 5][proved][
$h''(0) = 2 K_s (0; E)$ for every width. Moreover $K_s (0; E) = -(omega \/ alpha') l_1 (E) \/ c_0 (E)^2$ with $c_0 > 0$, where $omega$ is the Hopf frequency and $alpha' > 0$ is the speed at which the eigenvalues cross the imaginary axis. Hence $h''(0) = 0$ at the Bautin width, and $h''(0)$ tends to $0$ like $E_B - E_z$.]

The width boxes need $h'' < 0$ near $delta = 0$ and $h'' > 0$ at the fold. Both margins vanish at the Bautin width. So every box needs enclosures that are more accurate than the last, and no finite sequence of boxes can reach $E_B$.

== A symmetric chart in the squared amplitude

We write a cycle through two opposite points of the plane $x = 1\/2$,
$ W_plus.minus = p plus.minus rho (0, -1, gamma) + s (0, beta_y, beta_z), quad s = rho^2, $
with flight times $overline(T) plus.minus rho Delta T$ from one point to the other and back. In the blown-up variables only $s$ appears, never $rho$ alone: changing $rho$ to $-rho$ swaps the two points and describes the same orbit. The six closing conditions form an analytic residual $R(gamma, beta_y, beta_z, overline(T), Delta T, kappa; s, E)$ that is defined also at $s = 0$.

#thm[Lemma 6][proved][
The residual is real-analytic in all its arguments, including $s = 0$. For $s > 0$ its zeros correspond one-to-one to periodic orbits with gain $kappa$. At $s = 0$ every zero has $kappa = kappa_H (E_y)$ and half-period $pi\/omega$.]

So the gain $K(s; E)$ along the branch is an analytic function of $s$. In this variable the Bautin point is not degenerate at all. It is an ordinary quadratic fold of $s |-> K(s; E)$ that slides into $s = 0$ as $E_z$ increases to $E_B$. This is the classical fact that the reduced Hopf equation has the form $r(x^2, lambda) x$ @golubitsky, made exact and certifiable. The branching formula behind Proposition 5 is classical as well @hassard.

== Where the Bautin curve lies, and why it is unique

#thm[Proposition 7][computer-assisted][
For every $E_y in [2\/5, 23\/50]$ the first Lyapunov coefficient $l_1 (E_y, dot)$ has exactly one zero $E_B (E_y)$ in $[431041\/10^6, 4312\/10^4]$, and
$ E_B (E_y) in [0.4311060092435, 0.4311060092442]. $
On this range $d l_1 \/ d E_z <= -3.32227785512$, the second Lyapunov coefficient satisfies $l_2 <= -1.00828579068$, and the eigenvalues cross the imaginary axis with speed $d op("Re") lambda \/ d kappa >= 0.0758187528039$.]

So the Bautin curve is almost flat in $E_y$: over the whole range its position changes by less than $6 times 10^(-13)$. The next result explains this flatness, and also why there is only one zero.

#thm[Proposition 8][formula proved; signs computer-assisted][
Let $g(z) = tanh(z\/E_z)$, $a = e g'(1)$ and $b = e g''(1)$ be the slope and the curvature of the $z$-gate at the operating point $z = 1$. On the Hopf surface
$ l_1 = c_0 + c_1 a + c_2 a^2 + c_3 b $
exactly, where $c_0, dots, c_3$ depend only on $E_y$. At the idealized $y$-gate data
$ (c_0, c_1, c_2, c_3) = (78 sqrt(26)) / 1498181485 dot (1957236, -958723, 80652, 721215). $
For every $E_y in (0, 23\/50]$ the coefficients differ from these values by less than $4.9 times 10^(-13)$, $l_1$ has exactly one zero in $E_z > 0$, it is simple, and it lies within $5.3 times 10^(-15)$ of the root $E_B^* approx 0.43110600924393$ of an explicit equation.]

_Why it works._ On the Hopf surface the equilibrium and its linearization do not depend on $E_z$. The width $E_z$ enters only through the first two derivatives $a$ and $b$ of the $z$-gate, and the standard invariant formula for $l_1$ @kuznetsov is affine in the cubic terms and quadratic in the quadratic terms. This gives the polynomial. The coefficients were computed by exact symbolic algebra. The $y$-gate is saturated at the equilibrium ($p_y\/E_y > 17$), so $E_y$ enters only through terms of size $op("sech")^2(8\/E_y)$, which explains the tiny dependence on $E_y$.

#plain[Without the gate ($a = b = 0$) the Hopf bifurcation would be subcritical, because $c_0 > 0$: the products $x z$ and $x y$ in the equations push small oscillations outward. Both gate terms pull them inward. At the Bautin width the balance is $c_0 approx 0.520$ against $c_1 a + c_2 a^2 approx -0.114$ and $c_3 b approx -0.406$: the curvature of the gate does about 78 % of the work. For gate widths up to $5\/6$, narrowing the gate pushes the operating point deeper into saturation, where $a$ and $|b|$ both decrease, so $l_1$ increases steadily towards $c_0$. For wider gates a direct interval check gives $l_1 <= -0.2245$. Together these leave room for only one zero.]

The same computation along the whole Bautin curve gives $l_2 <= -1.0096749$ and $d l_1 \/ d E_z <= -3.3225141$ for every $E_y in (0, 23\/50]$. So every point of the curve is a nondegenerate Bautin point. This is a local, qualitative statement. The quantitative statements come next.

#figure(image("figs/bautin_mechanism.png", width: 100%),
  caption: [Left: the three contributions to $l_1$ on the Hopf surface as functions of $E_z$ (logarithmic axis). Right: $l_1$ near the Bautin width. The curves are the exact formula of Proposition 8 at the idealized $y$-gate data, an _illustration of a certified formula_; the true $l_1$ differs from it only by the tiny certified amount of Proposition 8.]) <fig-mechanism>

== Exact counts across the Bautin curve

Let $"BA" = [2\/5, 23\/50] times [431041\/10^6, 4312\/10^4]$, a box that contains the Bautin curve, and let the gain slab be $kappa in [K_"lo", K_"top"] = [51923059\/10^7, 1622597\/312500]$.

#thm[Theorem 9][computer-assisted][
Let $(E_y, E_z) in "BA"$ and $kappa in [K_"lo", K_"top"]$. In the closed nonnegative octant:
+ _Below the Bautin curve_ ($E_z < E_B (E_y)$) there is a fold gain $kappa_F in (K_"lo", kappa_H)$. The nonconstant periodic orbits are: none for $kappa < kappa_F$; one for $kappa = kappa_F$; two for $kappa_F < kappa < kappa_H$ (a hyperbolic saddle cycle inside a hyperbolic attracting cycle); one, attracting, for $kappa_H <= kappa <= K_"top"$.
+ _At and above the Bautin curve_ ($E_z >= E_B$): none for $kappa <= kappa_H$, and one hyperbolic attracting cycle for $kappa > kappa_H$. There is no fold and no saddle cycle.
+ _One branch, with an explicit unfolding._ All these orbits lie on one branch parametrized by $s in (0, 7 times 10^(-4)]$. Its gain $K(s; E)$ is real-analytic, $K(0; E) = kappa_H (E_y)$, and for $0 <= s <= s_C (E)$, where $s_C >= 8 times 10^(-6)$,
$ K(s; E) - kappa_H - K_s (0; E) s in [19.73077678, 40.02743722] dot s^2 / 2, $
$ K_s (0; E) = q (E_z - E_B) "for some" q in [28.46524494, 29.67801202]. $
Beyond $s_C$ the gain increases.]

Item 3 is the two-parameter unfolding of the Bautin point in the original three-dimensional system, with an explicit remainder and an explicit domain of validity. It replaces the usual truncated normal form, so no remainder estimate for the normal form is needed.

_Proof idea._ The $s$-chart is cut into 16 columns in $E_z$ and 502 cells in $s$. In each column the cells near $s = 0$ prove $K'' > 0$ (convex) and the remaining cells prove $K' > 0$ (increasing), uniformly over the whole column. A convex-then-increasing function has at most one minimum, and the sign of $K_s (0;E)$ decides whether that minimum lies inside the chart (below the Bautin curve) or at $s = 0$ (at and above it). A $delta$-chart with 135 cells connects the $s$-chart to the global exclusion pieces: 613 exterior strips, 313 cells on the half-line and a cone certificate near $p$. Stability follows from certified bounds $op("tr") D P >= 0.6315$ and $det D P <= 0.2806$ of the return map on every cycle cell, together with the sign of $K'$. A Taylor bound shows that the gain never drops below $5.1923075979 > K_"lo"$ on the branch, so no cycle escapes through the bottom of the slab. #h(1fr) $square$

#figure(image("figs/bautin_diagram.png", width: 80%),
  caption: [Bifurcation diagram at the Bautin point: gain $kappa - kappa_H$ against $E_z - E_B$. Orange boxes: _certified_ fold enclosures from the $s$-chart columns; blue box: certified fold enclosure from the last width box; light band: the certified uniform bound of Theorem 10. The fold surface ends at the Bautin point; to its right there is no fold.]) <fig-diagram>

== Scaling laws

#thm[Theorem 10][computer-assisted][
Below the Bautin curve, uniformly over $"BA"$,
$ kappa_H - kappa_F &in [10.12143452, 22.32006390] dot (E_B - E_z)^2, \ s_F &in [0.7111433289, 1.504148181] dot (E_B - E_z), $
where $s_F$ is the squared amplitude of the fold cycle. As $E_z$ increases to $E_B$,
$ (kappa_H - kappa_F) / (E_B - E_z)^2 &-> C_"sep" in [14.1396282315, 14.1409831048], \ s_F / (E_B - E_z) &-> C_"amp" in [0.972737361676, 0.972826515325]. $
Exactly at the Bautin width the cycle born at $kappa_H$ has amplitude growing like $(kappa - kappa_H)^(1\/4)$, instead of the usual $(kappa - kappa_H)^(1\/2)$.]

The proof uses the quadratic model of Theorem 9: the fold is the minimum of $kappa_H + K_s s + K_(s s) s^2 \/ 2$, at depth $K_s^2 \/ (2 K_(s s))$. The uniform constants differ from the limits by at most a factor of 1.6, because the second-derivative enclosures on the cells are fairly wide.

There is a useful cross-check. The second derivative $K_(s s) (0; E_B)$ can also be predicted from the closed-form $l_2$. The two values agree to a relative difference below $5.1 times 10^(-5)$. The normal-form prediction of the limit constant, $(omega\/alpha')(d l_1 \/ d E_z)^2 \/ (4|l_2|)$, lies in $[14.1402667909, 14.1403445155]$, inside the certified interval for $C_"sep"$. So the leading-order normal form is asymptotically exact here, even though we never use it in a proof.

#figure(image("figs/bautin_separation.png", width: 100%),
  caption: [Left: the fold–Hopf gap $kappa_H - kappa_F$ against the distance $E_B - E_z$ to the Bautin width (logarithmic axes). Blue: certified enclosures from the width boxes; orange: certified enclosures from the $s$-chart; band: certified uniform bound; dashed: certified limit $C_"sep" (E_B - E_z)^2$. Right: the gain $K(s; E) - kappa_H$ along the branch for three columns; markers are certified values at cell centres, bands are the certified quadratic model.]) <fig-separation>

== The union

#thm[Corollary 11][computer-assisted][
Theorems 4 and 9 together classify all periodic orbits, for every width pair in
$ U = [2\/5, 23\/50] times [429\/1000, 4312\/10^4] $
and every gain in the slab of its box, without gaps. Below the Bautin curve the system is bistable between the fold and the Hopf surface. At and above it there is no fold and no saddle cycle. The fold surface is one real-analytic surface, and it meets the Hopf surface exactly along the Bautin curve, with quadratic contact.]

The two certified regions meet at the face $E_z = 431041\/10^6$, and the two independent fold enclosures on that face overlap ($kappa_F in [5.192307606099, 5.192307632572]$ there).

= Global attractor and basins <sec-global>

The counts determine the global dynamics. The argument uses Lemma 2, the Poincaré–Bendixson theorem for competitive systems @hirsch @hirsch90 @smith, the Hartman–Grobman theorem and the reduction principle at $p$ @kuznetsov, and the Butler–McGehee lemma @freedman @smith-waltman.

#thm[Theorem 12][computer-assisted, using classical theorems][
Let $(E_y, E_z) in "BA"$ and $kappa in [K_"lo", K_"top"]$.
+ If there is no cycle, every orbit in $Omega$ converges to $p$.
+ In the bistable window, the global attractor is the closed disk bounded by $C_a$. Every orbit converges to $p$, to $C_s$ or to $C_a$. The basins of $p$ and of $C_a$ are open, and in the open octant their common boundary is the stable manifold of the saddle cycle $C_s$, a two-dimensional surface.
+ Above the Hopf surface (and on it, below the Bautin curve), $C_a$ attracts every orbit except those on one curve of orbits that converge to $p$.
+ At the fold, every orbit converges to $p$ or to the fold cycle.]

The same picture was proved earlier at $E_y = E_z = 0.43$, $e = 5.292434$ @upadhyay-bistability, where the global attractor is a closed topological disk bounded by $C_a$.

#plain[In the bistable window phase space is split in two. Orbits that start "inside" the unstable cycle, in the sense of the stable manifold of $C_s$, come to rest; all others end on the stable oscillation. Near the Bautin width the part of the attractor that comes to rest is very small: it is a disk whose extent along the line $x = 1\/2$ is less than $2 sqrt(s_F)$, which shrinks like $sqrt(E_B - E_z)$.]

= Verification and reproducibility <sec-verify>

The Bautin-box certificates are listed below; the earlier stages have similar ledgers.

#align(center)[#set text(size: 9pt)
#table(columns: (1.6fr, 1fr, 2.3fr), stroke: none, inset: 4pt, align: left,
  table.hline(), [*certificate*], [*size*], [*content*], table.hline(),
  [Bautin curve], [159 pieces], [zero of $l_1$, transversality, sign of $l_2$],
  [exterior strips], [613], [all excluded],
  [cells on $R$], [313], [all excluded],
  [cone near $p$], [$2 times 299$ knots], [all pass],
  [$delta$-chart], [135 cells], [67 with a unique cycle, 8 excluded, 60 outside the slab],
  [$s$-chart], [502 cells], [16 columns: 189 convex, 313 increasing],
  [joins], [486 + 15], [overlaps between neighbouring cells and columns],
  [Floquet bounds], [67 cells], [$op("tr") D P >= 0.6315$, $det D P <= 0.2806$],
  table.hline())]

*Replay.* For every stage, continuous integration recomputes each certificate from its recorded inputs and compares the result with the record. For the Bautin box, the final runs passed all 40 jobs and replayed every entry of every ledger on seven CPU models. A sample was also replayed before the result was committed.

*Negative controls.* For the Bautin box, 61 deliberate corruptions of the certificate data were all rejected, and 12 soundness probes behaved as required. For example, a test cell placed below the fold surface was excluded, and a bracket that misses $E_B$ certified no sign change. The Lean development of this stage has 73 theorems; 68 use no axioms at all, and none uses `sorry` or unchecked evaluation. The kernel rejected ten corrupted copies of the Lean development: eight of the ledger and two of the exact Hopf algebra.

*Floating point.* The validated enclosures start from floating-point guesses. These guesses depend on the CPU, so the numerical libraries are pinned to fixed kernels. A wrong guess can only make a certificate fail, never make a false one pass, because every enclosure is computed with outward rounding.

*Failed attempts.* All failed attempts are kept in the repository. Two instructive examples: stability bounds computed in the physical coordinates failed for 37 of the 67 cycle cells of the Bautin box (all of them small cycles), and succeeded in the blown-up chart; and the approach to the Bautin width by smaller and smaller width boxes failed for the reason given by Proposition 5.

*A correction.* Earlier documents of this project gave the Bautin width as $E_B approx 0.4311067$. The certified value is $E_B approx 0.43110601$. No certificate used the wrong value.

= Limitations and open problems <sec-open>

The results are limited in the following ways.

- *Gain range.* Each count holds for gains in an explicit slab around the fold and the Hopf threshold. For example, in the Bautin box the slab has width about $4.5 times 10^(-6)$ around $kappa_H = 135\/26$. Far above the Hopf threshold, large cycles are not excluded or counted. Uniqueness of the cycle for large gains is open.
- *Width range.* Outside $U$ the counts are open. Only the local picture of Proposition 8 extends to all $E_y in (0, 23\/50]$.
- *Basins at the fold.* At the fold gain only the limit sets are classified, and the extent of the separating surface outside the attractor is not measured.
- *Formal verification.* Lean checks finite bookkeeping and exact algebra. It does not check the validated integration or the analytical lemmas.
- *Sharp constants.* A third-derivative enclosure of $K$ in $s$ would tighten the uniform constants of Theorem 10 toward the limits.
- *Physical meaning.* The results are mathematical statements about @eq-model with the stated parameters. They are not experimental evidence about any physical system.

The main obstacle to larger parameter regions is no longer the Bautin point, since the $s$-chart is uniform across it. It is the cost of the global exclusion over wide parameter ranges.

= Conclusion

For one three-dimensional feedback system we have turned the local Hopf and Bautin pictures into exact global statements in explicit parameter regions. The key ideas are simple. The competitive structure reduces cycle counting to fixed points of a one-dimensional map. Positive Floquet multipliers leave folds as the only way cycles can appear. Blow-up charts handle the small cycles near the equilibrium. Near the Bautin point the right variable is the squared amplitude: in that variable the degenerate Hopf point is an ordinary fold, and the first Lyapunov coefficient is a short exact formula in the slope and curvature of one gate. Validated computation then supplies finitely many inequalities, and exact rational bookkeeping combines them into theorems.

= Data and reproduction

All code, ledgers, logs, failed attempts and machine-readable acceptance decisions are in the public repository #link(repo)[github.com/reggaesharkk/physics-v1-dynamical-sector]. The stages are on the branches `research/global-dynamics-closure` and `research/exact-global-cycle-count` (Theorems 1–2), `research/global-slab-classification` and `research/fold-hopf-global-classification` (Theorem 3), `research/three-parameter-bifurcation-classification` (Theorem 4) and `research/bautin-unfolding-closure` (Theorems 9–12, commit `efce7fb`). Each directory has a README with exact commands and SHA-256 manifests. The main tools are Python 3.13 with python-flint 0.9.0 (Arb), CAPD for the $s$-chart, SymPy for the exact coefficients and Lean 4.35.0.

#v(4pt)
#bibliography("refs.yml", title: "References", style: "ieee")

#v(6pt)
#text(size: 8.5pt)[© 2026 Prince Upadhyay. All Rights Reserved. Research preprint.]
