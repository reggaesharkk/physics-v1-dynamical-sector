"""Exact records of Arb balls (BAUTIN.md, Section 9).

exact(x):   the endpoints m - r, m + r of the ball x, as exact rationals (strings).
            Used for the boxes on which a uniqueness statement is made (Krawczyk
            boxes Y, U0): an inclusion into the recorded box is an inclusion into
            the box actually used.
outward(x): the endpoints rounded outward to a dyadic grid of 2^-GRID times the
            width (at least 2^-200 absolute); used for enclosures of results.
            Rounding outward keeps an enclosure an enclosure.
"""
from fractions import Fraction as Fr
from flint import arb

GRID = 24


def fr(a):
    """Exact rational value of an exact Arb number (radius zero)."""
    m, e = a.man_exp()
    m, e = int(m), int(e)
    return Fr(m * 2 ** e) if e >= 0 else Fr(m, 2 ** (-e))


def ends(x):
    m, r = fr(x.mid()), fr(x.rad())
    return m - r, m + r


def exact(x):
    lo, hi = ends(x)
    return [str(lo), str(hi)]


def _down(q, g):
    n = q.numerator * g.denominator // (q.denominator * g.numerator)
    return n * g


def outward(x):
    lo, hi = ends(x)
    w = hi - lo
    if w == 0:
        w = max(abs(lo), Fr(1, 2 ** 200)) * Fr(1, 2 ** 40)
    k = w.numerator.bit_length() - w.denominator.bit_length() - GRID
    g = Fr(2) ** k if k >= 0 else Fr(1, 2 ** (-k))
    g = max(g, Fr(1, 2 ** 200))
    a = _down(lo, g)
    b = -_down(-hi, g)
    assert a <= lo and hi <= b
    return [str(a), str(b)]


def interval(t):
    """Parse a recorded [lo, hi] pair into Fractions."""
    return Fr(t[0]), Fr(t[1])


def to_arb(t):
    lo, hi = interval(t)
    a = arb(lo.numerator) / lo.denominator
    b = arb(hi.numerator) / hi.denominator
    return a.union(b)


def inside(a, b):
    """[a] contained in [b] (recorded pairs)."""
    a0, a1 = interval(a)
    b0, b1 = interval(b)
    return b0 <= a0 and a1 <= b1


def strictly_inside(a, b):
    a0, a1 = interval(a)
    b0, b1 = interval(b)
    return b0 < a0 and a1 < b1
