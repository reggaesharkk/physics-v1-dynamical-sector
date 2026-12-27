"""Configuration of the slab machinery for a width box and a gain slab in
the coordinate kappa = e tanh(1/E_z).

Import this module FIRST in every width-box driver.  It
  * loads the width-parameterised core modules (wcore), so that every later
    import of rigorous_return, rr4, c2flow, c2blow, c2eps, kbox, predictor or
    graphnum (also from research/slab, research/global-closure and
    research/hopf) returns the versions of research/widths;
  * fixes the kappa slab [K_LO, K_TOP] and the per-box output directory
    OUT = research/widths/box_<tag>;
  * computes the absorbing box at kappa = K_TOP for the width box (kbox.py of
    this directory; Lemma K-mono-W, WIDTHS.md: valid for every kappa in
    (0, K_TOP] and every width in the box);
  * installs the kappa slab and the box on exterior.py, slab_exterior.py and
    cone.py exactly as hopf/s2config.py does for the e slab S2;
  * registers itself as the module `s2config`, so that the reused S2 drivers
    (cells_s2, exterior_s2, cone_s2, joins_s2) run on the width box and write
    under OUT (attribute HERE).  Nothing outside research/widths is modified.
"""
import json, os, sys
from fractions import Fraction as Fr
SRC = os.path.dirname(os.path.abspath(__file__))
if SRC not in sys.path:
    sys.path.insert(0, SRC)
BOXES = {
    'B1': '2/5,23/50,42999/100000,43001/100000',    # first width box
    'B2': '2/5,23/50,4299/10000,4301/10000',        # E_z range ten times wider
    'B3': '2/5,23/50,4301/10000,4303/10000',        # next box toward the Bautin width
    'B4': '2/5,23/50,4303/10000,21523/50000',       # relative width 0.2 in E_B - E_z
    'B5': '2/5,23/50,859/2000,4299/10000',          # E_z range 4e-4: chart fails (FAILED.md W12, W13)
    # boxes below B2 with E_z range 2e-4 (B12: 1e-4); B11, B12 with the extended chart
    'B8': '2/5,23/50,4297/10000,4299/10000',
    'B9': '2/5,23/50,859/2000,4297/10000',
    'B10': '2/5,23/50,4293/10000,859/2000',
    'B11': '2/5,23/50,4291/10000,4293/10000',
    'B12': '2/5,23/50,429/1000,4291/10000',
    # box above B4 (relative width 0.19 in E_B - E_z, as B3 and B4)
    'B13': '2/5,23/50,21523/50000,21529/50000',
    'B14': '2/5,23/50,21529/50000,10767/25000',
    'B15': '2/5,23/50,10767/25000,10769/25000',
    'B16': '2/5,23/50,10769/25000,21541/50000',
    'B17': '2/5,23/50,21541/50000,43087/100000',
    'B18': '2/5,23/50,43087/100000,43091/100000',
    'B19': '2/5,23/50,43091/100000,21547/50000',
    'B20': '2/5,23/50,21547/50000,43097/100000',
    'B21': '2/5,23/50,43097/100000,43099/100000',
    'B22': '2/5,23/50,43099/100000,431/1000',
    # beyond the Proposition W box, toward the Bautin width E_B ~ 0.431106
    # (relative width about 0.14 in E_B - E_z)
    'B23': '2/5,23/50,431/1000,86203/200000',
    'B24': '2/5,23/50,86203/200000,107757/250000',
    'B25': '2/5,23/50,107757/250000,431041/1000000',   # relative width 0.17
    'P0': '43/100,43/100,43/100,43/100',            # the point E = 43/100 (self-tests)
}
TAG = os.environ.get('BOX_TAG') or 'B1'


def cone_sub_box(tag, j):
    """E_z sub-box j of the cone parts of box tag (the box itself if CONE_EZ = 1)."""
    import wslab
    n = wslab.CONE_EZS.get(tag, 1)
    if n == 1:
        if j != 0:
            raise ValueError('E_z sub-box index')
        return BOXES[tag]
    ey0, ey1, ez0, ez1 = BOXES[tag].split(',')
    a, b = Fr(ez0), Fr(ez1)
    if not 0 <= j < n:
        raise ValueError('E_z sub-box index')
    return '%s,%s,%s,%s' % (ey0, ey1, a + (b - a) * j / n, a + (b - a) * (j + 1) / n)


# CONE_EZPART = j (set only by wcone.py and verify_w.py for a cone part):
# the width box is the E_z sub-box j of the cone of this box (FAILED.md W12)
_EZPART = os.environ.get('CONE_EZPART')
if TAG in BOXES:
    _want = cone_sub_box(TAG, int(_EZPART)) if _EZPART is not None else BOXES[TAG]
    if os.environ.get('WIDTH_BOX', _want) != _want:
        raise RuntimeError('WIDTH_BOX does not match BOX_TAG ' + TAG)
    os.environ['WIDTH_BOX'] = _want
elif 'WIDTH_BOX' not in os.environ:
    raise RuntimeError('unknown BOX_TAG without WIDTH_BOX')
import wcore  # noqa: F401  (must precede every other research import)
import widths as W
from flint import arb

F2a = lambda q: arb(q.numerator) / arb(q.denominator)

# kappa slab: K_LO below the fold surface, K_TOP above the Hopf surface
# kappa_H(E_y) = 2 a_H/TP = 135/26 + O(1e-14) (Lemma W, kappa form)
from wslab import K_LO, K_TOP, CONE_PARTS, CONE_EZ, NCONE, cone_index, part as kslab_part
SLAB_FULL = (K_LO, K_TOP)
if os.environ.get('KSLAB'):                 # experiments and sub-slab runs only
    K_LO, K_TOP = (Fr(v) for v in os.environ['KSLAB'].split(','))
B, E_TOP = K_LO, K_TOP              # names used by the reused S2 drivers

OUT = os.path.join(SRC, 'box_' + TAG)
os.makedirs(OUT, exist_ok=True)
HERE = OUT                          # reused drivers write under C.HERE
CONE_PATH = os.path.join(OUT, 'cone_results.jsonl')         # first attempt (full slab, FAILED.md W1)


def cone_part_path(k, n=NCONE):
    return os.path.join(OUT, 'cone_part%dof%d.jsonl' % (k, n))

import kbox
kbox.GAIN = F2a(K_TOP)
KBOX, KLOG = kbox.iterate()
kbox.KBOX = KBOX

import slab_exterior as SX
X = SX.X
SX.E_MINUS, SX.E_PLUS = K_LO, K_TOP
SX.lo = F2a(K_LO)
SX.hi = F2a(K_TOP)
SX.S = SX.lo.union(SX.hi)
assert SX.S.lower() <= SX.lo.lower() and SX.S.upper() >= SX.hi.upper()
X.GAIN = SX.S
SX.EM = ((SX.lo + SX.hi) / 2).mid()
SX.G_HALF = max(abs(SX.S.upper() - SX.EM).upper(), abs(SX.EM - SX.S.lower()).upper())
X.KBOX = KBOX
X.KA = {k: arb(v.numerator) / arb(v.denominator) for k, v in KBOX.items()}
X.Y_L = KBOX['yl']
X._K = {k: float(v) for k, v in KBOX.items()}
X._e = float(F2a(K_TOP)) / W.T0      # float guide only (e-form gain at the box centre)
X._E = W.EY_MID
# Pad of the fences in the children of an OPEN strip (procedure parameter; the
# pad of every strip is recorded and the replay uses it).  global-closure
# halves the pad at every split; after a fence failure that moves the fence
# points toward the escape-type boundary, where the backward orbits can no
# longer be validated, so for the boxes below B8 a fence failure doubles the
# pad instead, up to 2/1000 (FAILED.md W14).  B1-B4 and B8 keep the original
# rule, so their ledgers replay unchanged.
FENCE_PAD_UP = TAG in ('B9', 'B10', 'B11', 'B12')
if FENCE_PAD_UP:
    def _children(rec):
        y0, y1 = Fr(rec['y0']), Fr(rec['y1'])
        ym = (y0 + y1) / 2
        p = rec.get('pad', 2e-3)
        pad = min(2 * p, 2e-3) if rec.get('why') == 'fence' else p / 2
        full = rec.get('method') != 'fences+ribbon' and rec.get('why') != 'fence'
        return [dict(y0=str(y0), y1=str(ym), pad=pad, try_full=full),
                dict(y0=str(ym), y1=str(y1), pad=pad, try_full=full)]
    X.children = _children
import cone
cone.GAIN = SX.S
import wext
wext.install(SX, X)            # exterior ribbons with E_z tracked (FAILED.md W2)
import slab_cells as _SC
wext.install_cells(_SC)        # physical stage 1 with E_z tracked (FAILED.md W2)


# p_y in [8, 8 + 1e-14] is assumed by slab_pcells.zrange and blowup_ext.fence_c
import rigorous_return as _R
assert _R.PY_LO.lower() >= 8 and _R.PY.upper() < 8 + arb(10) ** -14 and _R.PY_HI.upper() < 8 + arb(10) ** -14


class _NoCone:
    """Stands in for the cone knots until this box's cone ledger exists: any
    use raises ArithmeticError (the cell is then OPEN, never certified)."""

    def __getitem__(self, k):
        raise ArithmeticError('no cone ledger for box ' + TAG)


import slab_pcells as _PC
_PC.KNOTS = _NoCone()        # never the e-slab knots of research/slab


def load_cone_parts():
    """Knots valid for every kappa in the full slab and every width in the box:
    each of the NCONE = CONE_PARTS x CONE_EZ part ledgers must certify the
    whole plan (load_knots checks PASS, plan identity and coverage) for its
    kappa sub-slab and its E_z sub-box; for each E_z sub-box the kappa
    sub-slabs must tile [K_LO, K_TOP], and the E_z sub-boxes must tile the
    E_z range of the box with the E_y range of the box."""
    import slab_pcells as PC
    if _EZPART is not None:
        raise ArithmeticError('cone ledger loaded in a sub-box run')
    knots = None
    cover = {}
    for k in range(NCONE):
        i, j = cone_index(k)
        path = cone_part_path(k)
        lines = [json.loads(l) for l in open(path)]
        for d in lines:
            if d.get('kslab') != [str(v) for v in kslab_part(i, CONE_PARTS)] or d.get('wbox') != cone_sub_box(TAG, j):
                raise ArithmeticError('cone part record with other slab or box')
        kn = PC.load_knots(path)
        if knots is not None and kn != knots:
            raise ArithmeticError('cone parts give different knots')
        knots = kn
        cover.setdefault(j, []).append(kslab_part(i, CONE_PARTS))
    for j, cv in cover.items():
        if cv[0][0] != SLAB_FULL[0] or cv[-1][1] != SLAB_FULL[1] or any(a[1] != b[0] for a, b in zip(cv, cv[1:])):
            raise ArithmeticError('cone parts do not tile the slab')
    subs = [cone_sub_box(TAG, j).split(',') for j in range(CONE_EZ)]
    full = BOXES[TAG].split(',')
    if sorted(cover) != list(range(CONE_EZ)) or any(s[:2] != full[:2] for s in subs) or \
            Fr(subs[0][2]) != Fr(full[2]) or Fr(subs[-1][3]) != Fr(full[3]) or \
            any(Fr(p[3]) != Fr(q[2]) for p, q in zip(subs, subs[1:])):
        raise ArithmeticError('cone E_z sub-boxes do not tile the box')
    return knots


def use_s2_cone():
    """Point slab_pcells (and blowup_p) at the cone knots of this box."""
    import slab_pcells as PC
    try:
        PC.KNOTS = load_cone_parts()
    except (OSError, ArithmeticError):
        PC.KNOTS = _NoCone()
    return PC


def describe():
    return dict(box=W.describe(), kappa=[str(K_LO), str(K_TOP)], kbox={k: str(v) for k, v in KBOX.items()},
                out=OUT)


sys.modules['s2config'] = sys.modules[__name__]
