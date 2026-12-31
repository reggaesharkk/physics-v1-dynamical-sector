"""Kappa slab registry for the Bautin box: research/widths/wslab.py, unchanged,
executed with one additional entry, SLABS['BA'].

BA = [2/5, 23/50] x [431041/10^6, 4312/10^4] (wconfig.py of this directory)
straddles the Bautin width E_B ~ 0.4311060 (bautin_locate.py).  Its kappa slab
is the B25 slab: for E_z < E_B the fold surface satisfies kappa_F >= kappa_H
- 6.1e-8 (Theorem BA, this directory), far above K_LO = 5.1923059; for
E_z >= E_B there is no fold.  K_TOP = 5.1923104 as in every width box.
"""
import os
_PATH = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'widths', 'wslab.py'))
_SRC = open(_PATH).read()
_ANCHOR = "    'B25': (Fr(51923059, 10**7), Fr(51923104, 10**7), 2),\n}"
assert _SRC.count(_ANCHOR) == 1, 'research/widths/wslab.py changed: update this registry'
_SRC = _SRC.replace(_ANCHOR, "    'B25': (Fr(51923059, 10**7), Fr(51923104, 10**7), 2),\n"
                    "    'BA': (Fr(51923059, 10**7), Fr(51923104, 10**7), 2),\n}")
# Chart extension of BA (FAILED.md B18): with CHART_EXT = 2/100 the physical
# cells above y = 7.919156 (delta >= 0.0808) could not exclude the slab; the
# chart covers delta <= D_EXT = D_TOP + 3/100 = 0.0821411248721 and the physical
# ledger ends at Y_STAR_W = Y_STAR - 3/100 = 7.917858875128.
_ANCHOR2 = "EXTS = {'B10': Fr(27, 1000), 'B11': Fr(58, 1000), 'B12': Fr(58, 1000)}"
assert _SRC.count(_ANCHOR2) == 1, 'research/widths/wslab.py changed: update this registry'
_SRC = _SRC.replace(_ANCHOR2, "EXTS = {'B10': Fr(27, 1000), 'B11': Fr(58, 1000), 'B12': Fr(58, 1000), "
                    "'BA': Fr(3, 100)}")
exec(compile(_SRC, _PATH, 'exec'))
