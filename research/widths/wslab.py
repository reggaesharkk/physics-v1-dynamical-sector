"""The kappa slab of the width-box certificates (kappa = e tanh(1/E_z)).

K_LO lies below the fold surface kappa_F(E) and K_TOP above the Hopf surface
kappa_H(E_y) = 135/26 + O(1e-14) for every width in the boxes used here; both
facts are certified by the chart ledger (wchart.py) and Lemma W.
CONE_PARTS: the zone P- comparison pieces are certified on CONE_PARTS equal
kappa sub-slabs (the plan is the same for every part; FAILED.md W1).
"""
from fractions import Fraction as Fr

K_LO = Fr(51922898, 10**7)
K_TOP = Fr(51923104, 10**7)
CONE_PARTS = 4


def part(k, n):
    """k-th of n equal closed sub-slabs (k = 0..n-1)."""
    return K_LO + (K_TOP - K_LO) * k / n, K_LO + (K_TOP - K_LO) * (k + 1) / n
