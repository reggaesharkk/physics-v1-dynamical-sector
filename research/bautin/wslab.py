"""Kappa slab registry for the Bautin box: research/widths/wslab.py, unchanged,
executed with one additional entry, SLABS['BA'].

BA = [2/5, 23/50] x [431041/10^6, 4312/10^4] (wconfig.py of this directory)
straddles the Bautin width E_B ~ 0.4311060 (bautin_locate.py).  Its kappa slab
is the B25 slab: for E_z < E_B the fold surface satisfies kappa_F >= kappa_H
- 6.1e-8 (Theorem B, this directory), far above K_LO = 5.1923059; for
E_z >= E_B there is no fold.  K_TOP = 5.1923104 as in every width box.
"""
import os
_PATH = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'widths', 'wslab.py'))
_SRC = open(_PATH).read()
_ANCHOR = "    'B25': (Fr(51923059, 10**7), Fr(51923104, 10**7), 2),\n}"
assert _SRC.count(_ANCHOR) == 1, 'research/widths/wslab.py changed: update this registry'
_SRC = _SRC.replace(_ANCHOR, "    'B25': (Fr(51923059, 10**7), Fr(51923104, 10**7), 2),\n"
                    "    'BA': (Fr(51923059, 10**7), Fr(51923104, 10**7), 2),\n}")
exec(compile(_SRC, _PATH, 'exec'))
