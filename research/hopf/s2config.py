"""Configuration of the slab machinery for the upper gain slab S2 = [b, e_top].

Import this module BEFORE any of slab_cells, slab_pcells, slab_cone, blowup_*:
it imports slab_exterior (which installs the gain ball on exterior.py) and
replaces the gain slab S by S2, the attractor box K' by K'' (kbox iterated at
gain e_top; Lemma K''-mono, see CHAIN.md), and the zone P- cone knots by the
S2 cone ledger when it exists.  Nothing in research/slab is modified on disk;
all S2 outputs are written under research/hopf.
"""
import os, sys
from fractions import Fraction as Fr
HERE = os.path.dirname(os.path.abspath(__file__))
SLAB = os.path.join(HERE, '..', 'slab')
GC = os.path.join(HERE, '..', 'global-closure')
for p in (SLAB, GC, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)
import fpenv
fpenv.ensure()
from flint import arb

B = Fr(5292434, 10**6)              # lower end of S2 = upper end of S (Theorem S)
E_TOP = Fr(5292445, 10**6)          # above the Hopf gain e_H = 5.29244219387...
CONE_PATH = os.path.join(HERE, 'cone_s2_results.jsonl')

import kbox
kbox.GAIN = arb(E_TOP.numerator) / E_TOP.denominator
KBOX2, _ = kbox.iterate()
kbox.KBOX = KBOX2

import slab_exterior as SX
X = SX.X
SX.E_MINUS, SX.E_PLUS = B, E_TOP
SX.lo = arb(B.numerator) / B.denominator
SX.hi = arb(E_TOP.numerator) / E_TOP.denominator
SX.S = SX.lo.union(SX.hi)
assert SX.S.lower() <= SX.lo.lower() and SX.S.upper() >= SX.hi.upper()
X.GAIN = SX.S
SX.EM = ((SX.lo + SX.hi) / 2).mid()
SX.G_HALF = max(abs(SX.S.upper() - SX.EM).upper(), abs(SX.EM - SX.S.lower()).upper())
X.KBOX = KBOX2
X.KA = {k: arb(v.numerator) / arb(v.denominator) for k, v in KBOX2.items()}
X.Y_L = KBOX2['yl']
X._K = {k: float(v) for k, v in KBOX2.items()}
import cone
cone.GAIN = SX.S


def use_s2_cone():
    """Point slab_pcells (and blowup_p) at the S2 cone ledger."""
    import slab_pcells as PC
    PC.KNOTS = PC.load_knots(CONE_PATH)
    return PC
