#set page(paper:"a4",margin:(x:26mm,y:25mm),numbering:"1",header:[#set text(size:8pt,fill:rgb("355566"))
PRINCE UPADHYAY #h(1fr) DYNAMICAL SYSTEMS   /   PREPRINT])
#set text(size:11pt)
#set par(justify:true,leading:.63em)
#show heading: set text(fill:rgb("15465b"))
#let repo="https://github.com/reggaesharkk/physics-v1-dynamical-sector/blob/3cf2181817cada4c2d9bc8ccd00b1eedd70fe61f/research/"
#let ref(file,label)=link(repo+file,text(fill:rgb("116488"),label))
#align(center)[
#text(size:20pt,weight:"bold")[A stable equilibrium and two periodic orbits in a soft-wall feedback system]
#v(6pt)
Prince Upadhyay · Independent Researcher, India · 14 December 2026 · Revised manuscript
]
#v(6pt)
*Abstract.* We exhibit a three-dimensional analytic feedback system in which a locally attracting equilibrium coexists with a saddle periodic orbit and an orbitally attracting periodic orbit. The example uses rational parameters. A validated first-return calculation separates the two primitive periods and resolves a transverse multiplier only $1.65 times 10^(-5)$ above unity. A sign change of coordinates gives an analytical bound for the strongly contracting multiplier, avoiding the loss of accuracy that can arise when computing the determinant of a nearly singular monodromy matrix. The proof works on a narrow closed gain interval and does not require an estimate of the domain of validity of a nearby generalized Hopf normal form.

= 1. The coexistence theorem
Write $(x,y,z)=(gamma,H,I)$ for the three state variables. We study the following slice of the proposed soft-wall model, with common gate width $epsilon$ and feedback gain $e$:
$ dot(x) &= z(1-x)-x, \ dot(y) &= x(10-y)/2 - tanh(y/epsilon)/2, \ dot(z) &= e tanh(z/epsilon) dot(y) + 1-z. $ 
Here $a=c=1/2$, available energy is 2, the erasure rate is $1/2$, the upper scales are 1 and 10, and $b=f=g=P_"input"=1$. Substitution of the second equation into the third defines an autonomous vector field $F$.

*Theorem 1 (computer-assisted).* Set $epsilon=43/100$ and $abs(e-5292434/1000000) <= 10^(-21)$. For every such gain, the interior $0<x<1, 0<y<10, z>0$ contains a sink and at least two distinct nonconstant periodic orbits. Their primitive periods $T$ and larger transverse multipliers $mu_+$ satisfy the following enclosures. Each smaller multiplier lies in $(0,1.2 times 10^(-7))$.

#align(center)[#set text(size:9.5pt)
#table(columns:3,stroke:none,inset:5pt,table.hline(),[*Orbit*],[*Period*],[*Larger multiplier*],table.hline(),
[Saddle],[$16.023373545604 plus.minus 7.17 times 10^(-13)$],[$1.0000165 plus.minus 2.31 times 10^(-8)$],
[Attracting],[$16.046853228080 plus.minus 6.52 times 10^(-13)$],[$0.99989330 plus.minus 7.61 times 10^(-9)$],table.hline())]

#block(fill:rgb("eef5f4"),inset:10pt,width:100%)[
*What we proved, in plain English.* Keep every setting fixed and change only where the system starts. From some starting points it settles to a steady state. From others it keeps oscillating, repeating the same motion about every 16.05 time units. There is also a shorter repeating motion. A small push in one direction grows each time around that shorter loop, so the system can follow it for a long time before drifting away. We proved that all three motions exist in the equations. We have yet to map which starting points lead to each outcome.
]

The two attractors have disjoint open basins. The theorem does not identify their full boundary or assert that the listed cycles exhaust all periodic motion.

#pagebreak()
= 2. Equilibrium and transverse spectrum
At equilibrium the third equation forces $z=1$, hence $x=1/2$. The remaining scalar equation is $10-y=2 tanh(y/epsilon)$. Its residual decreases strictly from a positive to a negative value on $[0,10]$. Denote the unique solution by $y_(star)$ and set
$ d=(10-y_(star))/2, quad m=1/4+(1-tanh^2(y_(star)/epsilon))/(2 epsilon), quad s=tanh(1/epsilon). $
Expansion of the characteristic determinant gives
$ (lambda+2)(lambda+m)(lambda+1)-e s d lambda/2. $
The cubic has positive constant term $2m$ and quadratic coefficient $3+m$. The Routh–Hurwitz inequality reduces to
$ e < e_c = 2/(s d) (2+3m-(2m)/(3+m)). $
The archived #ref("tensor.log","threshold enclosure") is $5.29244219387244 plus.minus 1.63 times 10^(-15)$. Its lower endpoint exceeds the entire gain interval. This proves the equilibrium assertion. One can also bound the equilibrium directly between 8 and $8+10^(-15)$ by substitution before evaluating the threshold.

== 2.1. A bound independent of the return-map determinant
Put $a(y)=tanh(y/epsilon)$ and $b(z)=tanh(z/epsilon)$. In coordinates $(x,-y,-z)$ the reverse variational generator, evaluated along the reversed orbit, is
$ -J = mat(delim: "[", 1+z,0,1-x; D,M,0; e b D,e b M,1-e b' dot(y)), quad D=(10-y)/2, quad M=(x+a')/2. $
On each compact interior orbit the off-diagonal entries are nonnegative and the directed graph is strongly connected. Add a constant multiple of the identity to make every entry nonnegative. In the iterated-integral expansion of the transition matrix, a directed path contributes a strictly positive term for every pair of indices. Removing the scalar shift preserves positivity.

Let $rho$ be the Perron root of the inverse monodromy. Starting the reverse equation on its positive Perron vector gives $dot(v)_1 > v_1$, hence $rho > exp(T)$. Autonomy supplies a unit multiplier. Liouville’s formula gives positive determinant, so the third inverse multiplier is real and positive. Strict Perron dominance makes $1/rho$ the smaller forward transverse multiplier. Thus
$ 0 < mu_- < exp(-T) < 1.2 times 10^(-7) $
for either period in Theorem 1. The argument needs only the interior and period checks below; it makes no assumption about the stability of the second direction.

#pagebreak()
= 3. Enclosing the flow and its derivative
We use the upward section $x=1/2$, with coordinates $(y,z)$. Each initial square has radius the 192-bit Arb midpoint of $10^(-14)$. The following rounded centers identify the boxes; the #ref("validate.py","executable certificate") gives the full input strings. Rounded values are insufficient to reconstruct the proof.

#align(center)[#table(columns:3,stroke:none,inset:5pt,table.hline(),[*Box*],[$y$],[$z$],table.hline(),[A],[7.9825335144698174],[1.0075430913449718],[B],[7.9537338741283738],[1.0199168363467481],table.hline())]

For each nominal period $T_0$ take 320 equal steps $h=T_0/320$. From an initial enclosure $X$, construct a tube by padding each component with radius $u_i$. Require $h sup abs(F_i)<u_i$ on the padded box for every component. A first exit would contradict the integral equation. All tubes pass strict interior tests.

#image("orbits.svg",width:96%)
#text(size:9pt)[*Figure 1.* Numerical trajectories at the central gain. Dots mark the upward crossings of the dotted section; the diamond marks the equilibrium. The projection illustrates the motion. The proof of separation uses return times, not the drawing.]

== 3.1. Taylor remainder
The gate derivatives satisfy $dot(a)=(1-a^2) dot(y)/epsilon$ and $dot(b)=(1-b^2) dot(z)/epsilon$. Starting each gate at its actual hyperbolic tangent reduces jet propagation to products of series. The state polynomial through order 29 uses the center. The order-30 coefficient is evaluated on the entire tube, enclosing the componentwise Taylor remainder after multiplication by $h^(30)$.

For the local transition $V$, write $J_k$ for ordinary time coefficients of the physical Jacobian. Its third row is $e b$ times the second row plus $(0,0,e b' dot(y)-1)$. Then
$ V_0=I, quad V_(k+1)=1/(k+1) sum_(j=0)^k J_j V_(k-j). $
The lower coefficients use the initial box. The tube check $norm(J)_infinity<12$ gives $norm(V-I)_infinity <= exp(12h)-1<1$. Thus the remainder recurrence can start at any intermediate time with each entry of $V-I$ in $[-1,1]$ and the state in the tube. This yields an enclosure $U$ of the derivative of the step map.

== 3.2. Controlling interval growth
Let $P$ be the fixed basis in the code and $Q=P^(-1)$. Maintain a point center $c$, center error $P delta$, total derivative $P W Q$ and initial offset box $B_0$. The mean-value formula puts all states in $c+P(delta+W Q B_0)$. With $A=Q U P$, update $W$ to $A W$ and $delta$ to $A delta+Q(Y-c_"new")$, where $Y$ encloses the step from $c$ and $c_"new"$ is its midpoint. The same box contains the segments needed for this estimate. Gain uncertainty enters every step.

#pagebreak()
= 4. First returns and fixed points
Let $Z$ enclose all endpoints at $T_0$. Extend forward and backward by $eta=10^(-11)$ using a box padded by $eta$ and the verified componentwise speed bound below one. On this tube $F_1>0$ and the interval
$ tau=(1/2-Z_1)/F_1 $
lies strictly inside $(-eta,eta)$. Integrating the first component proves existence and uniqueness of a section hit there. Its speed is enclosed by $0.0037715457 plus.minus 5.26 times 10^(-11)$ for A and $0.0099584182 plus.minus 5.19 times 10^(-11)$ for B.

For both boxes, only steps 0–3 and 317–319 can contain upward hits (zero-based indices). The first block increases from the initial hit. The last block and the extension form one strictly increasing passage. All other possible hits are downward: steps 156–161 for A and 155–160 for B. Thus the constructed map is the first upward return. Each fixed point has primitive period, and the two disjoint period intervals exclude a common orbit.

== 4.1. Section derivative and inclusion
Extend the nominal transition by a left factor differing from identity by at most $exp(12 eta)-1$ entrywise. Call the resulting enclosure $V$. Differentiating the section equation removes the unknown time derivative from the return map $Pi$:
$ D_(i j)=V_(i j)-F_i V_(1 j)/F_1, quad i,j in {2,3}. $
For $R=Pi-"Id"$ in centered section coordinates, let $C$ enclose the inverse of the midpoint of $D-I$. The center residual uses the center flow enclosure and its own time correction. Over the section square $B$ the preconditioned iteration has image inside
$ K=-C R(0)+(I-C(D-I)) B. $
The #ref("validate.log","uniform replay") gives the following outward absolute bounds for the two coordinates of $K$:
$ A: (3.77 times 10^(-16),1.63 times 10^(-16)), quad
B: (1.58 times 10^(-16),6.76 times 10^(-17)). $
Both images lie strictly inside their squares. The verifier also bounds each absolute row sum of $I-C(D-I)$ below one. The contraction theorem therefore gives a unique fixed point in each box for every allowed gain.

The larger root of the section characteristic polynomial is $("tr" D + sqrt(("tr" D)^2-4 det D))/2$. Interval evaluation gives the table on page 1. Together with Section 2 this proves Theorem 1. #h(1fr) $square$

#pagebreak()
= 5. Interpretation and reproducibility
#image("margins.svg",width:98%)
#text(size:9pt)[*Figure 2.* Certified distances from neutral stability. The dashed line marks unity. The interval radii are smaller than the plotted dots; the labels report them in millionths.]

The larger saddle multiplier exceeds unity by more than $1.6 times 10^(-5)$. The attracting cycle’s larger multiplier is below unity by more than $1.06 times 10^(-4)$. These are small but strict separations. In contrast, a nearly zero eigenvalue obtained from an ordinary floating-point monodromy can even have the wrong sign. The positive reverse flow avoids that ambiguity.

At the same width, the gain lies about $8.19 times 10^(-6)$ below the Hopf threshold. A separate #ref("independent.md","generalized Hopf analysis") places a change of criticality near width 0.431106009. This explains why two small cycles are plausible below threshold. The local normal form alone supplies no certified neighborhood reaching width 0.43. The proof above bypasses this gap by testing the original flow.

The gain interval is a lower bound on persistence. At radius $10^(-19)$ the same fixed boxes failed the inclusion test (#ref("continuation.log","trial log")). The failure says nothing about loss of the cycles. Locating a fold requires additional control of the moving periodic points and of the neutral direction. We do not claim global basin separation, uniqueness above threshold or experimental validation.

== 5.1. Reproduction record
Use #link(repo+"two-cycle.md","github.com/reggaesharkk/physics-v1-dynamical-sector") at revision
#text(size:9pt)[`3cf2181817cada4c2d9bc8ccd00b1eedd70fe61f`].
From its root, with CPython 3.12.16, run:
#block(fill:rgb("f1f4f6"),inset:9pt,width:100%)[
`python -m pip install --only-binary=:all: python-flint==0.9.0`

`python research/validate.py`
]
The validator uses FLINT 3.6.0 and 192-bit Arb arithmetic. Expect four passes: both boxes at the central gain, then both over the closed interval. The #ref("evidence/20261213-arm64/README.md","ARM64 record") reports four passes again at order 34 with precision raised to 256 bits after import. This tests the same implementation; it is not an independent integrator. The Lean lemma #ref("formal-periodic-bounds/Floquet.lean","inclusion_margin") checks a scalar row estimate. The Taylor bounds, flow correspondence and numerical enclosures remain outside the Lean kernel.

#text(size:9pt)[Source paths at this revision: #ref("continuation.log","research/continuation.log") (wider trial), #ref("independent.md","research/independent.md") (generalized Hopf calculation), #ref("validate.py","research/validate.py") and #ref("validate.log","research/validate.log") (return proof).]

== References
#text(size:9.5pt)[
F. Johansson (2017). Arb: efficient arbitrary-precision midpoint-radius interval arithmetic. _IEEE Transactions on Computers_ 66, 1281–1292. #link("https://arxiv.org/abs/1611.02831","arXiv:1611.02831").

J. Guckenheimer and Y. A. Kuznetsov (2007). Bautin bifurcation. _Scholarpedia_ 2(5), 1853. #link("https://doi.org/10.4249/scholarpedia.1853","doi:10.4249/scholarpedia.1853").

© 2026 Prince Upadhyay. All Rights Reserved. Research preprint.
]
