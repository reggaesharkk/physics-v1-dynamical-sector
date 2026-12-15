"""Exterior exclusion: no periodic orbit meets the lower ray R at y in [y_l, Y_B].

Y_B = y_a - 7/100 + 10^-9 is the lower end of Theorem B (exclusion_outer.py);
y_l is the rational lower bound of y on the attractor from Lemma K' (kbox.py),
so A has no point on {x = 1/2} with y < y_l.

Lemma F (order fences).  On the open convex set D = (0,1) x (0,10) x (0,inf)
the system is competitive in the signed coordinates (x, -y, -z) (repository fact
F1; the Jacobian signs are rechecked in EXTERIOR.md), so the backward flow
preserves the order  q <=_K a  <=>  x_q <= x_a, y_q >= y_a, z_q >= z_a
while both backward orbits stay in D.
  Upper fence a = (1/2, y0, zh): if the validated backward orbit of a stays in
  D and reaches x < x_l or y > y_u or z > z_u (outside K'), then no point of A
  lies in {x = 1/2, y >= y0, z >= zh}.
  Lower fence b = (1/2, y1, zl): if it reaches x > x_u or y < y_l or z < z_l,
  then no point of A lies in {x = 1/2, y <= y1, z <= zl}.
Proof: q in A has its whole backward orbit in A, a subset of K' inside D; the
order is preserved up to the exit time of a, at which q would be outside K'.

Ribbon test.  For a strip [y0, y1] with fences zl < zh, every point of A on
{x = 1/2} with y in [y0, y1] lies in the box {1/2} x [y0,y1] x (zl, zh).  A
periodic orbit through R gives a fixed point of the first upward return P
(repository fact F2), so it suffices that P has no fixed point in the box:
either the y-enclosure of P(box) misses [y0, y1] (test C0), or the mean-value
enclosure of l.(P(q) - q) excludes 0 (test L, Lemma 3 of THEORY.md).
If a lower fence at z = z_u succeeds, the whole strip is fence-excluded.

Floating-point computations below only choose fence heights, return times and
functionals; they carry no proof weight.
"""
import json, os, sys, time
from fractions import Fraction as Fr
import numpy as np
from multiprocessing import Pool
from rigorous_return import *
from references import CYCLES, GAIN
from kbox import KBOX

ORDER = 12
KA = {k: arb(v.numerator) / arb(v.denominator) for k, v in KBOX.items()}
Y_B = Fr(CYCLES['attracting']['y']) - Fr(7, 100) + Fr(1, 10**9)
Y_L = KBOX['yl']
TAU_MAX = Fr(8)


def F2a(q):
    return arb(q.numerator) / arb(q.denominator)


def dec(x, n=9):
    return Fr(int(round(x * 10**n)), 10**n)


# ------------------------------------------------------------ float guides
_E, _e = 0.43, float(GAIN)
_K = {k: float(v) for k, v in KBOX.items()}


def _fb(t, X):
    x, y, z = X
    H = 0.5 * (x * (10 - y) - np.tanh(y / _E))
    return [-(z * (1 - x) - x), -H, -(_e * np.tanh(z / _E) * H + 1 - z)]


def _kind(y, z):
    from scipy.integrate import solve_ivp

    def big(t, X):
        return 50 - max(abs(X[0]), abs(X[1]), abs(X[2]))
    big.terminal = True
    s = solve_ivp(_fb, (0, 10), [0.5, y, z], events=big, max_step=0.02, rtol=1e-9, atol=1e-11)
    for x, yy, zz in s.y.T:
        if x < _K['xl'] or yy > _K['yu'] or zz > _K['zu']:
            return +1
        if x > _K['xu'] or yy < _K['yl'] or zz < _K['zl']:
            return -1
    return 0


def ridge(y):
    """Float location of the boundary between upper and lower escape types."""
    lo, hi = _K['zl'], _K['zu']
    if _kind(y, hi) == -1:
        return None                      # the whole vertical line escapes low
    for _ in range(36):
        m = (lo + hi) / 2
        if _kind(y, m) == +1:
            hi = m
        else:
            lo = m
    return (lo + hi) / 2


def ret_float(y, z):
    from scipy.integrate import solve_ivp

    def ff(t, X):
        return [-v for v in _fb(t, X)]

    def sec(t, X):
        return X[0] - 0.5
    sec.direction = 1
    s = solve_ivp(ff, (0, 60), [0.5, y, z], events=sec, rtol=1e-11, atol=1e-13, max_step=0.05)
    k = [i for i, t in enumerate(s.t_events[0]) if t > 0.1][0]
    T = s.t_events[0][k]
    # derivative by central differences (guide only)
    D = np.zeros((2, 2))
    for j, (dy, dz) in enumerate(((1e-6, 0), (0, 1e-6))):
        sp = solve_ivp(ff, (0, T + 1), [0.5, y + dy, z + dz], events=sec, rtol=1e-11, atol=1e-13, max_step=0.05)
        sm = solve_ivp(ff, (0, T + 1), [0.5, y - dy, z - dz], events=sec, rtol=1e-11, atol=1e-13, max_step=0.05)
        kp = [i for i, t in enumerate(sp.t_events[0]) if t > 0.1][0]
        km = [i for i, t in enumerate(sm.t_events[0]) if t > 0.1][0]
        D[:, j] = (sp.y_events[0][kp][1:] - sm.y_events[0][km][1:]) / 2e-6
    return T, s.y_events[0][k], D


# ------------------------------------------------------------ Lemma F
def upper_exit(P):
    x, y, z = P
    return x < KA['xl'] or y > KA['yu'] or z > KA['zu']


def lower_exit(P):
    x, y, z = P
    return x > KA['xu'] or y < KA['yl'] or z < KA['zl']


def fence(y, z, mode):
    """Validated backward orbit of (1/2, y, z); mode +1 upper, -1 lower.
    Returns dict(ok, tau, face) ; ok only if the exit is certified."""
    ch = BackChart(GAIN)
    cy, cz = F2a(y) - PY, F2a(z) - 1
    c0 = [arb(0), cy.mid(), cz.mid()]
    r0 = [arb(0), arb(0, cy.rad()), arb(0, cz.rad())]
    M0 = arb_mat([[0], [0], [0]])
    test = upper_exit if mode > 0 else lower_exit
    h = Fr(1, 50)
    while h >= Fr(1, 800):
        st = {}

        def mon(k, V, X):
            P = ch.physical(entries(X))
            if test(P):
                st['k'] = k
                return True
            return False
        steps = int(TAU_MAX / h)
        try:
            Flow(ch, ORDER).run(c0, M0, r0, F2a(h * steps), steps, monitor=mon, sections=False, domain=True)
        except ArithmeticError as ex:
            # an a-priori tube that overshoots D or fails to validate is a step-size
            # problem, not a certificate failure: retry with a smaller step
            if any(s in str(ex) for s in ('step too large', 'tube', 'domain')):
                h /= 2
                continue
            return dict(ok=False, why=str(ex)[:40])
        if 'k' in st:
            return dict(ok=True, tau=str(st['k'] * h), h=str(h))
        return dict(ok=False, why='no exit')
    return dict(ok=False, why='h')


# ------------------------------------------------------------ ribbon test
def lrow(D):
    w, V = np.linalg.eig(D - np.eye(2))
    i = int(np.argmin(np.abs(w)))          # annihilate the strongly contracting part
    l = np.linalg.inv(V)[i].real
    return [dec(l[0] / np.max(np.abs(l)), 12), dec(l[1] / np.max(np.abs(l)), 12)]


def ribbon_box(y0, y1, zl, zh):
    ym, zm = (y0 + y1) / 2, (zl + zh) / 2
    hy, hz = (y1 - y0) / 2, (zh - zl) / 2
    T, Pf, D = ret_float(float(ym), float(zm))
    cy, cz = F2a(ym) - PY, F2a(zm) - 1
    c0 = [arb(0), cy.mid(), cz.mid()]
    r0 = [arb(0), arb(0, cy.rad()), arb(0, cz.rad())]
    M0 = arb_mat([[0, 0], [F2a(hy), 0], [0, F2a(hz)]])
    # a-priori tubes have radius ~3 h |F|; keep the x-tube inside the region
    # where x' > 0 at the section (|x'| ~ (z+1)/2): h <~ 1/(4 (z_max + 1))
    steps = max(320, int(T * 4 * (float(zh) + 1)) + 1)
    while True:
        try:
            out = first_return(BackChart.__bases__[0](GAIN), c0, M0, r0, arb(T), steps, order=ORDER)
            break
        except ArithmeticError as ex:
            retry = ('step too large', 'tube', 'domain', 'tangency')
            if any(r in str(ex) for r in retry) and steps < 3000:
                steps *= 2
                continue
            return dict(ok=False, why=str(ex)[:50], T=T)
    img = out['img']
    Py = img[1, 0] + PY
    rec = dict(T=T, steps=steps, Py=[float(Py.lower()), float(Py.upper())])
    if Py < F2a(y0) or Py > F2a(y1):
        rec.update(ok=True, test='C0')
        return rec
    l = lrow(D)
    la = [F2a(l[0]), F2a(l[1])]
    DP, Pc = out['DP'], out['Pc']
    DM, Dr = DP * M0, DP * col(r0)
    U = arb(0, 1)
    G = la[0] * (Pc[1, 0] - c0[1]) + la[1] * (Pc[2, 0] - c0[2])
    for j in range(2):
        G += (la[0] * (DM[1, j] - M0[1, j]) + la[1] * (DM[2, j] - M0[2, j])) * U
    G += la[0] * (Dr[1, 0] - r0[1]) + la[1] * (Dr[2, 0] - r0[2])
    rec.update(l=[str(t) for t in l], G=[float(G.lower()), float(G.upper())])
    rec.update(ok=not G.contains(0), test='L')
    return rec


CHUNK = Fr(1, 2)


def ribbon(y0, y1, zl, zh, depth=0, max_depth=7):
    """Ribbon test, splitting [zl, zh] into halves on failure (all parts must pass).
    Ribbons taller than CHUNK are first cut into equal parts of height <= CHUNK."""
    if depth == 0 and zh - zl > CHUNK:
        n = int(-(-(zh - zl) // CHUNK))
        parts = []
        for i in range(n):
            a = ribbon(y0, y1, zl + (zh - zl) * i / n, zl + (zh - zl) * (i + 1) / n, 1, max_depth)
            parts += a['parts']
            if not a['ok']:
                return dict(ok=False, parts=parts)
        return dict(ok=True, parts=parts)
    r = ribbon_box(y0, y1, zl, zh)
    r['z'] = [str(zl), str(zh)]
    if r['ok'] or depth >= max_depth:
        return dict(ok=r['ok'], parts=[r])
    zm = (zl + zh) / 2
    a = ribbon(y0, y1, zl, zm, depth + 1, max_depth)
    if not a['ok']:
        return dict(ok=False, parts=a['parts'])
    b = ribbon(y0, y1, zm, zh, depth + 1, max_depth)
    return dict(ok=b['ok'], parts=a['parts'] + b['parts'])


# ------------------------------------------------------------ strips
def test_strip(task):
    y0, y1 = Fr(task['y0']), Fr(task['y1'])
    pad = float(task.get('pad', min(2e-3, float(y1 - y0) / 8)))
    t0 = time.time()
    rec = dict(y0=str(y0), y1=str(y1))
    # full lower fence at the top of K'
    zt = KBOX['zu']
    if task.get('try_full', True):
        f = fence(y1, zt, -1)
        if f['ok']:
            rec.update(status='EXCLUDED', method='full-lower-fence', zl=str(zt), lower=f,
                       sec=round(time.time() - t0, 2))
            return rec
    r0_, r1_ = ridge(float(y0)), ridge(float(y1))
    if r0_ is None or r1_ is None:
        rec.update(status='OPEN', why='ridge', sec=round(time.time() - t0, 2))
        return rec
    zh, zl = dec(r0_ + pad), dec(r1_ - pad)
    fu = fence(y0, zh, +1)
    fl = fence(y1, zl, -1)
    rec.update(zh=str(zh), zl=str(zl), upper=fu, lower=fl, pad=pad)
    if not (fu['ok'] and fl['ok']):
        rec.update(status='OPEN', why='fence', sec=round(time.time() - t0, 2))
        return rec
    if zl >= zh:
        rec.update(status='EXCLUDED', method='fences', sec=round(time.time() - t0, 2))
        return rec
    rb = ribbon(y0, y1, zl, zh)
    rec['ribbon'] = rb
    rec.update(status='EXCLUDED' if rb['ok'] else 'OPEN', method='fences+ribbon',
               sec=round(time.time() - t0, 2))
    return rec


def initial_strips():
    knots = [Y_L, Fr(7, 2), Fr(6), Fr(7), Fr(15, 2), Fr(78, 10), Fr(786, 100), Y_B]
    widths = [Fr(1, 20), Fr(1, 20), Fr(1, 40), Fr(1, 80), Fr(1, 200), Fr(1, 800), Fr(1, 4000)]
    out = []
    for a, b, w in zip(knots, knots[1:], widths):
        n = int(-(-(b - a) // w))
        for i in range(n):
            out.append(dict(y0=str(a + (b - a) * i / n), y1=str(a + (b - a) * (i + 1) / n)))
    return out


def children(rec):
    y0, y1 = Fr(rec['y0']), Fr(rec['y1'])
    ym = (y0 + y1) / 2
    pad = rec.get('pad', 2e-3) / 2
    full = rec.get('method') != 'fences+ribbon' and rec.get('why') != 'fence'
    return [dict(y0=str(y0), y1=str(ym), pad=pad, try_full=full),
            dict(y0=str(ym), y1=str(y1), pad=pad, try_full=full)]


def run(results='exterior_results.jsonl', procs=4, min_w=Fr(1, 10**7)):
    done = {}
    if os.path.exists(results):
        for line in open(results):
            d = json.loads(line)
            done[(d['y0'], d['y1'])] = d
    todo, leaves = initial_strips(), []
    while todo:
        new = [t for t in todo if (t['y0'], t['y1']) not in done]
        if new:
            print('running', len(new), 'strips', flush=True)
            with Pool(procs) as pool, open(results, 'a') as f:
                for rec in pool.imap_unordered(test_strip, new, chunksize=1):
                    f.write(json.dumps(rec) + '\n')
                    f.flush()
                    done[(rec['y0'], rec['y1'])] = rec
        nxt = []
        for t in todo:
            rec = done[(t['y0'], t['y1'])]
            if rec['status'] == 'EXCLUDED':
                leaves.append(rec)
            elif Fr(rec['y1']) - Fr(rec['y0']) > min_w:
                nxt.extend(children(rec))
            else:
                leaves.append(rec)
        todo = nxt
    leaves.sort(key=lambda r: Fr(r['y0']))
    return leaves


if __name__ == '__main__':
    if sys.argv[1:2] == ['probe']:
        for a, b in [(7, 7.0125), (5, 5.05), (3.5, 3.55), (3.04, 3.09), (7.85, 7.85025), (7.8836, 7.88365)]:
            print(test_strip(dict(y0=str(Fr(a).limit_denominator(10**6)), y1=str(Fr(b).limit_denominator(10**6)))), flush=True)
        sys.exit()
    leaves = run(procs=int(os.environ.get('PROCS', '4')))
    bad = [r for r in leaves if r['status'] != 'EXCLUDED']
    json.dump(dict(Y_L=str(Y_L), Y_B=str(Y_B), leaves=leaves), open('exterior_ledger.json', 'w'))
    print('leaves', len(leaves), 'unresolved', len(bad))
    print('EXTERIOR_PASS' if not bad else 'EXTERIOR_OPEN')
