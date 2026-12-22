"""Gate widths of the soft-wall system as interval parameters.

    x' = z(1-x) - x
    y' = H = (x(10-y) - tanh(y/E_y))/2
    z' = e tanh(z/E_z) H + 1 - z

E_y is the width of the y-gate (eps_H in the appendix notation) and E_z the
width of the z-gate (eps_I).  The box is read once, at import, from the
environment variable WIDTH_BOX = "ey_lo,ey_hi,ez_lo,ez_hi" (exact rationals);
the default is the point E_y = E_z = 43/100 of the earlier slab results.

Gain coordinate.  The validated modules of this directory use

    kappa = e tanh(1/E_z)        (kappa = e t,  t = tanh(1/E_z)),

so that e tanh(z/E_z) = kappa rho(z) with rho(z) = tanh(z/E_z)/t, rho(1) = 1.
Writing w = (z - 1)/E_z and tanh(A + w) = (tanh A + tanh w)/(1 + tanh A tanh w)
with A = 1/E_z,

    rho(z) = 1 + s tanh(w) / (1 + t tanh(w)),     s = (1 - t^2)/t = 2/sinh(2/E_z),

and the derivative of rho in z is sech^2(z/E_z)/(E_z t) = OR/E_z with

    OR = (1 - t^2 rho^2)/t = s - t (2 (rho - 1) + (rho - 1)^2).

Both forms are exact identities; the second evaluation is the one used, since
the width dependence of rho enters only through s tanh(w), which vanishes at
z = 1 (no dependency wrapping between t and tanh(z/E_z)).
"""
import os
from fractions import Fraction as Fr
from flint import arb, ctx

ctx.prec = 160


def A(q):
    q = Fr(q)
    return arb(q.numerator) / arb(q.denominator)


_BOX = os.environ.get('WIDTH_BOX', '43/100,43/100,43/100,43/100')
EY_LO, EY_HI, EZ_LO, EZ_HI = (Fr(v) for v in _BOX.split(','))
assert 0 < EY_LO <= EY_HI and 0 < EZ_LO <= EZ_HI
BOX = (EY_LO, EY_HI, EZ_LO, EZ_HI)
EY = A(EY_LO).union(A(EY_HI))
EZ = A(EZ_LO).union(A(EZ_HI))

# t = tanh(1/E_z) is decreasing in E_z; s = 2/sinh(2/E_z) is increasing in E_z.
# Endpoint evaluation gives the exact range (outward rounded).
TZ = (1 / A(EZ_HI)).tanh().union((1 / A(EZ_LO)).tanh())
SZ = (2 / (2 / A(EZ_LO)).sinh()).union(2 / (2 / A(EZ_HI)).sinh())
EZ_MID = float((EZ_LO + EZ_HI) / 2)
EY_MID = float((EY_LO + EY_HI) / 2)
T0 = float(((1 / A(Fr(EZ_LO + EZ_HI) / 2)).tanh()).mid())   # float guide only


def rho0(w):
    """rho at z = 1 + w (w an arb ball): 1 + s tanh(w/E_z)/(1 + t tanh(w/E_z))."""
    tw = (w / EZ).tanh()
    return 1 + SZ * tw / (1 + TZ * tw)


def orho(Rz, k):
    """Coefficient k of OR = s - t (2 (rho - 1) + (rho - 1)^2) from the Taylor
    coefficients Rz[0..k] of rho (Rz[0] includes the constant 1)."""
    rt = [Rz[0] - 1] + list(Rz[1:k + 1])
    acc = rt[0] * rt[k]
    for i in range(1, k + 1):
        acc = acc + rt[i] * rt[k - i]
    return (SZ if k == 0 else 0) - TZ * (2 * rt[k] + acc)


def describe():
    return dict(E_y=[str(EY_LO), str(EY_HI)], E_z=[str(EZ_LO), str(EZ_HI)],
                t=TZ.str(20, radius=True), s=SZ.str(20, radius=True))
