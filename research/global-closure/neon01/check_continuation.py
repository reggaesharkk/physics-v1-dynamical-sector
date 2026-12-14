"""Exact audit of the NEON-01 continuation ledger (Attack A) and identification of
its branch with the independently certified cycles C_a and C_s at e* = 5292434/10^6.

Ledger checks (rational arithmetic on the exact binary64 values):
  * segments tile [y_start, y_end] contiguously; each has primitive = true,
    overlap_prev = true, L_norm < 0.9, K_hi < 0.98 rho (componentwise), detB_lo > 0;
  * the e-enclosures are consistent with the uniqueness boxes.
Identification: for C in {C_a, C_s}, the Krawczyk enclosures of references.py
(inner certificates: y- and z-hulls, period) and the exact gain e* lie, for every
y in the hull, strictly inside the uniqueness box q0 + v0 (y - y_mid) + [-rho, rho]
of every segment meeting the hull.  By uniqueness the certified cycle is then
the branch point at y = y*.
"""
import gzip, hashlib, json, sys
from fractions import Fraction as F

# inner Krawczyk enclosures from logs/references.log (arb printouts contain the balls)
CYC = {
    'attracting': dict(y=('7.95373387', '6.89e-9'), z=('1.01991684', '4.84e-9'), T=('16.04685323', '5.01e-9')),
    'saddle': dict(y=('7.98253351', '7.23e-9'), z=('1.00754309', '2.54e-9'), T=('16.02337355', '5.73e-9')),
}
ESTAR = F(5292434, 10**6)


def X(v):
    return F(float(v))


def reject(m):
    print('REJECT:', m)
    sys.exit(1)


def ball(c, r):
    return F(c) - F(r), F(c) + F(r)


def tube(s, y, rad):
    """centre and radius of the segment tube at y; rad = 'rho' (uniqueness box) or 'K_hi' (Krawczyk image)"""
    return [(X(s['q0'][k]) + X(s['v0'][k]) * (y - X(s['y_mid'])), X(s[rad][k])) for k in range(3)]


def overlap(a, b):
    """exact recomputation of the compatibility condition at the common endpoint
    y = a.y_hi = b.y_lo: Krawczyk image of one segment inside the uniqueness box of
    the other.  (The prover's interval version has an extra rounding margin, so
    the exact version is at most as strict.)"""
    y = X(b['y_lo'])

    def inside(s, t):
        return all(abs(cs - ct) + rs < rt for (cs, rs), (ct, rt) in zip(tube(s, y, 'K_hi'), tube(t, y, 'rho')))
    return inside(a, b) or inside(b, a)


def check(path):
    op = gzip.open if path.endswith('.gz') else open
    d = json.load(op(path, 'rt'))
    S = d['segments']
    if d.get('epsilon') != '43/100':
        reject('epsilon')
    for i, s in enumerate(S):
        if not (s['primitive'] and s['overlap_prev'] and s['L_norm'] < 0.9 and X(s['detB'][0]) > 0):
            reject('segment flags %d' % i)
        for c in range(3):
            if not X(s['K_hi'][c]) < F(98, 100) * X(s['rho'][c]):
                reject('Krawczyk ratio %d' % i)
        if i and X(S[i - 1]['y_hi']) != X(s['y_lo']):
            reject('gap at %d' % i)
        if i and not overlap(S[i - 1], s):
            reject('overlap at %d not reproduced' % i)
    y0, y1 = X(S[0]['y_lo']), X(S[-1]['y_hi'])
    print('continuation ledger: %d segments tile [%.15f, %.15f] exactly; flags, L < 0.9, K < 0.98 rho, det B > 0, overlap recomputed exactly' % (len(S), y0, y1))
    for name, c in CYC.items():
        ylo, yhi = ball(*c['y'])
        zlo, zhi = ball(*c['z'])
        tlo, thi = ball(*c['T'])
        hit = [s for s in S if X(s['y_lo']) <= yhi and ylo <= X(s['y_hi'])]
        if not hit:
            reject('%s not covered' % name)
        worst = [F(0)] * 3
        for s in hit:
            a, b = max(ylo, X(s['y_lo'])), min(yhi, X(s['y_hi']))
            ym = X(s['y_mid'])
            q0 = [X(t) for t in s['q0']]
            v0 = [X(t) for t in s['v0']]
            rho = [X(t) for t in s['rho']]
            for k, (lo, hi) in enumerate(((zlo, zhi), (tlo, thi), (ESTAR, ESTAR))):
                preds = [q0[k] + v0[k] * (y - ym) for y in (a, b)]
                dev = max(hi - min(preds), max(preds) - lo)
                if not dev < rho[k]:
                    reject('%s outside the uniqueness box of segment %d (component %d)' % (name, s['id'], k))
                worst[k] = max(worst[k], dev / rho[k])
        print('%s: inside the uniqueness boxes of segments %s; max |q - q_pred|/rho = %.3g, %.3g, %.3g'
              % (name, [s['id'] for s in hit], *[float(w) for w in worst]))
    return d


if __name__ == '__main__':
    d = check(sys.argv[1])
    h = hashlib.sha256(json.dumps(d['segments'], sort_keys=True).encode()).hexdigest()
    ref = json.load(open(__file__.replace('check_continuation.py', 'continuation_ledger_digest.json')))
    print('segments digest', h, 'matches archive' if h == ref['segments_canonical_sha256'] else 'DIFFERS FROM ARCHIVE')
    if h != ref['segments_canonical_sha256']:
        sys.exit(1)
    print('CONTINUATION_LEDGER_ACCEPTED')
