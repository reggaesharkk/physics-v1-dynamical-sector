"""Lemma K' (a-priori box for the global attractor), outward-rounded.

Width-parameterised version of global-closure/kbox.py: tanh(y/E) uses E_y,
and e tanh(z/E) = kappa rho(z) with rho(z) = tanh(z/E_z)/tanh(1/E_z) and the
gain coordinate kappa = e tanh(1/E_z) (widths.py).  GAIN is a kappa value;
every sign below is certified for all (E_y, E_z) in the width box.  The
monotonicity statements used (phi increasing in z, psi with a unique root
above 1, u and v increasing) hold for every pair of positive widths.

Facts used: A is a nonempty compact invariant set contained in the closed box
0 <= x <= 1, 0 <= y <= 10, z >= 0 (repository fact F1).  If a coordinate c
attains its extremum over A at q, the orbit of q stays in A, so c'(q) = 0.

  x' = 0  <=>  x = u(z) := z/(1+z);
  y' = 0  <=>  x(10-y) = tanh(y/E)   (y = v(x), unique, increasing in x);
  z' = 0  <=>  z - 1 = e tanh(z/E) H, H = (x(10-y) - tanh(y/E))/2.

Given a box Kn containing A with H in [Hl, Hh] on Kn, Hl < 0 < Hh:
  z_min >= root of z - 1 - e tanh(z/E) Hl   (strictly increasing in z),
  z_max <= root of z - 1 - e tanh(z/E) Hh   (unique root above 1: the map
           z -> 1 + e Hh tanh(z/E) is concave increasing with value 1 at 0),
  x in [u(z_min), u(z_max)],  y in [v(x_min), v(x_max)].
Each bound is certified by a strict sign of the defining function at a
rational point, so every iterate is a box containing A.
"""
import os as _os, sys as _sys
_HERE = _os.path.dirname(_os.path.abspath(__file__))
if _HERE not in _sys.path:
    _sys.path.insert(0, _HERE)
from fractions import Fraction as Fr
from flint import arb, ctx
from widths import EY, rho0

ctx.prec = 200
GAIN = None                     # set by the caller (a kappa value) before iterate()
DEN = 10**9


def A(q):
    return arb(q.numerator) / arb(q.denominator)


def certify(cond, msg):
    if not cond:
        raise ArithmeticError(msg)


def lower_rational(val):
    """Rational strictly below the ball val (val's lower endpoint rounded down)."""
    return Fr(int((val.lower() * DEN).floor().unique_fmpz()) - 1, DEN)


def upper_rational(val):
    return Fr(int((val.upper() * DEN).ceil().unique_fmpz()) + 1, DEN)


def bisect_root(fun, lo, hi, increasing=True, iters=80):
    """Float-guided bracket [a, b] of a root of fun, certified by strict signs."""
    a, b = lo, hi
    for _ in range(iters):
        mid = (a + b) / 2
        v = fun(A(mid))
        if (v < 0) == increasing:
            a = mid
        else:
            b = mid
    return a, b


def H_range(K):
    xl, xu, yl, yu = (A(K[k]) for k in ('xl', 'xu', 'yl', 'yu'))
    Hl = (xl * (10 - yu) - (yu / EY).tanh()) / 2
    Hh = (xu * (10 - yl) - (yl / EY).tanh()) / 2
    return Hl, Hh


def push(fun, x, sign, good, step=Fr(1, DEN)):
    """Move x by sign*step, doubling the step, until good(fun(A(x))) holds
    (needed with width balls: the float-guided bracket is only a guide, and
    the enclosure of fun at the bracket end can still contain 0)."""
    for _ in range(80):
        if good(fun(A(x))):
            return x
        x = x + sign * step
        step *= 2
    return x


def step(K):
    Hl, Hh = H_range(K)
    certify(Hl < 0 and Hh > 0, 'H sign')
    # z_min: phi(z) = z - 1 - e tanh(z/E) Hl increasing; need phi(zl) < 0
    phi = lambda z: z - 1 - GAIN * rho0(z - 1) * Hl
    a, _ = bisect_root(phi, Fr(0), Fr(2))
    zl = push(phi, Fr(int(a * DEN), DEN), -1, lambda v: v < 0)
    certify(phi(A(zl)) < 0, 'zl')
    psi = lambda z: z - 1 - GAIN * rho0(z - 1) * Hh
    _, b = bisect_root(psi, Fr(1), Fr(40))
    zu = push(psi, Fr(-(-b * DEN // 1), DEN), +1, lambda v: v > 0)
    certify(psi(A(zu)) > 0, 'zu')
    # x bounds (u increasing)
    xl = lower_rational(A(zl) / (1 + A(zl)))
    xu = upper_rational(A(zu) / (1 + A(zu)))
    # y bounds: g(x,y) = x(10-y) - tanh(y/E) strictly decreasing in y, increasing in x
    for key, x in (('yl', xl), ('yu', xu)):
        g = lambda y, x=x: A(x) * (10 - y) - (y / EY).tanh()
        a, b = bisect_root(lambda y: -g(y), Fr(0), Fr(10))
        if key == 'yl':
            y = push(g, Fr(int(a * DEN), DEN), -1, lambda v: v > 0)
            certify(g(A(y)) > 0, key)          # y < v(xl) <= y_min
        else:
            y = push(g, Fr(-(-b * DEN // 1), DEN), +1, lambda v: v < 0)
            certify(g(A(y)) < 0, key)          # y > v(xu) >= y_max
        if key == 'yl':
            yl = y
        else:
            yu = y
    new = dict(xl=xl, xu=xu, yl=yl, yu=yu, zl=zl, zu=zu)
    # intersect with previous box (both contain A)
    return dict(xl=max(new['xl'], K['xl']), xu=min(new['xu'], K['xu']),
                yl=max(new['yl'], K['yl']), yu=min(new['yu'], K['yu']),
                zl=max(new['zl'], K['zl']), zu=min(new['zu'], K['zu']))


K0 = dict(xl=Fr(0), xu=Fr(1), yl=Fr(0), yu=Fr(10), zl=Fr(0), zu=Fr(10**6))


def iterate(n=40):
    K = dict(K0)
    hist = [K]
    for _ in range(n):
        K = step(K)
        hist.append(K)
    return K, hist


if __name__ == '__main__':
    GAIN = arb(_sys.argv[1]) if len(_sys.argv) > 1 else arb(5192308) / 10**6
    KBOX, _HIST = iterate()
    import json
    for i, K in enumerate(_HIST[:6] + _HIST[-1:]):
        print(i if i < 6 else len(_HIST) - 1, {k: float(v) for k, v in K.items()})
    print(json.dumps({k: str(v) for k, v in KBOX.items()}))
    # the final box is the one used by the exterior ledger (Y_L) and by the NEON-01 threshold audit
    certify(KBOX['yl'] > Fr(3) and KBOX['yu'] < Fr(897, 100) and KBOX['zl'] > Fr(139, 1000), 'final box')
    print('KBOX_PASS')
