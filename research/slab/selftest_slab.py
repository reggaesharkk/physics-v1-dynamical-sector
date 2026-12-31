"""Consistency checks of the new integrators against independent references.

 1. rr4 (gain adjoined, zero gain width) against global-closure/rigorous_return
    (Stage II integrator) on one exterior strip: the y-enclosures of the
    return must intersect.
 2. c2flow at the certified fold point: e' encloses 0 and e'' encloses the
    independently computed curvature 0.1059945522630 (second_fold.py, a
    separate state-only integrator with centred differences).
 3. Chart5 (blow-up, scale adjoined) against the physical chart: for a point
    p + delta*xi with fixed delta, (P(p + delta xi) - p)/delta must intersect
    the Chart5 return of xi.
Prints SLAB_SELFTEST_PASS.
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import fpenv
fpenv.ensure()
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from fractions import Fraction as Fr
import rr4
from rr4 import arb, arb_mat, PY
import rigorous_return as RR
import c2flow as C2
import slab_exterior as SX


def need(c, m):
    if not c:
        raise AssertionError(m)


# 1
c0 = [arb(0), (arb('3.1') - PY).mid(), (arb('4.62') - 1).mid()]
M0 = arb_mat([[0, 0], [arb('1e-3'), 0], [0, arb('1e-3')]])
o3 = RR.first_return(RR.Chart(SX.hi), c0, M0, [arb(0)] * 3, arb('18.6466'), 1684, order=12)
o4 = rr4.first_return4(rr4.Chart4(+1), c0 + [SX.hi], arb_mat([[0, 0, 0], [arb('1e-3'), 0, 0], [0, arb('1e-3'), 0], [0, 0, 0]]),
                       [arb(0)] * 4, arb('18.6466'), 1684, order=12)
need(o3['img'][1, 0].overlaps(o4['img'][1, 0]) and o3['img'][2, 0].overlaps(o4['img'][2, 0]), 'rr4 vs rigorous_return')
print('1 rr4/rigorous_return y:', o3['img'][1, 0].str(8, radius=True), o4['img'][1, 0].str(8, radius=True))
# 2
res = C2.shooting_box('7.96543831600854272845', '1.01489760628111536503', '16.03512641982357050861',
                      '5.29242459657590115242906', '1e-20', '1e-20', '1e-20', '1e-20', steps=800, order=10)
cu = C2.curvature(res)
need(cu['de'].contains(0) and cu['d2e'].contains(arb('0.1059945522630')), 'fold curvature')
print("2 c2flow e'", cu['de'].str(4, radius=True), "e''", cu['d2e'].str(8, radius=True))
# 3
d = arb('1e-3')
xi = [arb(0), arb(-1), arb('0.4326')]
o5 = rr4.first_return4(rr4.Chart5(+1), xi + [SX.hi, d], arb_mat(5, 1), [arb(0)] * 5, arb('16.019076'), 800, order=12)
cp = [arb(0), (d * xi[1]).mid(), (d * xi[2]).mid()]
op = RR.first_return(RR.Chart(SX.hi), cp, arb_mat(3, 1), [arb(0)] * 3, arb('16.019076'), 800, order=12)
for i in (1, 2):
    need((op['Pc'][i, 0] / d).overlaps(o5['Pc'][i, 0]), 'Chart5 vs physical')
print('3 Chart5/physical:', [(op['Pc'][i, 0] / d).str(10, radius=True) for i in (1, 2)], [o5['Pc'][i, 0].str(10, radius=True) for i in (1, 2)])
print('SLAB_SELFTEST_PASS')
