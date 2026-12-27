"""The kappa slab of the width-box certificates (kappa = e tanh(1/E_z)), per box.

K_LO lies below the fold surface kappa_F(E) and K_TOP above the Hopf surface
kappa_H(E_y) = 135/26 + O(1e-14) for every width in the box; both facts are
certified by the chart ledger (wchart.py, checked in wassemble.py) and
Lemma H-kappa (hopf_surface.py).
CONE_PARTS: the zone P- comparison pieces are certified on CONE_PARTS equal
kappa sub-slabs (the plan is the same for every part; FAILED.md W1).
Box tag from BOX_TAG (default B1); tags without an entry use the B1 slab.
"""
import os
from fractions import Fraction as Fr

SLABS = {
    'B1': (Fr(51922898, 10**7), Fr(51923104, 10**7), 4),
    # E_z range ten times wider: the fold surface moves by about 0.031 * 1e-4
    'B2': (Fr(51922860, 10**7), Fr(51923104, 10**7), 5),
    # adjacent box above B2: kappa_F(4301/10^4) >= 5.1922934 - 1e-7 (B2 bound
    # and d kappa_F/d E_z > 0), so K_LO sits about 1.4e-6 below the fold
    'B3': (Fr(5192292, 10**6), Fr(51923104, 10**7), 4),
    # kappa_F(4303/10^4) >= 5.192293360214 + 0.018938 * 2e-4 >= 5.19229715
    # (Corollary W-U face bound and the B3 slope bound)
    'B4': (Fr(5192296, 10**6), Fr(51923104, 10**7), 4),
    # boxes below B2 (fold survey survey/fold_survey.py, no proof weight; the
    # chart ledger certifies kappa_F > K_LO): kappa_F(4295/10^4) ~ 5.1922713,
    # kappa_F(4297/10^4) ~ 5.1922798, kappa_F(4293/10^4) ~ 5.1922617,
    # kappa_F(4291/10^4) ~ 5.1922510, kappa_F(429/1000) ~ 5.1922452;
    # cone sub-slabs of width <= 5e-6
    'B5': (Fr(5192268, 10**6), Fr(51923104, 10**7), 9),
    'B8': (Fr(5192277, 10**6), Fr(51923104, 10**7), 7),
    'B9': (Fr(5192268, 10**6), Fr(51923104, 10**7), 9),
    'B10': (Fr(5192258, 10**6), Fr(51923104, 10**7), 11),
    'B11': (Fr(5192247, 10**6), Fr(51923104, 10**7), 13),
    'B12': (Fr(5192241, 10**6), Fr(51923104, 10**7), 14),
    # box above B4, toward the Bautin width: kappa_F(21523/50000) >=
    # 5.192298483803 + 0.0153 * 1.6e-4 >= 5.19230093 (B4 bounds), and the
    # fold surface increases in E_z, so K_LO = 5.1923 lies below the fold;
    # floating-point survey: kappa_F(0.43046) ~ 5.1923018, kappa_F(0.43058) ~ 5.1923038
    'B13': (Fr(51923, 10**4), Fr(51923104, 10**7), 3),
    # next box toward the Bautin width (relative width 0.19); survey
    # kappa_F(0.43058) ~ 5.1923038, kappa_F(0.43068) ~ 5.1923051
    'B14': (Fr(5192302, 10**6), Fr(51923104, 10**7), 2),
    # survey kappa_F(0.43068) ~ 5.1923051, kappa_F(0.43076) ~ 5.1923060
    'B15': (Fr(51923034, 10**7), Fr(51923104, 10**7), 2),
    # next box (relative width 0.17): kappa_F(10769/25000) >= 5.192305118828 +
    # 0.0086 * 8e-5 >= 5.1923058 (B15 bounds); survey and fit
    # 14.09 (E_B - E_z)^2: kappa_F(0.43076) ~ 5.1923060, kappa_F(0.43082) ~ 5.1923065
    'B16': (Fr(51923042, 10**7), Fr(51923104, 10**7), 2),
    # next box (relative width 0.17): kappa_F(21541/50000) >= 5.192305993806 +
    # 0.0072 * 6e-5 >= 5.1923064 (B16 bounds); fit 14.09 (E_B - E_z)^2:
    # kappa_F(0.43082) ~ 5.1923065, kappa_F(0.43087) ~ 5.1923069
    'B17': (Fr(51923047, 10**7), Fr(51923104, 10**7), 2),
    # next box (relative width 0.17): kappa_F(43087/100000) >= 5.192306531531 +
    # 0.0059 * 5e-5 >= 5.1923068 (B17 bounds); fit 14.09 (E_B - E_z)^2:
    # kappa_F(0.43087) ~ 5.1923069, kappa_F(0.43091) ~ 5.1923071
    'B18': (Fr(51923051, 10**7), Fr(51923104, 10**7), 2),
    # next box (relative width 0.15): kappa_F(43091/100000) >= 5.192306902055 +
    # 0.0049 * 4e-5 >= 5.1923071 (B18 bounds); fit 14.09 (E_B - E_z)^2:
    # kappa_F(0.43091) ~ 5.1923071, kappa_F(0.43094) ~ 5.1923073
    'B19': (Fr(51923053, 10**7), Fr(51923104, 10**7), 2),
    # next box (relative width 0.18): kappa_F(21547/50000) >= 5.192307148127 +
    # 0.0042 * 3e-5 >= 5.1923072 (B19 bounds); fit 14.09 (E_B - E_z)^2:
    # kappa_F(0.43094) ~ 5.1923073, kappa_F(0.43097) ~ 5.1923074
    'B20': (Fr(51923055, 10**7), Fr(51923104, 10**7), 2),
    # the remaining part (43097/100000, 431/1000] in two boxes (relative widths 0.15 and
    # 0.09; the B20 curvature margins are smaller than those of B19):
    # kappa_F(43097/100000) >= 5.192307301624 + 0.0034 * 3e-5 >= 5.1923074 (B20 bounds);
    # fit 14.09 (E_B - E_z)^2: kappa_F(0.43099) ~ 5.1923075, kappa_F(0.431) ~ 5.1923075
    'B21': (Fr(51923056, 10**7), Fr(51923104, 10**7), 2),
    'B22': (Fr(51923057, 10**7), Fr(51923104, 10**7), 2),
    # beyond W (relative width 0.14): kappa_F(431/1000) >= 5.192307501714 +
    # 0.00284 * 1e-5 >= 5.19230753 (B22 bounds); fit 14.09 (E_B - E_z)^2 with
    # E_B ~ 0.431106: kappa_F(0.431015) ~ 5.19230758, kappa_F(0.431028) ~ 5.19230761
    'B23': (Fr(51923058, 10**7), Fr(51923104, 10**7), 2),
    'B24': (Fr(51923058, 10**7), Fr(51923104, 10**7), 2),
    # kappa_F(107757/250000) ~ 5.19230761 (fit 14.09 (E_B - E_z)^2)
    'B25': (Fr(51923059, 10**7), Fr(51923104, 10**7), 2),
}
TAG = os.environ.get('BOX_TAG') or 'B1'
K_LO, K_TOP, CONE_PARTS = SLABS.get(TAG, SLABS['B1'])
# The cone is also certified on CONE_EZ equal E_z sub-boxes when the E_z
# range of the box is too wide for its comparison signs (FAILED.md W12):
# part k covers kappa sub-slab k % CONE_PARTS and E_z sub-box k // CONE_PARTS.
CONE_EZS = {'B5': 2}
CONE_EZ = CONE_EZS.get(TAG, 1)
NCONE = CONE_PARTS * CONE_EZ


def cone_index(k):
    """(kappa sub-slab index, E_z sub-box index) of cone part k."""
    if not 0 <= k < NCONE:
        raise ValueError('cone part index')
    return k % CONE_PARTS, k // CONE_PARTS

# Ray split between the physical ledger and the blow-up chart (FAILED.md W4,
# W7): the chart covers p_y - y <= D_EXT, the physical ledger ends at
# Y_STAR_W = 8 + 1e-13 - D_EXT = Y_STAR - CHART_EXT (Y_STAR as in
# research/hopf).  CHART_EXT = 2/100 except for boxes whose small-cycle branch
# leaves the slab only near or beyond D_TOP + 2/100 (B11, B12: kappa(0.072) <
# K_TOP at E_z = 429/1000 and the crossing is near 0.070 at 4291/10^4,
# floating-point survey), or whose physical cells just below Y_STAR - 2/100
# cannot be certified (B10: second-order gain enclosures too wide at
# y ~ 7.922-7.924, FAILED.md W15).  B11 and B12 use CHART_EXT = 58/1000: with
# 27/1000 their physical cells at y ~ 7.905-7.921 (delta ~ 0.079-0.094) could not
# exclude the slab (FAILED.md W16).  c2eps.wbounds uses the Cauchy bounds W1, W2
# for |delta| <= E_y U_MAX = 0.08 and W1X, W2X for |delta| <= E_y U_MAX_EXT = 0.12
# (E_y >= 2/5), so D_EXT <= 12/100 keeps every chart cell inside their range.
Y_STAR = Fr(993482359391, 125000000000)
D_TOP = Fr(8) + Fr(1, 10**13) - Y_STAR
EXTS = {'B10': Fr(27, 1000), 'B11': Fr(58, 1000), 'B12': Fr(58, 1000)}


def chart_ext(tag):
    return EXTS.get(tag, Fr(2, 100))


CHART_EXT = chart_ext(TAG)
D_EXT = D_TOP + CHART_EXT
assert D_EXT <= Fr(12, 100)
Y_STAR_W = Fr(8) + Fr(1, 10**13) - D_EXT


def part(k, n):
    """k-th of n equal closed sub-slabs (k = 0..n-1)."""
    return K_LO + (K_TOP - K_LO) * k / n, K_LO + (K_TOP - K_LO) * (k + 1) / n
