# Mean processing and transverse contraction on periodic orbits

Research note for [Appendix A v1.5](../appendix/v1.5/verification_patch_v1_5.py)
(source blob `a5dd327416924b11dfedf8be2ac23a09149b8f3a`). This is a mathematical derivation for review, with no priority claim.

Write $I$ for the state called `I_dot` in the code, $H$ for observed entropy, $s(I)=\tanh(I/\varepsilon_I)$ and $I_*=fP/g$. Assume all parameters and inputs are positive constants. The autonomous system is

$$
\begin{aligned}
\dot\gamma &= aEI(1-\gamma/\gamma_{\max})-b\gamma,\\
\dot H &= c\gamma(H_{\max}-H)-R\tanh(H/\varepsilon_H),\\
\dot I &= e s(I)\dot H+g(I_*-I).
\end{aligned}
$$

Here $R$ is the erasure rate. For every nonconstant periodic solution of period $T$ in the positive interior, the time mean of $I$ exceeds $I_*$ and the transverse Floquet multipliers obey

$$
0<\mu_1\mu_2<\exp(-(b+g)T).
$$

## Proof

If $I$ were constant, the first equation would force periodic $\gamma$ to be constant, and then the scalar autonomous second equation would force constant $H$. Thus $I$ varies.

Let brackets denote uniform time average over one period. Divide the last equation by $s$ and integrate. The left side is the derivative of $\varepsilon_I\log\sinh(I/\varepsilon_I)$, and the entropy increment vanishes. Hence

$$
\langle (I-I_*)/s(I)\rangle=0.
$$

Define a probability measure $d\nu=dt/(Ts(I)\langle1/s\rangle)$. Then $\mathbb E_\nu I=I_*$. For independent samples $X,Y$ of $I$ under this measure,

$$
2\operatorname{Cov}_\nu(I,h(I))=\mathbb E[(X-Y)(h(X)-h(Y))].
$$

The sign is strictly positive for strictly increasing $h$ and strictly negative for strictly decreasing $h$, since the measure has full support in time. Taking $h=s$ gives

$$
\langle I\rangle-I_*=\langle1/s\rangle\operatorname{Cov}_\nu(I,s(I))>0.
$$

The feedback term in the divergence is $e s'(I)\dot H$ because the second equation is independent of $I$. Substitution and integration of the derivative of $\log s(I)$ give

$$
e\langle s'(I)\dot H\rangle
=g\langle1/s\rangle\operatorname{Cov}_\nu(I,s'(I))<0,
$$

since $s'$ strictly decreases for $I>0$. The rest of the divergence is

$$
-b-g-aEI/\gamma_{\max}-c\gamma-(R/\varepsilon_H)\operatorname{sech}^2(H/\varepsilon_H).
$$

Liouville's determinant formula gives the product of all multipliers as the exponential of the integrated divergence. The flow tangent supplies one multiplier equal to one. This proves the stated transverse bound.

## Stronger bound using only parameters and period

For the tanh gate define

$
m=\frac{g I_*}{g+eR/\varepsilon_I},\quad
\gamma_m=\frac{aEm}{b+aEm/\gamma_{\max}},\quad
D=b+g+\frac{aE I_*}{\gamma_{\max}}+c\gamma_m+
\frac{R}{\varepsilon_H}\operatorname{sech}^2(H_{\max}/\varepsilon_H).
$

Then, writing $\Delta=\langle I\rangle-I_*>0$,

$
\boxed{0<\mu_1\mu_2<
\exp\left[-T\left(D+
\left(\frac{aE}{\gamma_{\max}}+\frac{2g s(m)}{\varepsilon_I}\right)\Delta\right)\right]
<\exp(-TD).}
$

In particular, even dropping the gain-dependent terms gives the uniform rate
$b+g+aEI_*/\gamma_{\max}$ for every positive gain.

**Orbit minima.** At a maximum of $H$, the second equation forces $H<H_{\max}$. Thus $\dot H\ge -R$ throughout the orbit. At a minimum of $I$, use $s(I)\le I/\varepsilon_I$ to get
$0\ge g I_*-(g+eR/\varepsilon_I)I_{\min}$.
Hence $I\ge m$. At a minimum of $\gamma$, the first equation gives
$\gamma=aEI/(b+aEI/\gamma_{\max})\ge\gamma_m$ by monotonicity.

**Quantitative feedback.** For the tanh gate, $s'=(1-s^2)/\varepsilon_I$. The independent-sample formula above gives

$
-\operatorname{Cov}_\nu(I,s')=
\frac{\mathbb E[(X-Y)(s(X)-s(Y))(s(X)+s(Y))]}{2\varepsilon_I}
\ge \frac{2s(m)}{\varepsilon_I}\operatorname{Cov}_\nu(I,s).
$

Thus the mean feedback contribution is at most $-2g s(m)\Delta/\varepsilon_I$.
Insert this into the divergence formula, retain $\langle I\rangle=I_*+\Delta$, and use the orbit minima. The entropy derivative bound is strict because $0<H<H_{\max}$ and $\operatorname{sech}^2$ decreases on the positive axis. Liouville's formula yields the displayed inequalities.

## Implications and limits

A complex conjugate transverse pair has modulus below $\exp(-(b+g)T/2)$, excluding a classical Neimark–Sacker crossing along such orbits. A real multiplier may still have modulus above one. Neither existence nor global attraction follows. The mean surplus concerns a model variable; it does not establish an empirical processing benefit.

The original covariance argument (excluding the stronger tanh-specific estimate) works for any positive differentiable gate on the orbit's range with strictly increasing values and strictly decreasing derivative, using a primitive of $1/s$ and assuming a continuously differentiable vector field.
